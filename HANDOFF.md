# Gunun — project handoff

Updated: 2026-12-11

## Project

- Repository: https://github.com/makarkondrayenkosalym-a11y/gunun
- Minecraft Java: 1.20.1
- Forge: 47.2.20
- Java: 17
- Gradle CI: 8.8
- Mod id: `gunun`
- Package: `com.makar.gunun`
- Branch: `main`
- CI workflow: `.github/workflows/build.yml`

## Current version: v0.3.0 — vanilla renderer rebuild

## Latest verified v0.3.0 artifact

- Code/source commit built: `689c0925e63a89427c4e390f17e42829ce3dd2eb`.
- GitHub Actions run: https://github.com/makarkondrayenkosalym-a11y/gunun/actions/runs/48804745197
- Run result: success, including the resource validator, Gradle build, and artifact upload.
- Artifact ID: `16533156682`.
- Artifact ZIP: `gunun-0.3.0-forge-1.20.1-build.zip`.
- Extracted JAR: `gunun-0.3.0.jar`, 25,527 bytes.
- JAR SHA-256: `92f8ea38cf4bbd98ada762752d8dac39241c8fd3ddd802959842ee1ab85b2f60`.
- The downloaded JAR passes ZIP integrity. All 6 JSON resources parse; the Glock model has 63 elements; six Glock material textures are present. No `Glock17Renderer` or `Glock17Model` class is present.
- The assistant has not launched Minecraft. The user must verify runtime pickup/display in the actual game.


The user repeatedly reported that Minecraft crashed when scrolling to / picking up the Glock. The v0.1.0 and v0.2.0 builds did not resolve the user's crash. The exact crash report has not been supplied, so the precise original exception remains unknown.

The v0.3.0 strategy is intentionally more conservative: **remove the GeckoLib item renderer and make Glock a normal Minecraft Item using a native baked item model**. This eliminates the custom GeoItem renderer path entirely rather than trying to branch around it in GUI rendering.

### Confirmed v0.3.0 code changes

- `Glock17Item.java` now extends only `net.minecraft.world.item.Item`.
- Removed `implements GeoItem`, GeckoLib instance cache, synced animation registration, animation controllers, trigger calls, and `initializeClient`.
- Removed `Glock17Renderer.java` and `Glock17Model.java`.
- Removed calls to animation triggers from server fire/reload methods.
- `ModItems.java` now registers only the real Glock item and 9×19 mm ammunition. The hidden preview-only item was removed.
- `ModCreativeTabs.java` uses the real Glock as its icon, which is safe because it now has a standard baked item model.
- `build.gradle` no longer includes a GeckoLib repository or dependency.
- `mods.toml` no longer declares a GeckoLib dependency.
- Old GeckoLib GeoModel and animation JSON files were removed.
- The previous display-item model and preview texture were removed.
- Previous unused `glock_17.png` texture was removed.
- Russian localization no longer has the hidden display-item translation.

### Native 3D model

- Replaced `assets/gunun/models/item/glock_17.json` with a standard Minecraft baked item model.
- Model contains 63 separate cuboid elements.
- The mesh has a slide shell, stepped top, lower rails, rear plate, muzzle, ejection port, extractor, slide serrations, frame, dust cover, under-barrel rail, angled polymer grip, grip panels, grip base plate, finger grooves, trigger guard, trigger, front/rear sights and external controls.
- Six 16×16 pixel-art material textures are used: `glock_17_metal.png`, `glock_17_frame.png`, `glock_17_grip.png`, `glock_17_detail.png`, `glock_17_steel.png`, and `glock_17_sight.png`.
- The model is static but genuinely 3D in the standard item pipeline.
- The element grip rotation uses a vanilla-supported 22.5-degree Z rotation.
- Standard Minecraft baked item rendering is used in inventory, creative tab, first/third person, dropped-item and fixed/item-frame contexts.

### Gameplay retained

- Glock 17 is a normal Item with stack size 1.
- 17-round magazine stored in ItemStack NBT under `GununLoadedAmmo`.
- 9×19 mm ammunition item and existing crafting recipes retained.
- RMB starts item use; `ComputeFovModifierEvent` still applies the existing 0.72 FOV multiplier while using the Glock.
- LMB is still intercepted by `ClientInputHandler` and sends FIRE to the server.
- R still sends RELOAD while the Glock is in the main hand.
- `GunServerActions` still performs server-side ammo checks, fire interval, ray trace, entity damage, ammo consumption and reload-from-inventory.
- Dedicated creative tab remains.

### Temporary features deliberately disabled

The v0.3.0 stability build does **not** have slide/trigger/magazine animations. Calls to GeckoLib animation triggers were removed. Do not describe the animations as working in this version. Restore animation only after the user confirms that this vanilla-model version no longer crashes. Prefer a new approach that does not reintroduce the old GeoItemRenderer crash path.

### Build validation

