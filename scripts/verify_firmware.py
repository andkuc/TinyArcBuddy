#!/usr/bin/env python3
"""
Local & CI firmware verification script for Tiny Arc Buddy.

Builds a fresh staging board package from the current working tree
(board-package/ + software/TinyArcBuddy/), compiles all examples for
tinyarcbuddy:avr:tinyarcbuddy (ATtiny85 @ 8 MHz), and verifies the
strict 8 KB Flash / 512 B SRAM budgets.
"""

import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import zipfile

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
EXAMPLES_DIR = REPO_ROOT / "software" / "TinyArcBuddy" / "examples"
BUILD_PKG_SCRIPT = REPO_ROOT / "scripts" / "build_package.py"
FQBN = "tinyarcbuddy:avr:tinyarcbuddy"
MAX_FLASH = 8192
MAX_RAM = 512


def find_arduino_cli(explicit: str = "") -> str:
    if explicit:
        return explicit
    env_bin = os.environ.get("ARDUINO_CLI", "")
    if env_bin and pathlib.Path(env_bin).is_file():
        return env_bin
    which = shutil.which("arduino-cli")
    if which:
        return which
    candidates = [
        pathlib.Path(os.environ.get("LOCALAPPDATA", ""))
        / "Programs"
        / "Arduino IDE"
        / "resources"
        / "app"
        / "lib"
        / "backend"
        / "resources"
        / "arduino-cli.exe",
        pathlib.Path(os.environ.get("ProgramFiles", ""))
        / "Arduino IDE"
        / "resources"
        / "app"
        / "lib"
        / "backend"
        / "resources"
        / "arduino-cli.exe",
        pathlib.Path(os.environ.get("LOCALAPPDATA", ""))
        / "Microsoft"
        / "WinGet"
        / "Links"
        / "arduino-cli.exe",
    ]
    for cand in candidates:
        if cand.is_file():
            return str(cand)
    raise FileNotFoundError(
        "arduino-cli not found in PATH or standard Arduino IDE locations. "
        "Pass --arduino-cli <path> or set ARDUINO_CLI."
    )


def find_arduino15_dir() -> pathlib.Path | None:
    candidates = []
    if os.environ.get("ARDUINO_DIRECTORIES_DATA"):
        candidates.append(pathlib.Path(os.environ["ARDUINO_DIRECTORIES_DATA"]))
    if sys.platform == "win32":
        local_app = os.environ.get("LOCALAPPDATA", "")
        if local_app:
            candidates.append(pathlib.Path(local_app) / "Arduino15")
    elif sys.platform == "darwin":
        candidates.append(pathlib.Path.home() / "Library" / "Arduino15")
    else:
        candidates.append(pathlib.Path.home() / ".arduino15")
    for c in candidates:
        if (c / "packages" / "arduino" / "tools" / "avr-gcc").exists():
            return c
    return None


