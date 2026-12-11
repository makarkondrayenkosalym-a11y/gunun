# Gunun — project handoff

Updated: 2026-12-11

## Repository and verified build baseline

- Repository: https://github.com/makarkondrayenkosalym-a11y/gunun
- Minecraft Java Edition: 1.20.1
- Mod loader: Minecraft Forge 47.2.20 (Forge 47.x)
- Java: 17
- Gradle CI: 8.8
- GeckoLib: Forge 1.20.1, 4.4.9
- Mod id: `gunun`
- Main Java package: `com.makar.gunun`
- Latest source commit included in the delivered JAR: `eca882bddc295824c0cee8552da4e89cd436a599`
- GitHub Actions run: https://github.com/makarkondrayenkosalym-a11y/gunun/actions/runs/48795699021
- Actions workflow name: `Build Gunun`
- Build step: successful; JAR artifact was uploaded.
- Artifact ID: `16527776469`
- Artifact contains: `gunun-0.1.0.jar`
- Downloaded jar SHA-256: `5c7566ef70482ebe90c8d6666f85482df4ddda584e5021d8fd008f5bd91b45cb`

The JAR has been inspected as a ZIP: archive integrity passes; all 8 JSON files parse; `META-INF/mods.toml`, `icon.png`, Russian localization, Glock GeoModel/animations, and PNG textures are present. This confirms successful CI compilation and archive integrity. It does NOT confirm a launch or visual test inside Minecraft.

## Project history / setup

The repository was empty when work started. A new ForgeGradle project was created from scratch. Do not expect any older source or implementation to preserve.

The build workflow is `.github/workflows/build.yml`. It runs on pushes, pull requests, and manual dispatch, uses Temurin Java 17 and Gradle 8.8, runs `gradle --no-daemon build`, and uploads `build/libs/*.jar` as `gunun-forge-1.20.1`.

GeckoLib is a hard runtime dependency. A player must install the matching **GeckoLib Forge 1.20.1 4.4.9** jar alongside Gunun. Do not substitute Fabric or NeoForge builds.

## Current implementation: Glock 17 prototype

### Files

- `build.gradle`: ForgeGradle, Forge, and GeckoLib dependencies.
- `settings.gradle`, `gradle.properties`: Gradle setup.
- `src/main/java/com/makar/gunun/Gunun.java`: mod entrypoint.
- `src/main/java/com/makar/gunun/registry/ModItems.java`: Glock and 9 mm item registration.
- `src/main/java/com/makar/gunun/item/Glock17Item.java`: animated GeoItem, triggerable animations, NBT ammo.
- `src/main/java/com/makar/gunun/client/renderer/Glock17Model.java`: GeckoLib model/texture/animation paths.
- `src/main/java/com/makar/gunun/client/renderer/Glock17Renderer.java`: item renderer.
- `src/main/java/com/makar/gunun/client/ClientInputHandler.java`: input handling and FOV modifier.
- `src/main/java/com/makar/gunun/client/ClientKeyMappings.java`: reload key R.
- `src/main/java/com/makar/gunun/network/ModNetwork.java`, `GunActionPacket.java`: client-server action packet.
- `src/main/java/com/makar/gunun/server/GunServerActions.java`: server-authoritative firing/reload logic.
- `src/main/resources/assets/gunun/geckolib/models/item/glock_17.geo.json`: custom low-poly 3D geometry.
- `src/main/resources/assets/gunun/geckolib/animations/item/glock_17.animation.json`: aim, aim_end, shoot, reload keyframes.
- `src/main/resources/assets/gunun/textures/item/glock_17.png`: Glock texture.
- `src/main/resources/assets/gunun/textures/item/nine_mm_round.png`: ammo sprite.
- `src/main/resources/assets/gunun/models/item/`: item model definitions.
- `src/main/resources/data/gunun/recipes/`: Glock and ammo recipes.
- `src/main/resources/assets/gunun/lang/en_us.json`, `ru_ru.json`: language strings.
- `src/main/resources/icon.png`: user's supplied red/black/yellow square mod icon.
- `.github/workflows/build.yml`: CI build.
- `HANDOFF.md`: this handoff.

### Controls

