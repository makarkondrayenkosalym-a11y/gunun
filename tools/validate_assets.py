#!/usr/bin/env python3
"""Validate the embedded TaCZ Glock pack and its automatic installer."""
from __future__ import annotations

import json
import struct
import sys
import zipfile
import zlib
from pathlib import Path

ROOT = Path("src/main/resources")
PACK = ROOT / "gunun" / "Gunun_Glock_17_TaCZ_0.1.1.zip"
JAVA = Path("src/main/java/com/makar/gunun")
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)


def read_json(archive: zipfile.ZipFile, name: str) -> dict:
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
            fail(f"{name}: truncated PNG chunk")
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
    errors = 0

    if not PACK.is_file():
        fail(f"embedded TaCZ gun pack missing: {PACK}")
        errors += 1
    else:
        try:
            with zipfile.ZipFile(PACK) as archive:
                names = set(archive.namelist())
                bad_member = archive.testzip()
                if bad_member:
                    fail(f"ZIP CRC failure in {bad_member}")
                    errors += 1

                required = {
                    "gunpack.meta.json",
                    "assets/gunun/gunpack_info.json",
                    "assets/gunun/geo_models/gun/glock_17_geo.json",
                    "assets/gunun/display/guns/glock_17_display.json",
                    "assets/gunun/animations/glock_17.animation.json",
                    "assets/gunun/textures/gun/uv/glock_17.png",
                    "assets/gunun/lang/ru_ru.json",
                    "assets/gunun/lang/en_us.json",
                    "data/gunun/index/guns/glock_17.json",
                    "data/gunun/data/guns/glock_17_data.json",
                    "data/gunun/recipes/gun/glock_17.json",
                    "data/gunun/recipes/ammo/9mm.json",
                }
                missing = sorted(required - names)
                if missing:
                    fail(f"ZIP missing required files: {missing}")
                    errors += 1

                metadata = read_json(archive, "gunpack.meta.json")
                if metadata.get("namespace") != "gunun":
                    fail("gunpack namespace must be 'gunun'")
                    errors += 1
                # TaCZ version compatibility is declared by Forge in mods.toml.
                # Leave gunpack.meta.json dependencies empty so the official pack
                # loader does not reject 1.2.0-hotfix / hotfix2 version strings.

                model_doc = read_json(archive, "assets/gunun/geo_models/gun/glock_17_geo.json")
                geometries = model_doc.get("minecraft:geometry")
                if not isinstance(geometries, list) or not geometries:
                    raise ValueError("Glock GeoModel has no minecraft:geometry entry")

                bones = geometries[0].get("bones", [])
                bone_map = {bone.get("name"): bone for bone in bones}
                if len(bone_map) < 10:
                    fail(f"GeoModel has too few bones: {len(bone_map)}")
                    errors += 1

                for bone in bones:
                    parent = bone.get("parent")
                    if parent and parent not in bone_map:
                        fail(f"bone {bone.get('name')} has missing parent {parent}")
                        errors += 1
                    for cube in bone.get("cubes", []):
                        size = cube.get("size", [])
                        origin = cube.get("origin", [])
                        if len(size) != 3 or len(origin) != 3 or any(float(v) <= 0 for v in size):
                            fail(f"invalid or zero-size cube in bone {bone.get('name')}")
                            errors += 1

                required_bones = {"root", "slide", "frame", "grip", "magazine", "trigger",
                                  "righthand", "lefthand", "camera", "muzzle_pos", "shell"}
                missing_bones = sorted(required_bones - set(bone_map))
                if missing_bones:
                    fail(f"GeoModel missing required motion / effect bones: {missing_bones}")
                    errors += 1

                animation_doc = read_json(archive, "assets/gunun/animations/glock_17.animation.json")
                animations = animation_doc.get("animations", {})
                if len(animations) < 20:
                    fail(f"expected a full weapon animation set, found {len(animations)} clips")
                    errors += 1
                for animation_name, animation in animations.items():
                    for bone_name in animation.get("bones", {}):
                        if bone_name not in bone_map:
                            fail(f"animation {animation_name} references unknown bone {bone_name}")
                            errors += 1

                expected_animations = {
                    "static_idle", "draw", "put_away", "aim_start", "aim", "aim_end",
                    "shoot", "reload_tactical", "reload_empty", "inspect", "inspect_empty",
                    "idle", "walk_forward", "walk_backward", "walk_sideway", "walk_aiming",
                    "run_start", "run", "run_hold", "run_end"
                }
                if not expected_animations.issubset(animations):
                    fail(f"missing expected clips: {sorted(expected_animations - set(animations))}")
                    errors += 1

                display = read_json(archive, "assets/gunun/display/guns/glock_17_display.json")
                if display.get("model") != "gunun:gun/glock_17_geo":
                    fail("Glock display model reference is invalid")
                    errors += 1
                if display.get("texture") != "gunun:gun/uv/glock_17":
                    fail("Glock display texture reference is invalid")
                    errors += 1
                if display.get("animation") != "gunun:glock_17":
                    fail("Glock display animation reference is invalid")
                    errors += 1
                if display.get("state_machine") != "tacz:default_state_machine_v2":
                    fail("Glock should use TaCZ default state machine v2")
                    errors += 1
                muzzle = display.get("muzzle_flash", {})
                shell = display.get("shell", {})
                if muzzle.get("type") != "renew" or muzzle.get("smoke_particle_count", 0) <= 0:
                    fail("Glock display must enable TaCZ muzzle flash and smoke")
                    errors += 1
                if shell.get("living_time", 0) <= 0:
                    fail("Glock display must configure casing ejection")
                    errors += 1

                gun_index = read_json(archive, "data/gunun/index/guns/glock_17.json")
                gun_data = read_json(archive, "data/gunun/data/guns/glock_17_data.json")
                if gun_index.get("display") != "gunun:glock_17_display":
                    fail("Glock index display reference is invalid")
                    errors += 1
                if gun_index.get("data") != "gunun:glock_17_data":
                    fail("Glock index data reference is invalid")
                    errors += 1
                if gun_data.get("ammo_amount") != 17:
                    fail("Glock magazine capacity must be 17")
                    errors += 1
                if gun_data.get("ammo") != "tacz:9mm":
                    fail("Glock must use the TaCZ 9mm ammo definition")
                    errors += 1

                texture_path = "assets/gunun/textures/gun/uv/glock_17.png"
                if texture_path not in names:
                    fail("Glock texture is missing")
                    errors += 1
                else:
                    if not validate_png(archive.read(texture_path), texture_path):
                        errors += 1

                for path in sorted(names):
                    if path.lower().endswith(".png") and path != texture_path:
                        if not validate_png(archive.read(path), path):
                            errors += 1

                ru = read_json(archive, "assets/gunun/lang/ru_ru.json")
                en = read_json(archive, "assets/gunun/lang/en_us.json")
                for locale_name, locale in (("ru_ru", ru), ("en_us", en)):
                    for key in ("gunun.gun.glock_17.name", "gunun.gun.glock_17.desc"):
                        if key not in locale:
                            fail(f"{locale_name} is missing {key}")
                            errors += 1

                print(
                    f"TaCZ pack OK: {len(names)} files, {len(bone_map)} bones, "
                    f"{sum(len(b.get('cubes', [])) for b in bones)} cubes, "
                    f"{len(animations)} animation clips."
                )

        except (zipfile.BadZipFile, ValueError, KeyError) as exc:
            fail(str(exc))
            errors += 1

    installer_path = JAVA / "compat" / "tacz" / "TaczPackInstaller.java"
    if not installer_path.is_file():
        fail(f"TaCZ auto-installer source missing: {installer_path}")
        errors += 1
    else:
        source = installer_path.read_text(encoding="utf-8")
        for token in ("Gunun_Glock_17_TaCZ_0.1.0.zip", 'resolve("tacz")', "Gunun_Glock_17.zip"):
            if token not in source:
                fail(f"TaCZ installer is missing expected token: {token}")
                errors += 1

    mods_toml = ROOT / "META-INF" / "mods.toml"
    if not mods_toml.is_file() or 'modId="tacz"' not in mods_toml.read_text(encoding="utf-8"):
        fail("mods.toml must declare TaCZ as a required dependency")
        errors += 1

    entrypoint = JAVA / "Gunun.java"
    if entrypoint.is_file():
        source = entrypoint.read_text(encoding="utf-8")
        if "TaczPackInstaller.install()" not in source:
            fail("Gunun entrypoint does not invoke the TaCZ pack installer")
            errors += 1
        if "ModCreativeTabs.TABS.register" in source:
            fail("retired vanilla Gunun creative tab must not be registered")
            errors += 1

    # Old vanilla recipes would create a duplicate non-TaCZ Glock; they must stay removed.
    for retired in (
        ROOT / "data/gunun/recipes/glock_17.json",
        ROOT / "data/gunun/recipes/nine_mm_round.json",
    ):
        if retired.exists():
            fail(f"retired vanilla recipe must be removed: {retired}")
            errors += 1

    if errors:
        print(f"TaCZ integration validation failed with {errors} error(s).", file=sys.stderr)
        return 1

    print("All Gunun TaCZ integration checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
