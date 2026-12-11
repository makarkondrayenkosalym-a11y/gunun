#!/usr/bin/env python3
"""Fail the build if the native item model or textures can break Minecraft loading."""
from __future__ import annotations

import json
import math
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path("src/main/resources")
ASSETS = ROOT / "assets" / "gunun"
JAVA = Path("src/main/java/com/makar/gunun")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
ALLOWED_ROTATIONS = {-45.0, -22.5, 0.0, 22.5, 45.0}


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
            fail(f"{path}: truncated PNG chunk header")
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
            fail(f"{path}: PNG CRC mismatch in {chunk_type.decode('ascii', 'replace')}")
            valid = False

        seen.add(chunk_type)
        position = crc_end
        if chunk_type == b"IEND":
            break

    if not {b"IHDR", b"IDAT", b"IEND"}.issubset(seen):
        fail(f"{path}: required PNG chunk is missing")
        valid = False
    if position != len(data):
        fail(f"{path}: bytes exist after IEND")
        valid = False
    if valid:
        print(f"PNG OK: {path}")
    return valid


def main() -> int:
    errors = 0
    docs = {}

    for path in sorted(ROOT.rglob("*.json")):
        try:
            docs[path] = json.loads(path.read_text(encoding="utf-8"))
            print(f"JSON OK: {path}")
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            fail(f"{path}: {exc}")
            errors += 1

    model_path = ASSETS / "models" / "item" / "glock_17.json"
    model = docs.get(model_path)
    if model is None:
        fail(f"missing Glock item model: {model_path}")
        errors += 1
    else:
        if model.get("parent") == "builtin/entity":
            fail("Glock must use a native baked item model, not builtin/entity")
            errors += 1

        textures = model.get("textures", {})
        elements = model.get("elements", [])
        if len(elements) < 50:
            fail(f"Glock 3D model has only {len(elements)} elements")
            errors += 1

        for index, element in enumerate(elements):
            start = element.get("from", [])
            end = element.get("to", [])
            if len(start) != 3 or len(end) != 3:
                fail(f"model element {index}: from/to must contain 3 values")
                errors += 1
                continue

            for axis, (a, b) in enumerate(zip(start, end)):
                if not math.isfinite(float(a)) or not math.isfinite(float(b)):
                    fail(f"model element {index}: non-finite coordinate")
                    errors += 1
                elif float(a) < 0 or float(b) > 16 or float(a) >= float(b):
                    fail(f"model element {index}: invalid bounds on axis {axis}: {a}..{b}")
                    errors += 1

            rotation = element.get("rotation")
            if rotation:
                angle = float(rotation.get("angle", 0))
                if rotation.get("axis") not in ("x", "y", "z") or angle not in ALLOWED_ROTATIONS:
                    fail(f"model element {index}: unsupported vanilla rotation")
                    errors += 1

            faces = element.get("faces", {})
            if not faces:
                fail(f"model element {index}: no faces")
                errors += 1
            for face_name, face in faces.items():
                reference = face.get("texture", "")
                if not reference.startswith("#") or reference[1:] not in textures:
                    fail(f"model element {index}/{face_name}: unknown texture reference {reference}")
                    errors += 1
                uv = face.get("uv", [0, 0, 16, 16])
                if len(uv) != 4 or any(float(v) < 0 or float(v) > 16 for v in uv):
                    fail(f"model element {index}/{face_name}: UV coordinates outside 0..16")
                    errors += 1

        for key, resource in textures.items():
            if not isinstance(resource, str) or not resource.startswith("gunun:item/"):
                continue
            texture_name = resource.split("/", 1)[1]
            texture_path = ASSETS / "textures" / "item" / (texture_name + ".png")
            if not texture_path.is_file():
                fail(f"model texture {key} does not exist: {texture_path}")
                errors += 1

        print(f"BAKED MODEL: {len(elements)} 3D elements, {len(textures)} texture references")

    # No custom item renderer/GeckoLib class may remain in the stability rebuild.
    source = ""
    if JAVA.exists():
        for path in JAVA.rglob("*.java"):
            source += path.read_text(encoding="utf-8") + "\n"

    for forbidden in (
        "GeoItemRenderer",
        "implements GeoItem",
        "initializeClient",
        "getCustomRenderer",
        "GeckoLib",
        "SingletonGeoAnimatable",
    ):
        if forbidden in source:
            fail(f"custom rendering code still contains: {forbidden}")
            errors += 1

    for config in (Path("build.gradle"), ROOT / "META-INF" / "mods.toml"):
        if config.exists() and "geckolib" in config.read_text(encoding="utf-8").lower():
            fail(f"GeckoLib dependency remains in {config}")
            errors += 1

    for path in sorted(ROOT.rglob("*.png")):
        try:
            if not validate_png(path):
                errors += 1
        except OSError as exc:
            fail(f"{path}: {exc}")
            errors += 1

    if errors:
        print(f"Validation failed with {errors} error(s).", file=sys.stderr)
        return 1
    print("All native-model, source and PNG validations passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