- **RMB**: begin aiming while held. The item's use state triggers the `aim` animation; releasing triggers `aim_end`.
- **LMB**: send FIRE packet; vanilla attack is canceled for the Glock.
- **R**: reload from 9×19 mm rounds in inventory.

### Implemented gameplay

- Glock 17 item; stacks to 1.
- 17-round internal magazine count saved on the weapon ItemStack NBT.
- 9×19 mm round item.
- Ammo crafting recipe yields 8 rounds from copper ingot + iron nugget + gunpowder.
- Glock crafting recipe uses iron, leather, copper, and redstone.
- Server-authoritative hitscan ray trace, block obstruction check, entity hit, 7 damage, 48-block max range, 5-tick fire interval (4 shots per second maximum).
- Reload fills the internal magazine from 9×19 mm ammo in inventory; creative mode fills instantly.
- Vanilla crossbow sound placeholders and CRIT particles are used for now.
- Aim FOV modifier: when the player is using the Glock, current FOV modifier is multiplied by 0.72.
- Custom GeckoLib GeoItem/renderer pipeline with independent bones for slide, frame, grip, magazine, barrel, sights, trigger guard, and trigger.
- Glock texture atlas upgraded to 256×256 with a revised UV layout for the main material regions.
- Triggerable animation clips for aiming, lowering the weapon, shooting (slide travel/recoil/trigger), and reloading (magazine movement/slide movement).

## Current limitations — be honest about them

1. **No in-game client test has been done yet.** The CI build succeeds, but nobody has visually inspected the weapon in Minecraft.
2. The current model is an initial custom low-poly Geo model assembled from cuboids, with a revised 256×256 material atlas and non-overlapping main UV islands. It is not yet a polished, photorealistic, Blockbench-quality final gun asset. Refine proportions, slide silhouette, polymer grip, controls, muzzle, sights, bevels, UVs and texture after an in-game screenshot.
3. The aim animation and 0.72 FOV modifier are implemented and compiled, but the iron sights have not yet been visually aligned to the center of the camera. Tune transforms and zoom after user testing.
4. The reload animation moves the magazine bone and slide. It does not spawn a separate magazine object, and the ammo count changes on the server immediately rather than being timed to animation keyframes.
5. The shoot animation is synced from server; weapon firing is semi-auto and does not have sustained automatic fire.
6. No custom firearm sound assets yet. Crossbow sounds are placeholders.
7. No proper custom muzzle flash, shell casing ejection, bullet tracer, ammo HUD, crosshair overlay, or reload progress/timer yet.
8. No attachments/menus/weapon workbench yet. The X customization menu, optics/suppressors/magazines, attachment meshes, crafting manual, and workbench are planned later.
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

1. User installs Forge 1.20.1 + GeckoLib Forge 1.20.1 4.4.9 + this JAR in a clean test profile; tests item rendering, RMB aim/FOV, LMB shots, R reload, recipe book, and reports screenshots/logs.
2. Fix any runtime/resource errors from actual client logs.
3. Tune Glock GeoModel transforms for first-person and third-person display; align iron sights during aim.
4. Replace/refine geometry and UV/texture with a proper Blockbench-quality model and animation timing. Do not call the model finished until visually approved.
5. Add dedicated gun sounds, muzzle flash, shell casing effects, ammo HUD and reload state timing.
6. When Glock is approved, implement one assault rifle and one sniper rifle using the shared weapon framework.
7. Build reusable attachment system and X menu; make visible model attachments.
8. Add workbench, all agreed weapons, ammo categories/recipes, and recipe guidebook.

## Continuation instructions for the next GPT

Continue from the current `main` branch in this repository. Read this file and inspect the current sources before editing. The delivered JAR is built from commit `781bfb5cc97c65e37b95ecc6ffa5133eabd8b138`; source changes after that commit need a new Actions build. Use the existing GitHub Actions workflow and check its actual logs/artifacts. Do not claim a new JAR is tested until the workflow build succeeds and the game client is launched.

Do not copy TaCZ models, animations, sounds, or textures. Use TaCZ as gameplay inspiration only; keep Gunun's assets and implementation original. Verify licenses before importing any third-party model or texture. If changing a file through the GitHub API, fetch its latest SHA first. Do not overwrite or delete user changes blindly.
