# Gunun

Gunun is a custom TaCZ gun-pack addon for **Minecraft Java 1.20.1 / Forge**.

## Current release candidate: 0.4.0

This build moves the playable Glock 17 into TaCZ's gun-pack system. Gunun embeds its own ZIP gun pack and copies it to:

`<Minecraft game directory>/tacz/Gunun_Glock_17.zip`

TaCZ discovers that archive on the next resource-pack scan. The pack is not a copied TaCZ default Glock: it uses the user's supplied Blockbench model and texture, plus original Gunun animation clips and data.

### TaCZ provides the runtime systems

- First-person weapon holding and two-hand poses.
- Draw / put-away and idle states.
- ADS positioning, camera FOV interpolation and aim pose.
- Camera recoil and weapon kick.
- Bullet entities / ballistic hits, instead of the old Gunun hitscan.
- Muzzle flash and smoke particle effects.
- Physical casing ejection and shell lifetime / velocity.
- Reload and empty-magazine states.
- TaCZ sound playback integration.
- TaCZ gun smith table recipes and its weapon creative listing.

The Gunun pack contains original animation tracks and gun data. It references TaCZ's runtime flash, smoke, casing and sound systems; it does not include TaCZ's copyrighted model, texture, animation or sound files.

## Requirements

- Minecraft Java 1.20.1.
- Minecraft Forge 47.2.x (the project CI uses 47.2.20).
- **TaCZ Forge 1.20.1, version 1.2.0-hotfix or newer.** The current recommended file is `tacz-forge-1.20.1-1.2.0-hotfix2.jar`.
- Java 17.

Gunun v0.4.0 requires TaCZ. The NeoForge 1.21.1 build is not compatible.

## Install

1. Close Minecraft.
2. Remove older Gunun JAR files from the profile's `mods` folder. Keep only the new v0.4.0 JAR.
3. Install TaCZ Forge 1.20.1 version 1.2.0 or newer in the same profile.
4. Put `gunun-0.4.0.jar` into `mods`.
5. Launch the game. Gunun installs its embedded gun pack automatically to `.minecraft/tacz/Gunun_Glock_17.zip`.
6. Open TaCZ's gun list / creative tab. If TaCZ does not show the pack on the first launch, restart once so its external pack scanner loads the newly installed ZIP.

If an earlier Gunun gun pack with the same name already exists, Gunun backs it up under `.minecraft/tacz_backup/gunun/` before updating it.

## User model status

The supplied Blockbench file is an early greybox draft: 22 usable cuboids, one zero-volume element removed, a 16×16 mostly flat texture, and no authored animation tracks. The current converted model has helper bones for root, frame, slide, grip, magazine, barrel, trigger, hands, camera, muzzle, shell and constraints. Some part assignments are provisional because the source groups were not separated into named moving components.

The animation pack currently supplies TaCZ-compatible draw, idle, aim, shoot, tactical reload, empty reload, inspect, bolt / slide and locomotion clips. Final alignment and separate physical slide / magazine movement need in-game testing and, for best results, a refined Blockbench model with individually named groups.

## Controls

Use the TaCZ controls configured in Minecraft's Controls menu. TaCZ owns weapon firing, reload, aiming, animation timing, recoil and bullet handling for this pack. Gunun's old vanilla Glock item is retained only for old-world compatibility and is no longer added to a separate Gunun creative tab.

## Validation

GitHub Actions runs `tools/validate_assets.py` before Gradle. It checks the embedded ZIP structure, metadata, model bone hierarchy, animation bone references, display configuration, recipes and PNG CRCs.
