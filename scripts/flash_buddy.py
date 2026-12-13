#!/usr/bin/env python3
"""
Interactive & direct USBasp flasher for Tiny Arc Buddy (ATtiny85 @ 8 MHz).

Builds the current working tree (board-package/ + software/TinyArcBuddy/) in an
isolated staging environment using arduino-cli and flashes the selected example
directly via USBasp.

Examples:
  python scripts/flash_buddy.py                    # Interactive selection menu
  python scripts/flash_buddy.py 01_HelloBuddy      # Compile & flash directly
  python scripts/flash_buddy.py Snake --slow       # Flash with USBasp Slow (-B 10)
  python scripts/flash_buddy.py --fuses            # Burn 8 MHz internal fuses only
  python scripts/flash_buddy.py --list             # List all available examples
"""

import argparse
import json
import os
import pathlib
import subprocess
import sys
import tempfile

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from verify_firmware import (  # noqa: E402
    EXAMPLES_DIR,
    FQBN,
    MAX_FLASH,
    MAX_RAM,
    find_arduino_cli,
    prepare_isolated_data_dir,
)


def list_examples() -> list[pathlib.Path]:
    return sorted(d for d in EXAMPLES_DIR.iterdir() if d.is_dir())


def resolve_example(token: str, sketches: list[pathlib.Path]) -> pathlib.Path | None:
    if token.isdigit():
        idx = int(token) - 1
        if 0 <= idx < len(sketches):
            return sketches[idx]
        return None
    low = token.lower()
    for s in sketches:
        if s.name.lower() == low:
            return s
    matches = [s for s in sketches if low in s.name.lower()]
    if len(matches) == 1:
        return matches[0]
    return None


def compile_sketch(
    cli: str,
    env: dict[str, str],
    sketch: pathlib.Path,
    build_dir: pathlib.Path,
    warnings: str,
) -> pathlib.Path | None:
    print(f"\n[1/2] Compiling {sketch.name} ({FQBN}) ...", flush=True)
    cmd = [
        cli,
        "compile",
        "--fqbn",
        FQBN,
        "--warnings",
        warnings,
        "--build-path",
        str(build_dir),
        "--json",
        str(sketch),
    ]
    res = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"ERROR compiling {sketch.name}:", file=sys.stderr)
        try:
            err_data = json.loads(res.stdout)
            print(err_data.get("compiler_err") or res.stdout, file=sys.stderr)
        except Exception:
            if res.stdout:
                print(res.stdout, file=sys.stderr)
        if res.stderr:
            print(res.stderr, file=sys.stderr)
        return None

    data = json.loads(res.stdout)
    builder = data.get("builder_result", {})
    compiler_err = data.get("compiler_err", "") or ""
    warn_lines = [ln for ln in compiler_err.splitlines() if "warning:" in ln.lower()]
    if warn_lines:
        print(f"Warnings ({len(warn_lines)}):")
        print(compiler_err.strip())

    flash = ram = 0
    max_flash, max_ram = MAX_FLASH, MAX_RAM
    sections = builder.get("executable_sections_size") or builder.get("sections") or []
    for sec in sections:
        sname = str(sec.get("name", "")).lower()
        if sname in ("flash", "text"):
            flash = sec.get("size", 0)
            max_flash = sec.get("max_size", MAX_FLASH) or MAX_FLASH
        elif sname in ("ram", "data"):
            ram = sec.get("size", 0)
            max_ram = sec.get("max_size", MAX_RAM) or MAX_RAM

    print(
        f"      OK | Flash: {flash}/{max_flash} B ({flash * 100.0 / max_flash:.1f}%) "
        f"| SRAM: {ram}/{max_ram} B ({ram * 100.0 / max_ram:.1f}%) "
        f"| Warnings: {len(warn_lines)}",
        flush=True,
    )
    if flash > max_flash or ram > max_ram:
        print("ERROR: Memory budget exceeded!", file=sys.stderr)
        return None

    hex_files = sorted(build_dir.glob("*.hex"))
    if not hex_files:
        print(f"ERROR: No .hex file found in {build_dir}.", file=sys.stderr)
        return None
    return hex_files[0]


def upload_hex(
    cli: str,
    env: dict[str, str],
    sketch_name: str,
    hex_path: pathlib.Path,
    slow: bool,
) -> bool:
    programmer = "usbasp_slow" if slow else "usbasp"
    print(f"[2/2] Uploading {sketch_name} via {programmer} ...", flush=True)
    print("      Check: DIP S1 (Buzzer) = OFF, Power S4 = OFF, hold USBasp on JP1.")
    cmd = [
        cli,
        "upload",
        "--fqbn",
        FQBN,
        "--programmer",
        programmer,
        "--input-file",
        str(hex_path),
    ]
    res = subprocess.run(cmd, env=env)
    if res.returncode != 0:
        print(
            "\nERROR: Upload failed!\n"
            "  Troubleshooting:\n"
            "  - Is DIP switch S1 (Buzzer) set to OFF?\n"
            "  - Is Power switch S4 set to OFF?\n"
            "  - Is the USBasp 2x3 header firmly contacting all 6 JP1 pads?\n"
            "  - For a factory-fresh 1 MHz ATtiny85: burn 8 MHz fuses first (--fuses --slow).",
            file=sys.stderr,
        )
        return False
    print(
        f"\nDONE: {sketch_name} flashed successfully!\n"
        "      Switch DIP S1 (Sound) = ON and Power S4 = ON to test.",
        flush=True,
    )
    return True


