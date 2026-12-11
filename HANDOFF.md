# Gunun — project handoff

Updated: 2026-12-11

## Project and runtime

- Repository: https://github.com/makarkondrayenkosalym-a11y/gunun
- Minecraft Java Edition: 1.20.1
- Loader: Forge 47.2.20
- Java: 17
- Mod id: gunun
- Package: com.makar.gunun
- Main branch: main
- CI workflow: .github/workflows/build.yml

## Current playable Glock delivery: standalone TaCZ gun pack

Important architecture decision: the playable Glock 17 is delivered as a separate TaCZ gun-pack ZIP. It is not embedded into the Gunun Forge JAR and it does not use a custom Gunun GeoItemRenderer. TaCZ is required to load and operate this weapon pack; the Gunun core JAR is not required for the pack itself.

The ZIP was created from the user's uploaded glock.bbmodel and texture.png. A standalone local copy in the current conversation runtime is:

- /mnt/data/Gunun_Glock_17_TaCZ_0.1.1.zip
- Size: 9,193 bytes
- SHA-256: f7717963a429129b1ea292cc1b720b2ddcd67d6a30c577d3115c060149787a43

This exact ZIP was checked with Python zipfile.testzip(); all ZIP members passed CRC. All JSON files parse, the GeoModel has 16 bones / 22 cuboids, 25 animation clips exist, all animation bone references resolve, the gun data has a 17-round magazine, and the model texture passes PNG structure and CRC validation.

Do not use the incomplete embedded ZIP blobs that were briefly committed to GitHub during an abandoned auto-installer attempt. Both the old auto-installer and embedded ZIP resource have now been removed from the repo. Use the standalone verified ZIP linked in the current conversation, not any old binary ZIP from GitHub.

## Installation

1. Install Minecraft Java 1.20.1 Forge 47.x.
2. Install TaCZ Forge 1.20.1. Current recommended release: tacz-forge-1.20.1-1.2.0-hotfix2.jar (released 2026-12-07).
3. Close Minecraft.
4. In the active instance's game directory (same directory as mods), create a folder named tacz if needed.
5. Copy Gunun_Glock_17_TaCZ_0.1.1.zip directly into .minecraft/tacz/. Do not extract it.
6. Restart Minecraft; TaCZ scans the tacz directory for gun-pack ZIPs.

Expected layout:
.minecraft/mods/tacz-forge-1.20.1-1.2.0-hotfix2.jar
.minecraft/tacz/Gunun_Glock_17_TaCZ_0.1.1.zip

The standalone gun pack requires TaCZ. Gunun's Forge JAR is not required for the gun pack to load. Do not copy TaCZ's models, textures, animation files or sounds into Gunun; the pack uses original Gunun/user assets and references TaCZ's engine effects and built-in sound registry.

## What the TaCZ runtime supplies

- First-/third-person weapon hold, left/right hand poses and ADS position.
- Draw / put-away, idle, walk and run state machine.
- ADS/FOV interpolation and camera recoil / weapon kick.
- TaCZ ballistic bullet handling.
- TaCZ muzzle flash and smoke particles.
- Physical casing ejection.
- Tactical reload and empty reload flows.
- TaCZ sound integration.
- TaCZ gun smith table recipes and weapon listing.

## Gun pack contents

- Namespace: gunun.
- Gun: Glock 17.
- Magazine: 17 rounds.
- Ammo type: TaCZ 9mm.
- TaCZ state machine: tacz:default_state_machine_v2.
- Animation resource: gunun:glock_17.
- Model resource: gunun:gun/glock_17_geo.
- Texture resource: gunun:gun/uv/glock_17.
- Muzzle flash: TaCZ renew preset, smoke particle count 14.
- Shell ejection: configured with 1.1 second living time.
- Gun data: semi-auto, recoil curves and projectile values.
- Recipes: TaCZ gun smith table recipe for Glock and TaCZ 9mm ammo.

## 25 animation clips

static_idle, static_bolt_caught, draw, put_away, aim_start, aim, aim_end, shoot, reload_tactical, reload_empty, inspect, inspect_empty, bolt, slide, slide_idle, slide_back, idle, walk_forward, walk_backward, walk_sideway, walk_aiming, run_start, run, run_hold, run_end.

Animations are original Gunun clips using the TaCZ state machine contract. They are not copied from TaCZ assets.

## Honest model limitations