def prepare_isolated_data_dir(tmp_root: pathlib.Path, version: str) -> pathlib.Path:
    """Build local ZIP via build_package.py and unpack into an isolated Arduino data dir."""
    zip_out_index = tmp_root / "package_local_index.json"
    res = subprocess.run(
        [
            sys.executable,
            str(BUILD_PKG_SCRIPT),
            "--version",
            version,
            "--local-url",
            "--index-out",
            str(zip_out_index),
        ],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        print(res.stdout)
        print(res.stderr, file=sys.stderr)
        raise RuntimeError("scripts/build_package.py failed")

    zip_path = REPO_ROOT / "dist" / f"tinyarcbuddy-{version}.zip"
    data_dir = tmp_root / "data"
    pkg_hw_dir = data_dir / "packages" / "tinyarcbuddy" / "hardware" / "avr" / version
    pkg_hw_dir.mkdir(parents=True, exist_ok=True)

    prefix = f"tinyarcbuddy-{version}/"
    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.infolist():
            if not member.filename.startswith(prefix) or member.is_dir():
                continue
            rel = member.filename[len(prefix) :]
            target = pkg_hw_dir / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(member) as src, target.open("wb") as dst:
                shutil.copyfileobj(src, dst)

    # Reuse locally installed arduino tools (avr-gcc, avrdude) without touching global Arduino15
    a15 = find_arduino15_dir()
    if a15 is None:
        raise RuntimeError(
            "Could not find installed avr-gcc tools in Arduino15. "
            "Install arduino:avr or tinyarcbuddy:avr once, or pass --use-installed-data."
        )

    for pkg_name in ("arduino", "builtin"):
        src_pkg = a15 / "packages" / pkg_name
        if not src_pkg.exists():
            continue
        dst_pkg = data_dir / "packages" / pkg_name
        dst_pkg.parent.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            subprocess.run(
                ["cmd", "/c", "mklink", "/J", str(dst_pkg), str(src_pkg)],
                check=True,
                capture_output=True,
            )
        else:
            os.symlink(src_pkg, dst_pkg, target_is_directory=True)

    # Clean up temporary dev zip from dist/
    try:
        zip_path.unlink()
    except OSError:
        pass

    return data_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile & verify all Tiny Arc Buddy examples.")
    parser.add_argument("--arduino-cli", default="", help="Explicit path to arduino-cli binary")
    parser.add_argument("--warnings", default="all", choices=["none", "default", "more", "all"])
    parser.add_argument("--only", default="", help="Comma-separated list of example names to compile")
    parser.add_argument(
        "--use-installed-data",
        action="store_true",
        help="Use already-installed Arduino15 packages directly (for CI after core install)",
    )
    parser.add_argument(
        "--fail-on-warnings",
        action="store_true",
        help="Exit non-zero if any sketch produces compiler warnings",
    )
    parser.add_argument(
        "--upload",
        action="store_true",
        help="Flash the compiled sketch directly via USBasp (requires --only <Sketch>)",
    )
    parser.add_argument(
        "--slow",
        action="store_true",
        help="Use 'USBasp Slow' programmer (-B 10) for factory 1 MHz chips",
    )
    parser.add_argument(
        "--burn-bootloader",
        action="store_true",
        help="Set ATtiny85 8 MHz internal clock fuses via USBasp before uploading (or standalone)",
    )
    args = parser.parse_args()

    cli = find_arduino_cli(args.arduino_cli)
    programmer = "usbasp_slow" if args.slow else "usbasp"
    only_set = {s.strip() for s in args.only.split(",") if s.strip()}

    if args.upload and len(only_set) != 1:
        print(
            "ERROR: --upload requires selecting exactly one example via --only <Name> "
            "(e.g. --only MINTTool --upload).",
            file=sys.stderr,
        )
        return 2

    sketches = sorted(
        d for d in EXAMPLES_DIR.iterdir() if d.is_dir() and (not only_set or d.name in only_set)
    )
    if not sketches and not args.burn_bootloader:
        print("No matching examples found.", file=sys.stderr)
        return 1

    if args.burn_bootloader and not args.upload and not only_set:
        sketches = []

    env = os.environ.copy()
    tmp_ctx = tempfile.TemporaryDirectory(prefix="tab_verify_")
    try:
        tmp_root = pathlib.Path(tmp_ctx.name)
        if not args.use_installed_data:
            data_dir = prepare_isolated_data_dir(tmp_root, "0.0.0-verify")
            user_dir = tmp_root / "user"
            user_dir.mkdir(parents=True, exist_ok=True)
            env["ARDUINO_DIRECTORIES_DATA"] = str(data_dir)
            env["ARDUINO_DIRECTORIES_USER"] = str(user_dir)
            env["ARDUINO_DIRECTORIES_DOWNLOADS"] = str(tmp_root / "downloads")

        if args.burn_bootloader:
            print(
                f"Burning 8 MHz fuses via programmer '{programmer}'...\n"
                "Reminder: Set DIP S1 (Buzzer) to OFF and Power S4 to OFF before ICSP flashing.",
                flush=True,
            )
            bb_cmd = [
                cli,
                "burn-bootloader",
                "--fqbn",
                FQBN,
                "--programmer",
                programmer,
                "--verbose",
            ]
            bb_res = subprocess.run(bb_cmd, env=env)
            if bb_res.returncode != 0:
                print("::error::Burn Bootloader FAILED.", file=sys.stderr)
                return bb_res.returncode
            if not sketches:
                print("Burn Bootloader (8 MHz fuses) succeeded.")
                return 0

        rows = []
        failed = False
        total_warnings = 0
        last_build_dir = None

        for sketch in sketches:
            build_dir = tmp_root / "build" / sketch.name
            last_build_dir = build_dir
            cmd = [
                cli,
                "compile",
                "--fqbn",
                FQBN,
                "--warnings",
                args.warnings,
                "--build-path",
                str(build_dir),
                "--json",
                str(sketch),
            ]
            res = subprocess.run(cmd, env=env, capture_output=True, text=True)
            if res.returncode != 0:
                print(f"::error::Compile FAILED for {sketch.name}")
                try:
                    err_data = json.loads(res.stdout)
                    print(err_data.get("compiler_err") or res.stdout)
                except Exception:
                    if res.stdout:
                        print(res.stdout)
                if res.stderr:
                    print(res.stderr, file=sys.stderr)
                failed = True
                rows.append((sketch.name, "FAIL", "FAIL", "-", "FAILED"))
                continue

            data = json.loads(res.stdout)
            builder = data.get("builder_result", {})
            compiler_err = data.get("compiler_err", "") or ""
            warn_lines = [
                ln for ln in compiler_err.splitlines() if "warning:" in ln.lower()
            ]
            warn_count = len(warn_lines)
            total_warnings += warn_count
            if warn_count > 0:
                print(f"--- Warnings in {sketch.name} ({warn_count}) ---")
                print(compiler_err.strip())

            flash = ram = 0
            max_flash, max_ram = MAX_FLASH, MAX_RAM
            sections = (
                builder.get("executable_sections_size")
                or builder.get("sections")
                or []
            )
            for sec in sections:
                sname = str(sec.get("name", "")).lower()
                if sname in ("flash", "text"):
                    flash = sec.get("size", 0)
                    max_flash = sec.get("max_size", MAX_FLASH) or MAX_FLASH
                elif sname in ("ram", "data"):
                    ram = sec.get("size", 0)
                    max_ram = sec.get("max_size", MAX_RAM) or MAX_RAM

            flash_pct = flash * 100.0 / max_flash if max_flash else 0.0
            ram_pct = ram * 100.0 / max_ram if max_ram else 0.0
            status = "OK"
            if flash > max_flash or ram > max_ram:
                status = "OVERFLOW"
                failed = True
            elif args.fail_on_warnings and warn_count > 0:
                status = "WARN"
                failed = True

            rows.append(
                (
                    sketch.name,
                    f"{flash} / {max_flash} B ({flash_pct:.1f}%)",
                    f"{ram} / {max_ram} B ({ram_pct:.1f}%)",
                    str(warn_count),
                    status,
                )
            )

        lines = [
            "## Tiny Arc Buddy Firmware Build Report (ATtiny85 @ 8 MHz)",
            "",
            "| Example | Flash (8 KB) | SRAM (512 B) | Warnings | Status |",
            "| :--- | :---: | :---: | :---: | :---: |",
        ]
        for r in rows:
            lines.append(f"| `{r[0]}` | {r[1]} | {r[2]} | {r[3]} | {r[4]} |")

        report = "\n".join(lines) + "\n"
        print(report)

        summary_path = os.environ.get("GITHUB_STEP_SUMMARY", "")
        if summary_path:
            sp = pathlib.Path(summary_path)
            if sp.parent.exists():
                with sp.open("a", encoding="utf-8") as f:
                    f.write(report)

        if failed:
            return 1

        if args.upload and last_build_dir is not None:
            hex_files = sorted(last_build_dir.glob("*.hex"))
            if not hex_files:
                print(f"::error::No .hex file found in {last_build_dir}", file=sys.stderr)
                return 1
            print(
                f"Uploading {sketches[0].name} ({hex_files[0].name}) via programmer '{programmer}'...\n"
                "Reminder: Set DIP S1 (Buzzer) to OFF and Power S4 to OFF before ICSP flashing.",
                flush=True,
            )
            up_cmd = [
                cli,
                "upload",
                "--fqbn",
                FQBN,
                "--programmer",
                programmer,
                "--input-file",
                str(hex_files[0]),
                "--verbose",
            ]
            up_res = subprocess.run(up_cmd, env=env)
            if up_res.returncode != 0:
                print(f"::error::Upload FAILED for {sketches[0].name}", file=sys.stderr)
                return up_res.returncode
            print(f"Upload of {sketches[0].name} succeeded! Set DIP S1 back to ON for sound.")

        return 0
    finally:
        # On Windows, remove junctions cleanly before TemporaryDirectory cleanup
        if sys.platform == "win32":
            for pkg_name in ("arduino", "builtin"):
                junc = pathlib.Path(tmp_ctx.name) / "data" / "packages" / pkg_name
                if junc.exists():
                    subprocess.run(["cmd", "/c", "rmdir", str(junc)], capture_output=True)
        tmp_ctx.cleanup()


if __name__ == "__main__":
    sys.exit(main())
