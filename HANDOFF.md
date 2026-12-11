# Gunun — project handoff

Updated: 2026-12-11

## Repository and technical baseline

- Repository: https://github.com/makarkondrayenkosalym-a11y/gunun
- Minecraft Java Edition: 1.20.1
- Mod loader: Minecraft Forge 47.2.20
- Java: 17
- Gradle CI: 8.8
- GeckoLib: Forge 1.20.1, 4.4.9
- Mod id: `gunun`
- Main Java package: `com.makar.gunun`
- Default branch: `main`
- CI workflow: `.github/workflows/build.yml`

The repo was empty when work started; the ForgeGradle project was created from scratch.

## Latest bug report and fix: creative inventory crash

### User-visible symptoms

- No separate Gunun weapons creative tab was present.
- The Glock appeared in the vanilla Combat tab.
- Scrolling the Combat tab down to the Glock entry caused Minecraft to crash as the item was about to become visible.

### Confirmed defects found in the previous JAR

The previous JAR's `assets/gunun/textures/item/glock_17.png` was a malformed PNG. A PNG decoder reported a bad IDAT chunk checksum (bad header checksum / CRC). The previous `icon.png` was also truncated and failed image decoding.

A malformed item texture is loaded when Minecraft first renders that item in the creative inventory. This precisely matches the timing reported by the user, so it is the strongest identified cause of the crash. The original user crash-report was not supplied, so the exact Java exception/stack trace has not independently been confirmed.

### Changes committed to main

- Replaced `glock_17.png` with a valid 256×256 PNG atlas.
- Replaced `icon.png` with a valid 256×256 PNG derived from the user's supplied red/black/yellow image.
- Added `ModCreativeTabs.java` using `DeferredRegister<CreativeModeTab>`.
- Registered the new `gunun:weapons` tab in `Gunun.java`.
- Positioned the tab before the vanilla Combat tab using `withTabsBefore(CreativeModeTabs.COMBAT)`.
- Put Glock 17 and 9×19 mm rounds into the new tab.
- Removed the old `CreativeTabEvents.java` subscriber that inserted both items into the vanilla Combat tab.
- Added `itemGroup.gunun.weapons` translations: English `Gunun Weapons`, Russian `Оружие Gunun`.
- Added `tools/validate_assets.py`, which uses only Python's standard library to validate every resource JSON and each PNG chunk CRC, including the IDAT data.
- Added a CI step to run `python tools/validate_assets.py` before Gradle builds the JAR.

### Verification already completed

- GitHub Actions run `48798295614` built successfully after the creative tab and PNG fixes; artifact ID `16529740139`.
- The downloaded JAR was inspected as a ZIP; it contains `ModCreativeTabs.class` and no longer contains `CreativeTabEvents.class`.
- Both `icon.png` and `glock_17.png` were decoded and every PNG chunk CRC was checked successfully; no CRC errors.
- All 8 JSON resource files in the JAR parsed successfully.
- Russian and English tab labels are present.
- GitHub Actions run `48798448034` completed successfully, including resource validation, Gradle build, and artifact upload. Artifact ID: `16529455941`; downloaded JAR SHA-256: `78e04af7be45ca0fcfdcf5957d7781468fe9a22ed59d7bc624528f029b1e4fe1`.

### Remaining confirmation

The game client has not yet been launched by the assistant. The user must check the new JAR in Minecraft. The fixed JAR downloaded from artifact `16529455941` is 29,681 bytes; it contains the new tab renderer/registration class, all 8 JSON files parse, and all 3 PNG files pass CRC validation. If the game still crashes, ask for the newest file from `crash-reports/` or the relevant `latest.log` and diagnose the actual exception. Do not insist the PNG was the only possible cause without the crash-report.

## Current implementation: Glock 17 prototype

### Main source files

- `build.gradle`: ForgeGradle, Forge and GeckoLib dependencies.
- `settings.gradle`, `gradle.properties`: Gradle setup.
- `src/main/java/com/makar/gunun/Gunun.java`: mod entrypoint; registers items, creative tab and network.
- `src/main/java/com/makar/gunun/registry/ModItems.java`: Glock and 9 mm item registration.
- `src/main/java/com/makar/gunun/registry/ModCreativeTabs.java`: dedicated weapons tab.
- `src/main/java/com/makar/gunun/item/Glock17Item.java`: animated GeoItem, triggerable animations and NBT ammo state.
- `src/main/java/com/makar/gunun/client/renderer/Glock17Model.java`: GeckoLib model, texture and animation paths.
- `src/main/java/com/makar/gunun/client/renderer/Glock17Renderer.java`: item renderer.
- `src/main/java/com/makar/gunun/client/ClientInputHandler.java`: input handling, FOV modifier and firing input.
- `src/main/java/com/makar/gunun/client/ClientKeyMappings.java`: reload key R.
- `src/main/java/com/makar/gunun/network/ModNetwork.java`, `GunActionPacket.java`: client-server action packet.
- `src/main/java/com/makar/gunun/server/GunServerActions.java`: server-authoritative firing and reload logic.
- `src/main/resources/assets/gunun/geckolib/models/item/glock_17.geo.json`: custom low-poly 3D geometry.
- `src/main/resources/assets/gunun/geckolib/animations/item/glock_17.animation.json`: aim, aim_end, shoot and reload keyframes.
- `src/main/resources/assets/gunun/textures/item/glock_17.png`: repaired 256×256 Glock atlas.
- `src/main/resources/assets/gunun/textures/item/nine_mm_round.png`: ammo sprite.
- `src/main/resources/assets/gunun/models/item/`: item model definitions.
- `src/main/resources/data/gunun/recipes/`: Glock and ammo recipes.
- `src/main/resources/assets/gunun/lang/en_us.json`, `ru_ru.json`: language strings and creative tab labels.
- `src/main/resources/icon.png`: repaired PNG version of the user's icon image.
- `tools/validate_assets.py`: JSON and PNG integrity validation.
- `.github/workflows/build.yml`: CI build and resource validation.
- `HANDOFF.md`: this handoff.