The user's uploaded Blockbench model is an early greybox draft:
- The source had 23 cuboids; one zero-volume element was removed.
- The supplied texture is mostly flat grey and only 16×16.
- Source model groups were not split into named moving components and all cube elements were originally generically named.
- Converted GeoModel has helper bones for root, slide, frame, grip, magazine, barrel, trigger, hands, camera, muzzle, shell, bullet and related constraints. Some assignments are provisional.
- The pack has 16 bones and 22 geometry cuboids; it is not yet a detailed, high-quality Glock mesh.
- TaCZ can make aim/recoil/muzzle flash/smoke/casing/reload feel more dynamic, but it does not magically add detail to the user's geometry.
- For a polished model, request a new Blockbench file with independently named groups: slide, frame, grip, magazine, barrel, trigger, sights, and a detailed UV PNG texture. Do not advise the user to scale the model down inside the Item format; accept a Free Model and normalize its scale during conversion.

## Gunun Forge core project status

The Forge core project remains in the repo for future Gunun systems and legacy item data:
- Gunun.java registers legacy ModItems and ModNetwork.
- It does not register the old separate Gunun creative tab.
- The old vanilla Glock and ammo recipe JSON files were removed when the TaCZ pack became the playable implementation.
- TaczPackInstaller.java was deleted; there is no binary ZIP auto-copy mechanism.
- The incomplete binary ZIP resource was removed.
- mods.toml no longer requires TaCZ as a Forge dependency. TaCZ is required by the standalone pack, not by the core JAR.
- build.gradle remains version 0.4.0, Minecraft 1.20.1 Forge 47.2.20, Java 17.
- CI runs JSON/PNG validation then Gradle build. This core JAR does not itself contain the playable Glock pack.

## Source structure

- src/main/java/com/makar/gunun/Gunun.java: core mod entrypoint.
- src/main/java/com/makar/gunun/item/Glock17Item.java: old vanilla item for legacy compatibility.
- src/main/java/com/makar/gunun/registry/ModItems.java: legacy item registrations.
- src/main/java/com/makar/gunun/registry/ModCreativeTabs.java: old tab implementation; currently not registered.
- src/main/java/com/makar/gunun/client/ClientInputHandler.java: old vanilla Glock input/FOV handlers; not used by the TaCZ pack.
- src/main/java/com/makar/gunun/client/ClientKeyMappings.java: old reload key mapping.
- src/main/java/com/makar/gunun/network/ModNetwork.java and GunActionPacket.java: old core network.
- src/main/java/com/makar/gunun/server/GunServerActions.java: old vanilla weapon server logic; not used by TaCZ pack.
- src/main/resources/assets/gunun/models/item/glock_17.json: old vanilla model fallback, not used by TaCZ gun pack.
- src/main/resources/assets/gunun/textures/item/glock_17_*.png: old vanilla textures.
- src/main/resources/assets/gunun/lang/: language files.
- src/main/resources/icon.png: mod icon.
- tools/validate_assets.py: checks JSON and PNG resource integrity in the core project.
- .github/workflows/build.yml: core project CI.
- README.md: standalone TaCZ gun pack installation notes.
- HANDOFF.md: this continuation guide.

## Latest remaining issue / what is not verified

The standalone ZIP is locally verified. The auto-installer approach failed because a binary ZIP manually pasted into a GitHub blob was corrupted. We intentionally removed that embedded ZIP and auto-installer; do not reintroduce the automatic copy approach without a reliable binary upload pipeline.

The TaCZ pack has not yet been launched and tested inside Minecraft. A valid ZIP and successful Gunun core build do not prove TaCZ accepts every data/display field or that animations align visually. User needs to install TaCZ 1.2.0-hotfix2 plus the standalone ZIP and test. If the gun does not appear or errors occur, obtain .minecraft/logs/latest.log and diagnose the actual TaCZ pack loader/animation error.

## Next tasks

1. User installs TaCZ Forge 1.20.1 1.2.0-hotfix2 and copies the standalone ZIP into .minecraft/tacz/.
2. Verify Glock appears in TaCZ's gun list / creative tab and that it can be equipped.
3. Test ADS, idle hold, draw/put-away, recoil, muzzle flash, smoke, shell ejection, and tactical/empty reload.
4. If any pack loading error occurs, request latest.log and fix exact JSON/data/display fields.
5. Ask user for a refined .bbmodel with separate named parts and detailed texture; convert and retune animation pivots.
6. After Glock is approved, add M4A1 and SVD through the same TaCZ gun-pack system.
7. Then add Desert Eagle, Colt Python, shotguns, additional rifles/snipers and launcher, along with ammo and crafting designs.

## Instructions to the next GPT

Read this file and inspect the latest main branch first. The playable Glock asset is the standalone local ZIP from this conversation, not an embedded GitHub binary blob. Do not claim the pack was tested in Minecraft until the user tests it. Do not use any broken embedded zip that was temporarily committed. TaCZ 1.20.1 Forge hotfix2 is the current recommended runtime.

Do not copy TaCZ models, textures, sounds or animation assets. Keep Gunun's model and animation files original and use TaCZ only as a runtime/framework and for its built-in effects.