`tools/validate_assets.py` was changed to check:
- every JSON resource parses;
- every PNG chunk CRC is correct;
- Glock model has at least 50 baked elements;
- all element bounds are finite and within 0..16;
- model element rotations use the accepted vanilla set (-45, -22.5, 0, 22.5, 45);
- each element has valid faces/UVs;
- all model material texture references resolve to existing PNG files;
- client Java sources contain no GeoItemRenderer / GeoItem / initializeClient / getCustomRenderer / GeckoLib code;
- build.gradle and mods.toml contain no GeckoLib dependency.

CI still runs resource validation before Gradle build and artifact upload.

## Source layout

- `src/main/java/com/makar/gunun/Gunun.java`: mod entrypoint.
- `src/main/java/com/makar/gunun/item/Glock17Item.java`: vanilla Glock Item, use/aim state, magazine NBT.
- `src/main/java/com/makar/gunun/registry/ModItems.java`: Glock and 9 mm item registration.
- `src/main/java/com/makar/gunun/registry/ModCreativeTabs.java`: Gunun weapons tab.
- `src/main/java/com/makar/gunun/client/ClientInputHandler.java`: LMB firing, RMB FOV and reload key listener.
- `src/main/java/com/makar/gunun/client/ClientKeyMappings.java`: R reload key mapping.
- `src/main/java/com/makar/gunun/network/ModNetwork.java`: Forge simple channel.
- `src/main/java/com/makar/gunun/network/GunActionPacket.java`: FIRE/RELOAD packet.
- `src/main/java/com/makar/gunun/server/GunServerActions.java`: server fire and reload.
- `src/main/resources/assets/gunun/models/item/glock_17.json`: native vanilla baked 3D item model.
- `src/main/resources/assets/gunun/textures/item/glock_17_*.png`: six 16×16 material textures.
- `src/main/resources/data/gunun/recipes/`: Glock and ammunition crafting recipes.
- `src/main/resources/assets/gunun/lang/`: language files.
- `src/main/resources/icon.png`: mod icon.
- `tools/validate_assets.py`: pre-build model/texture/source validator.
- `.github/workflows/build.yml`: CI pipeline.
- `README.md`: brief user-facing project docs.
- `HANDOFF.md`: this continuation guide.

## How to test v0.3.0

1. Close Minecraft completely.
2. Remove all previous Gunun JAR files from the profile's `mods` folder. There must be exactly one Gunun version.
3. Put the v0.3.0 JAR in `mods`.
4. GeckoLib is not required by Gunun anymore. It may remain if another installed mod needs it.
5. Launch Forge 1.20.1.
6. Open creative inventory, click the Gunun tab, pick up the Glock, move it between inventory slots, hold it in first person, and drop it.
7. Test RMB aim/FOV, LMB fire, R reload and recipes.

If Minecraft still crashes after the v0.3.0 native-model rebuild, get the actual report from `.minecraft/crash-reports/` (or `logs/latest.log`) and inspect the first exception and Caused by chain. Then diagnose the precise crash; do not make further renderer guesses.

## Known limitations

1. Assistant cannot launch Minecraft on user's PC. A CI-successful JAR is not an in-game runtime test.
2. The exact prior crash cause is unknown without crash-report.
3. The 63-element model is a custom voxel/cuboid-style model; in-game size and orientation still need checking and adjustment.
4. Slide, magazine and trigger animations are temporarily disabled.
5. Fire/reload sound uses vanilla crossbow placeholders.
6. Muzzle flash and casing ejection are minimal/placeholder effects; no ammo HUD or optic overlay.
7. No attachments, X menu, workbench or recipe book yet.
8. Only Glock 17 and 9×19 mm ammunition are implemented.

## Agreed future arsenal

- Pistols: Glock 17, Desert Eagle.
- Revolver: Colt Python (rotating cylinder).
- Shotguns: Remington 870 pump-action and double-barrel.
- Assault rifles: AK-74M, M4A1, SCAR-L.
- Sniper rifles: SVD, AWM, Mosin.
- Grenade launcher: M79 (proposed).
- Future systems: varied ammunition types/recipes, workbench, recipe guidebook, X menu, sights and other physical attachments.

## Next tasks

1. Finish/verify v0.3.0 CI and record artifact id + SHA-256 here.
2. User tests actual pickup, inventory slot movement, first-person display and firing in Minecraft.
3. If crash persists, inspect user's crash-report rather than guessing.
4. Tune vanilla model scale/rotation using in-game screenshots.
5. After stable, explore safe reload/fire animation approach without GeckoLib GeoItemRenderer.
6. Add M4A1 and SVD with the same stable vanilla-render architecture, then develop the rest.

## Instructions to the next GPT

Read this file and inspect the latest `main` branch before editing. Check the newest Actions run and download the artifact belonging to its exact commit. Do not say the client was tested unless someone launches the client.

Do not copy TaCZ models, textures, sounds or code. Treat it as gameplay inspiration only; keep Gunun's implementation and assets original. Fetch the latest file SHA before editing through GitHub. Keep the current vanilla item renderer unless the user confirms stability and a replacement renderer is proven safe.
