#!/usr/bin/env python3
"""Validate Gunun's resources and GeckoLib model graph before Gradle packaging."""
from __future__ import annotations

import json
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path("src/main/resources")
ASSETS = ROOT / "assets" / "gunun"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)


def validate_png(path: Path) -> bool:
    data = path.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        fail(f"{path}: invalid PNG signature")
        return False

    position = len(PNG_SIGNATURE)
    seen_ihdr = seen_idat = seen_iend = False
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
        expected = struct.unpack(">I", data[end:crc_end])[0]
        actual = zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF
        if actual != expected:
            fail(f"{path}: CRC mismatch in {chunk_type.decode('ascii', 'replace')}")
            valid = False

        if chunk_type == b"IHDR":
            if seen_ihdr or length != 13:
                fail(f"{path}: invalid IHDR")
                valid = False
            else:
                width, height, *_ = struct.unpack(">IIBBBBB", chunk_data)
                if width <= 0 or height <= 0:
                    fail(f"{path}: invalid dimensions")
                    valid = False
            seen_ihdr = True
        elif chunk_type == b"IDAT":
            seen_idat = True
        elif chunk_type == b"IEND":
            if length != 0:
                fail(f"{path}: non-empty IEND")
                valid = False
            seen_iend = True
            position = crc_end
            break
        position = crc_end

    if not (seen_ihdr and seen_idat and seen_iend):
        fail(f"{path}: missing required PNG chunks")
        valid = False
    if position != len(data):
        fail(f"{path}: trailing bytes after IEND")
        valid = False
    if valid:
        print(f"PNG OK: {path}")
    return valid


def validate_geometry(path: Path, document: dict) -> tuple[bool, set[str]]:
    valid = True
    geometries = document.get("minecraft:geometry")
    if not isinstance(geometries, list) or not geometries:
        fail(f"{path}: no minecraft:geometry array")
        return False, set()

    bone_names: set[str] = set()
    parent_map: dict[str, str | None] = {}
    for geometry in geometries:
        description = geometry.get("description", {})
        tw = description.get("texture_width", 0)
        th = description.get("texture_height", 0)
        bones = geometry.get("bones", [])
        for bone in bones:
            name = bone.get("name")
            if not name or name in bone_names:
                fail(f"{path}: missing or duplicate bone name {name!r}")
                valid = False
                continue
            bone_names.add(name)
            parent = bone.get("parent")
            parent_map[name] = parent
            if parent is not None and not isinstance(parent, str):
                fail(f"{path}: invalid parent value on bone {name}")
                valid = False

            for cube in bone.get("cubes", []):
                size = cube.get("size", [])
                origin = cube.get("origin", [])
                uv = cube.get("uv", [])
                if len(size) != 3 or len(origin) != 3 or any(float(v) <= 0 for v in size):
                    fail(f"{path}: invalid cube geometry in bone {name}")
                    valid = False
                if len(uv) != 2 or not (0 <= uv[0] < tw and 0 <= uv[1] < th):
                    fail(f"{path}: UV origin outside {tw}x{th} atlas in bone {name}")
                    valid = False

    for name, parent in parent_map.items():
        if parent and parent not in bone_names:
            fail(f"{path}: bone {name} has missing parent {parent}")
            valid = False

    # Detect parent cycles (for example a root bone parented to itself).
    for start in bone_names:
        seen: set[str] = set()
        current: str | None = start
        while current:
            if current in seen:
                fail(f"{path}: bone-parent cycle detected at {current}")
                valid = False
                break
            seen.add(current)
            current = parent_map.get(current)

    cube_count = sum(len(b.get("cubes", [])) for g in geometries for b in g.get("bones", []))
    if valid:
        print(f"GEO OK: {path} ({len(bone_names)} bones, {cube_count} cubes)")
    return valid, bone_names


def check_texture_reference(source: Path, texture: str) -> bool:
    if not texture.startswith("gunun:"):
        return True
    resource = texture.split(":", 1)[1]
    parts = resource.split("/", 1)
    if len(parts) != 2:
        fail(f"{source}: malformed texture reference {texture}")
        return False
    texture_path = ASSETS / "textures" / parts[0] / (parts[1] + ".png")
    if not texture_path.is_file():
        fail(f"{source}: referenced texture not found: {texture_path}")
        return False
    return True


def main() -> int:
    if not ROOT.is_dir():
        fail(f"resource directory not found: {ROOT}")
        return 1

    errors = 0
    documents: dict[Path, dict] = {}
    for path in sorted(ROOT.rglob("*.json")):
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
            documents[path] = document
            print(f"JSON OK: {path}")
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            fail(f"{path}: {exc}")
            errors += 1

    geometry_bones: dict[str, set[str]] = {}
    for path, document in documents.items():
        if path.name.endswith(".geo.json"):
            valid, names = validate_geometry(path, document)
            errors += 0 if valid else 1
            geometry_bones[path.name.removesuffix(".geo.json")] = names

    for path, document in documents.items():
        if path.name.endswith(".animation.json"):
            stem = path.name.removesuffix(".animation.json")
            names = geometry_bones.get(stem)
            if names is None:
                fail(f"{path}: matching .geo.json model not found")
                errors += 1
                continue
            for animation_name, animation in document.get("animations", {}).items():
                for bone_name in animation.get("bones", {}):
                    if bone_name not in names:
                        fail(f"{path}: animation {animation_name} references missing bone {bone_name}")
                        errors += 1

        for texture in document.get("textures", {}).values():
            if isinstance(texture, str) and not check_texture_reference(path, texture):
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
        toml_text = mods_toml.read_text(encoding="utf-8")
        for line in toml_text.splitlines():
            line = line.strip()
            if line.startswith("logoFile="):
                logo = line.split("=", 1)[1].strip().strip('"')
                if logo and not (ROOT / logo).is_file():
                    fail(f"mods.toml references missing logo: {logo}")
                    errors += 1

    # Ensure the crash-prone creative renderer path is kept separate from GeckoLib.
    renderer = Path("src/main/java/com/makar/gunun/client/renderer/Glock17Renderer.java")
    if renderer.exists():
        source = renderer.read_text(encoding="utf-8")
        for required in ("FIRST_PERSON_RIGHT_HAND", "THIRD_PERSON_LEFT_HAND", "ModItems.GLOCK_17_DISPLAY", "super.renderByItem"):
            if required not in source:
                fail(f"{renderer}: missing GUI-safe rendering branch token {required}")
                errors += 1

    if errors:
        print(f"Asset validation failed with {errors} error(s).", file=sys.stderr)
        return 1
    print("All resource JSON, PNG, geometry and animation checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
