#!/usr/bin/env python3
"""
Builds the All-in-One Tiny Arc Buddy Arduino Board Package (.zip)
and generates the Arduino Boards Manager index JSON.
"""

import argparse
import hashlib
import json
import os
import pathlib
import re
import zipfile

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
BOARD_PKG_DIR = REPO_ROOT / "board-package"
LIBRARY_DIR = REPO_ROOT / "software" / "TinyArcBuddy"
DIST_DIR = REPO_ROOT / "dist"

# avrdude >= 7 talks libusb-1.0 on Windows, so a USBasp works with the WinUSB driver, the same driver
# WebUSB (direct flashing from the k-comp configurator) needs. 6.3.x only worked with libusbK/libusb-win32.
AVRDUDE_VERSION = "8.0.0-arduino1"


IGNORED_NAMES = {".DS_Store", "Thumbs.db", "__pycache__"}
IGNORED_SUFFIXES = (".pyc", ".pyo", ".bak", ".tmp")


def add_dir_to_zip(zf: zipfile.ZipFile, src_dir: pathlib.Path, arc_prefix: str, version: str):
    for root, dirs, files in os.walk(src_dir):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED_NAMES and not d.startswith("."))
        files = sorted(
            f for f in files
            if f not in IGNORED_NAMES and not f.endswith(IGNORED_SUFFIXES)
        )
        for fname in files:
            fpath = pathlib.Path(root) / fname
            rel = fpath.relative_to(src_dir).as_posix()
            arcname = f"{arc_prefix}/{rel}"
            if rel in ("platform.txt", "library.properties"):
                text = fpath.read_text(encoding="utf-8")
                text = re.sub(r"^version=.*$", f"version={version}", text, flags=re.MULTILINE)
                zf.writestr(arcname, text.encode("utf-8"))
            else:
                zf.write(fpath, arcname)


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_index(version: str, archive_name: str, url: str, checksum: str, size: int) -> dict:
    return {
        "packages": [
            {
                "name": "tinyarcbuddy",
                "maintainer": "Andreas Kucher",
                "websiteURL": "https://github.com/andkuc/TinyArcBuddy",
                "email": "",
                "help": {
                    "online": "https://github.com/andkuc/TinyArcBuddy/issues"
                },
                "platforms": [
                    {
                        "name": "Tiny Arc Buddy Boards",
                        "architecture": "avr",
                        "version": version,
                        "category": "Contributed",
                        "url": url,
                        "archiveFileName": archive_name,
                        "checksum": f"SHA-256:{checksum}",
                        "size": str(size),
                        "boards": [
                            {"name": "Tiny Arc Buddy (ATtiny85, 8 MHz)"}
                        ],
                        "toolsDependencies": [
                            {
                                "packager": "arduino",
                                "name": "avr-gcc",
                                "version": "7.3.0-atmel3.6.1-arduino7"
                            },
                            {
                                "packager": "arduino",
                                "name": "avrdude",
                                "version": AVRDUDE_VERSION
                            }
                        ]
                    }
                ],
                "tools": []
            }
        ]
    }


def main():
    parser = argparse.ArgumentParser(description="Build Tiny Arc Buddy Arduino Board Package")
    parser.add_argument("--version", default="1.0.0", help="Package semantic version (e.g. 1.0.0)")
    parser.add_argument("--url", default="", help="Download URL for the archive (defaults to GitHub Release URL)")
    parser.add_argument("--index-out", default="package_tinyarcbuddy_index.json", help="Output path for index JSON")
    parser.add_argument("--local-url", action="store_true", help="Use local file:// URL pointing to dist/ archive (for CI testing)")
    args = parser.parse_args()

    DIST_DIR.mkdir(parents=True, exist_ok=True)
    archive_name = f"tinyarcbuddy-{args.version}.zip"
    archive_path = DIST_DIR / archive_name
    root_folder = f"tinyarcbuddy-{args.version}"

    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        add_dir_to_zip(zf, BOARD_PKG_DIR, root_folder, args.version)
        add_dir_to_zip(zf, LIBRARY_DIR, f"{root_folder}/libraries/TinyArcBuddy", args.version)

    size = archive_path.stat().st_size
    checksum = sha256_file(archive_path)

    if args.local_url:
        url = archive_path.resolve().as_uri()
    elif args.url:
        url = args.url
    else:
        url = f"https://github.com/andkuc/TinyArcBuddy/releases/download/v{args.version}/{archive_name}"

    index_data = build_index(args.version, archive_name, url, checksum, size)
    index_path = pathlib.Path(args.index_out)
    if not index_path.is_absolute():
        index_path = REPO_ROOT / index_path
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(index_data, indent=2) + "\n", encoding="utf-8")

    print(f"Built {archive_path} ({size} bytes, SHA-256: {checksum})")
    print(f"Wrote {index_path} -> {url}")


if __name__ == "__main__":
    main()
