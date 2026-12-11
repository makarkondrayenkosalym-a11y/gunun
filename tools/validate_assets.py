#!/usr/bin/env python3
"""Validate resource JSON and PNG integrity before the Gradle build.

This deliberately uses only Python's standard library so GitHub Actions does
not need additional packages. In particular, it checks every PNG chunk CRC;
this catches truncated/corrupted IDAT data before Minecraft tries to render it.
"""
from __future__ import annotations

import json
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path("src/main/resources")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)


def validate_png(path: Path) -> bool:
    data = path.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        fail(f"{path}: invalid PNG signature")
        return False

    position = len(PNG_SIGNATURE)
    seen_ihdr = False
    seen_idat = False
    seen_iend = False
    valid = True

    while position < len(data):
        if position + 12 > len(data):
            fail(f"{path}: truncated PNG chunk header")
            return False

        length = struct.unpack(">I", data[position:position + 4])[0]
        chunk_type = data[position + 4:position + 8]
        end = position + 8 + length
        crc_end = end + 4

        if crc_end > len(data):
            fail(f"{path}: truncated {chunk_type.decode('ascii', 'replace')} chunk")
            return False

        chunk_data = data[position + 8:end]
        expected_crc = struct.unpack(">I", data[end:crc_end])[0]
        actual_crc = zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF
        if actual_crc != expected_crc:
            fail(
                f"{path}: bad CRC in {chunk_type.decode('ascii', 'replace')} "
                f"(expected {expected_crc:08x}, got {actual_crc:08x})"
            )
            valid = False

        if chunk_type == b"IHDR":
            if seen_ihdr or length != 13:
                fail(f"{path}: invalid IHDR")
                valid = False
            else:
                width, height, bit_depth, color_type, compression, filtering, interlace = struct.unpack(
                    ">IIBBBBB", chunk_data
                )
                if width <= 0 or height <= 0:
                    fail(f"{path}: invalid dimensions {width}x{height}")
                    valid = False
                seen_ihdr = True

        elif chunk_type == b"IDAT":
            seen_idat = True
        elif chunk_type == b"IEND":
            if length != 0:
                fail(f"{path}: IEND chunk must be empty")
                valid = False
            seen_iend = True
            position = crc_end
            break

        position = crc_end

    if not seen_ihdr or not seen_idat or not seen_iend:
        fail(f"{path}: missing required IHDR/IDAT/IEND chunk")
        valid = False
    if position != len(data):
        fail(f"{path}: trailing data after IEND")
        valid = False

    if valid:
        print(f"PNG OK: {path}")
    return valid


def main() -> int:
    if not ROOT.is_dir():
        fail(f"resource directory not found: {ROOT}")
        return 1

    errors = 0

    for path in sorted(ROOT.rglob("*.json")):
        try:
            with path.open("r", encoding="utf-8") as file:
                json.load(file)
            print(f"JSON OK: {path}")
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            fail(f"{path}: {exc}")
            errors += 1

    for path in sorted(ROOT.rglob("*.png")):
        try:
            if not validate_png(path):
                errors += 1
        except OSError as exc:
            fail(f"{path}: {exc}")
            errors += 1

    mods_toml = ROOT / "META-INF" / "mods.toml"
    if mods_toml.exists():
        text = mods_toml.read_text(encoding="utf-8")
        for line in text.splitlines():
            line = line.strip()
            if line.startswith("logoFile="):
                logo = line.split("=", 1)[1].strip().strip('"')
                if logo and not (ROOT / logo).is_file():
                    fail(f"mods.toml references missing logo: {logo}")
                    errors += 1

    if errors:
        print(f"Asset validation failed with {errors} error(s).", file=sys.stderr)
        return 1

    print("All resource JSON and PNG files passed validation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
