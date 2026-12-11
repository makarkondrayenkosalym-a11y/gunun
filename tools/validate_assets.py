#!/usr/bin/env python3
"""Validate the Gunun Forge core resources before compilation."""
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

    position = 8
    seen = set()
    valid = True

    while position < len(data):
        if position + 12 > len(data):
            fail(f"{path}: truncated PNG header")
            return False

        length = struct.unpack(">I", data[position:position + 4])[0]
        chunk_type = data[position + 4:position + 8]
        end = position + 8 + length
        crc_end = end + 4
        if crc_end > len(data):
            fail(f"{path}: truncated {chunk_type.decode('ascii', 'replace')} chunk")
            return False

        expected = struct.unpack(">I", data[end:crc_end])[0]
        actual = zlib.crc32(data[position + 4:end]) & 0xFFFFFFFF
        if expected != actual:
            fail(f"{path}: CRC mismatch in {chunk_type.decode('ascii', 'replace')}")
            valid = False

        seen.add(chunk_type)
        position = crc_end
        if chunk_type == b"IEND":
            break

    if not {b"IHDR", b"IDAT", b"IEND"}.issubset(seen):
        fail(f"{path}: required PNG chunk missing")
        valid = False
    if position != len(data):
        fail(f"{path}: trailing bytes after IEND")
        valid = False

    if valid:
        print(f"PNG OK: {path}")
    return valid


def main() -> int:
    errors = 0

    for path in sorted(ROOT.rglob("*.json")):
        try:
            json.loads(path.read_text(encoding="utf-8"))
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

    icon = ROOT / "icon.png"
    mods_toml = ROOT / "META-INF" / "mods.toml"
    if mods_toml.exists():
        for line in mods_toml.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("logoFile="):
                logo = line.split("=", 1)[1].strip().strip('"')
                if logo and not (ROOT / logo).is_file():
                    fail(f"mods.toml references a missing logo: {logo}")
                    errors += 1

    if errors:
        print(f"Resource validation failed with {errors} error(s).", file=sys.stderr)
        return 1

    print("All Gunun core JSON and PNG resources passed validation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