def burn_fuses(cli: str, env: dict[str, str], slow: bool) -> bool:
    programmer = "usbasp_slow" if slow else "usbasp"
    print(f"\nBurning 8 MHz internal clock fuses (ATtiny85) via {programmer} ...", flush=True)
    print("Check: DIP S1 (Buzzer) = OFF, Power S4 = OFF, hold USBasp on JP1.")
    cmd = [
        cli,
        "burn-bootloader",
        "--fqbn",
        FQBN,
        "--programmer",
        programmer,
    ]
    res = subprocess.run(cmd, env=env)
    if res.returncode != 0:
        print(
            "ERROR: Burning fuses failed (retry with --slow if needed).",
            file=sys.stderr,
        )
        return False
    print("DONE: 8 MHz fuses burned successfully!", flush=True)
    return True


def run_interactive(
    cli: str,
    env: dict[str, str],
    tmp_root: pathlib.Path,
    sketches: list[pathlib.Path],
    slow: bool,
    warnings: str,
    compile_only: bool,
) -> int:
    while True:
        mode = "USBasp Slow (-B 10)" if slow else "USBasp Standard"
        print("\n============================================================")
        print("  Tiny Arc Buddy - USBasp Flasher (Rev. 1.1 · ATtiny85 8MHz)")
        print(f"  Programmer: {mode}" + (" | COMPILE ONLY" if compile_only else ""))
        print("  Before flashing: DIP S1 (Buzzer) = OFF & Power S4 = OFF")
        print("============================================================")
        for i, sk in enumerate(sketches, start=1):
            print(f"  [{i}] {sk.name}")
        print("  ----------------------------------------------------------")
        print("  [f] Burn 8 MHz fuses (one-time setup for a fresh ATtiny85)")
        print("  [s] Toggle USBasp Slow mode (on/off)")
        print("  [q] Quit")

        try:
            choice = input("\nSelect (1-8 / Name / f / s / q): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            return 0

        if not choice:
            continue
        low = choice.lower()
        if low in ("q", "quit", "exit"):
            return 0
        if low == "s":
            slow = not slow
            continue
        if low == "f":
            burn_fuses(cli, env, slow=True)
            continue

        sketch = resolve_example(choice, sketches)
        if sketch is None:
            print(f"Unknown selection: '{choice}'")
            continue

        build_dir = tmp_root / "build" / sketch.name
        hex_path = compile_sketch(cli, env, sketch, build_dir, warnings)
        if hex_path is None:
            continue
        if not compile_only:
            upload_hex(cli, env, sketch.name, hex_path, slow)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compile & flash Tiny Arc Buddy examples directly from the workspace via USBasp."
    )
    parser.add_argument(
        "example",
        nargs="?",
        default="",
        help="Example name or number (1-8), e.g. 01_HelloBuddy or Snake. Omit for interactive menu.",
    )
    parser.add_argument("--list", action="store_true", help="List all available examples")
    parser.add_argument(
        "--slow",
        action="store_true",
        help="Use USBasp Slow (-B 10) for factory-fresh 1 MHz chips",
    )
    parser.add_argument(
        "--fuses",
        action="store_true",
        help="Burn 8 MHz internal fuses via Burn Bootloader (before upload or standalone)",
    )
    parser.add_argument(
        "--compile-only",
        action="store_true",
        help="Compile only without uploading (dry-run)",
    )
    parser.add_argument("--arduino-cli", default="", help="Optional path to arduino-cli binary")
    parser.add_argument(
        "--warnings",
        default="all",
        choices=["none", "default", "more", "all"],
        help="Compiler warning level (default: all)",
    )
    args = parser.parse_args()

    sketches = list_examples()
    if args.list:
        for i, sk in enumerate(sketches, start=1):
            print(f"{i}. {sk.name}")
        return 0

    try:
        cli = find_arduino_cli(args.arduino_cli)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    env = os.environ.copy()
    tmp_ctx = tempfile.TemporaryDirectory(prefix="tab_flash_")
    try:
        tmp_root = pathlib.Path(tmp_ctx.name)
        print("Preparing local TinyArcBuddy board package from workspace ...", flush=True)
        data_dir = prepare_isolated_data_dir(tmp_root, "0.0.0-flash")
        user_dir = tmp_root / "user"
        user_dir.mkdir(parents=True, exist_ok=True)
        env["ARDUINO_DIRECTORIES_DATA"] = str(data_dir)
        env["ARDUINO_DIRECTORIES_USER"] = str(user_dir)
        env["ARDUINO_DIRECTORIES_DOWNLOADS"] = str(tmp_root / "downloads")

        if args.fuses:
            if not burn_fuses(cli, env, slow=args.slow or not args.example):
                return 1
            if not args.example:
                return 0

        if not args.example:
            return run_interactive(
                cli, env, tmp_root, sketches, args.slow, args.warnings, args.compile_only
            )

        sketch = resolve_example(args.example, sketches)
        if sketch is None:
            print(
                f"ERROR: Example '{args.example}' not found. Run with --list to see valid names.",
                file=sys.stderr,
            )
            return 2

        build_dir = tmp_root / "build" / sketch.name
        hex_path = compile_sketch(cli, env, sketch, build_dir, args.warnings)
        if hex_path is None:
            return 1
        if args.compile_only:
            return 0
        return 0 if upload_hex(cli, env, sketch.name, hex_path, args.slow) else 1
    finally:
        if sys.platform == "win32":
            for pkg_name in ("arduino", "builtin"):
                junc = pathlib.Path(tmp_ctx.name) / "data" / "packages" / pkg_name
                if junc.exists():
                    subprocess.run(["cmd", "/c", "rmdir", str(junc)], capture_output=True)
        tmp_ctx.cleanup()


if __name__ == "__main__":
    sys.exit(main())