### Controls

- **RMB**: begin aiming while held. The item's use state triggers the `aim` animation; releasing triggers `aim_end`.
- **LMB**: send FIRE packet; vanilla attack is canceled for the Glock.
- **R**: reload from 9×19 mm rounds in inventory.

### Implemented gameplay

- Glock 17 item; stacks to 1.
- 17-round internal magazine count saved on the weapon ItemStack NBT.
- 9×19 mm round item.
- Ammo recipe yields 8 rounds from copper ingot + iron nugget + gunpowder.
- Glock recipe uses iron, leather, copper and redstone.
- Server-authoritative hitscan ray trace, block obstruction check, entity hit, 7 damage, 48-block max range, 5-tick fire interval.
- Reload fills the internal magazine from 9×19 mm ammo in inventory; creative mode fills instantly.
- Vanilla crossbow sound placeholders and CRIT particles are used for now.
- Aim FOV modifier: when the player is using the Glock, current FOV modifier is multiplied by 0.72.
- GeckoLib GeoItem renderer uses separate bones for slide, frame, grip, magazine, barrel, sights, trigger guard and trigger.
- Animation clips: aim, aim_end, shoot (slide travel/recoil/trigger), reload (magazine movement/slide movement).

## Current limitations

1. **No in-game client test has been done yet.** CI compilation and resource integrity pass do not prove that the game launch or GUI rendering is flawless.
2. The model is an initial custom low-poly Geo model assembled from cuboids. It is not yet a polished, photorealistic Blockbench-quality asset. Refine proportions, slide silhouette, polymer grip, controls, muzzle, sights, bevels, UVs and texture after an in-game screenshot.
3. The aim animation and 0.72 FOV modifier are implemented, but iron sights have not yet been visually aligned to the center of the camera.
4. Reload animation moves the magazine bone and slide. It does not spawn a separate magazine object, and the ammo count changes on the server immediately rather than being timed to animation keyframes.
5. The shoot animation is synced from server; weapon firing is semi-auto and does not have sustained automatic fire.
6. No custom firearm sound assets yet. Crossbow sounds are placeholders.
7. No proper custom muzzle flash, shell casing ejection, bullet tracer, ammo HUD, crosshair overlay, or reload progress/timer yet.
8. No attachments/menus/weapon workbench yet. The X customization menu, optics/suppressors/magazines, attachment meshes, crafting manual and workbench are planned later.
9. Only Glock 17 and 9×19 mm rounds exist. All other weapons remain planned.
10. Current firing checks the main hand only. Test multiplayer and add stricter server-side state/rate validation before treating it as production-ready.

## Agreed future arsenal

- Pistols: Glock 17, Desert Eagle.
- Revolver: Colt Python (rotating cylinder).
- Shotguns: Remington 870 pump-action and a double-barrel shotgun.
- Assault rifles: AK-74M, M4A1, SCAR-L.
- Sniper rifles: SVD, AWM, Mosin.
- Grenade launcher: M79 (proposed).
- Future systems: varied ammunition types/recipes, weapon workbench, separate recipe guidebook, X attachment menu, sights and other physical model attachments.

## Next tasks — recommended order

1. User installs Forge 1.20.1 + GeckoLib Forge 1.20.1 4.4.9 + this JAR in a clean test profile.
2. Test that Gunun Weapons appears as its own creative tab, that Glock and 9 mm ammo are listed there, and that scrolling over the Glock no longer crashes the client.
3. Test item rendering, RMB aim/FOV, LMB shots, R reload, recipe book, and report screenshots/logs.
4. If there is still a crash, inspect the actual crash report and latest.log before making further guesses.
5. Tune Glock GeoModel transforms for first-person and third-person display; align iron sights during aim.
6. Improve geometry/UV/texture with a proper Blockbench-quality model and animation timing. Do not call the model finished until visually approved.
7. Add dedicated gun sounds, muzzle flash, shell casing effects, ammo HUD and reload state timing.
8. When Glock is approved, implement one assault rifle and one sniper rifle using the shared weapon framework.
9. Build reusable attachment system and X menu; make visible model attachments.
10. Add workbench, all agreed weapons, ammo categories/recipes, and recipe guidebook.

## Continuation instructions for the next GPT

Continue from the current `main` branch in this repository. Read this file and inspect the current sources before editing. Check the newest GitHub Actions run and artifact; the asset validation step must pass as well as Gradle. Do not claim a new JAR is game-tested until the client has been launched.

Do not copy TaCZ models, animations, sounds or textures. Use TaCZ as gameplay inspiration only; keep Gunun's assets and implementation original. Verify licenses before importing any third-party model or texture. If changing a file through the GitHub API, fetch its latest SHA first. Do not overwrite or delete user changes blindly.
