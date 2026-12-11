#!/usr/bin/env python3
"""Validate the embedded TaCZ gun pack before Gunun is built."""
from __future__ import annotations

import json
import struct
import sys
import zipfile
import zlib
from pathlib import Path

ROOT = Path("src/main/resources")
PACK = ROOT / "gunun" / "Gunun_Glock_17_TaCZ_0.1.0.zip"
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)


def parse_json(archive: zipfile.ZipFile, name: str) -> dict:
    try:
        return json.loads(archive.read(name).decode("utf-8"))
    except KeyError as exc:
        raise ValueError(f"missing pack JSON: {name}") from exc
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid JSON in {name}: {exc}") from exc


def validate_png(data: bytes, name: str) -> bool:
    if not data.startswith(PNG_SIG):
        fail(f"{name}: invalid PNG signature")
        return False

    position = 8
    seen = set()
    ok = True
    while position < len(data):
        if position + 12 > len(data):
            fail(f"{name}: truncated PNG chunk header")
            return False

        length = struct.unpack(">I", data[position:position + 4])[0]
        chunk_type = data[position + 4:position + 8]
        end = position + 8 + length
        crc_end = end + 4
        if crc_end > len(data):
            fail(f"{name}: truncated {chunk_type.decode('ascii', 'replace')} chunk")
            return False

        expected = struct.unpack(">I", data[end:crc_end])[0]
        actual = zlib.crc32(data[position + 4:end]) & 0xFFFFFFFF
        if expected != actual:
            fail(f"{name}: CRC mismatch in {chunk_type.decode('ascii', 'replace')}")
            ok = False

        seen.add(chunk_type)
        position = crc_end
        if chunk_type == b"IEND":
            break

    if not {b"IHDR", b"IDAT", b"IEND"}.issubset(seen) or position != len(data):
        fail(f"{name}: incomplete PNG structure")
        ok = False
    return ok


def main() -> int:
    if not PACK.is_file():
        fail(f"embedded TaCZ gun pack missing: {PACK}")
        return 1

    errors = 0
    try:
        with zipfile.ZipFile(PACK) as archive:
            bad_member = archive.testzip()
            if bad_member:
                fail(f"ZIP CRC failure in {bad_member}")
                errors += 1

            names = set(archive.namelist())
            required = {
                "gunpack.meta.json",
                "assets/gunun/gunpack_info.json",
                "assets/gunun/geo_models/gun/glock_17_geo.json",
                "assets/gunun/display/guns/glock_17_display.json",
                "assets/gunun/animations/glock_17.animation.json",
                "data/gunun/index/guns/glock_17.json",
                "data/gunun/data/guns/glock_17_data.json",
                "data/gunun/recipes/gun/glock_17.json",
                "data/gunun/recipes/ammo/9mm.json",
            }
            missing = sorted(required - names)
            if missing:
                fail(f"ZIP is missing required gun-pack files: {missing}")
                errors += 1

            metadata = parse_json(archive, "gunpack.meta.json")
            if metadata.get("namespace") != "gunun":
                fail("gunpack.meta.json namespace must be 'gunun'")
                errors += 1
            if "tacz" not in metadata.get("dependencies", {}):
                fail("gunpack.meta.json must declare TaCZ as a dependency")
                errors += 1

            model_doc = parse_json(archive, "assets/gunun/geo_models/gun/glock_17_geo.json")
            geometries = model_doc.get("minecraft:geometry")
            if not isinstance(geometries, list) or not geometries:
                raise ValueError("Glock GeoModel has no minecraft:geometry entry")

            geometry = geometries[0]
            bones = geometry.get("bones", [])
            bone_map = {bone.get("name"): bone for bone in bones}
            if len(bone_map) < 10:
                fail(f"GeoModel has too few bones: {len(bone_map)}")
                errors += 1

            for bone in bones:
                parent = bone.get("parent")
                if parent and parent not in bone_map:
                    fail(f"bone {bone.get('name')} references missing parent {parent}")
                    errors += 1
                for cube in bone.get("cubes", []):
                    size = cube.get("size", [])
                    origin = cube.get("origin", [])
                    if len(size) != 3 or len(origin) != 3 or any(float(v) <= 0 for v in size):
                        fail(f"invalid or zero-size cube in bone {bone.get('name')}")
                        errors += 1

            animation_doc = parse_json(archive, "assets/gunun/animations/glock_17.animation.json")
            animations = animation_doc.get("animations", {})
            if len(animations) < 15:
                fail(f"expected a full weapon animation set, found {len(animations)} clips")
                errors += 1
            for animation_name, animation in animations.items():
                for bone_name in animation.get("bones", {}):
                    if bone_name not in bone_map:
                        fail(f"animation {animation_name} references unknown bone {bone_name}")
                        errors += 1

            display = parse_json(archive, "assets/gunun/display/guns/glock_17_display.json")
            if display.get("model") != "gunun:gun/glock_17_geo":
                fail("Glock display model reference is invalid")
                errors += 1
            if display.get("animation") != "gunun:glock_17":
                fail("Glock display animation reference is invalid")
                errors += 1
            if display.get("state_machine") != "tacz:default_state_machine_v2":
                fail("Glock should use TaCZ default state machine v2")
                errors += 1

            gun_index = parse_json(archive, "data/gunun/index/guns/glock_17.json")
            gun_data = parse_json(archive, "data/gunun/data/guns/glock_17_data.json")
            if gun_index.get("display") != "gunun:glock_17_display":
                fail("Glock index display reference is invalid")
                errors += 1
            if gun_index.get("data") != "gunun:glock_17_data":
                fail("Glock index data reference is invalid")
                errors += 1
            if gun_data.get("ammo_amount") != 17:
                fail("Glock magazine capacity must be 17")
                errors += 1

            for name in sorted(names):
                if name.lower().endswith(".png"):
                    if not validate_png(archive.read(name), name):
                        errors += 1

            print(
                f"TaCZ pack OK: {len(names)} files, {len(bone_map)} bones, "
                f"{sum(len(b.get('cubes', [])) for b in bones)} cubes, "
                f"{len(animations)} animation clips."
            )

    except (zipfile.BadZipFile, ValueError, KeyError) as exc:
        fail(str(exc))
        errors += 1

    if errors:
        print(f"TaCZ pack validation failed with {errors} error(s).", file=sys.stderr)
        return 1

    print("All embedded TaCZ gun-pack checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
