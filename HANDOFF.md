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

## Important user-reported crash and current strategy

### Symptoms reported

The user opens the creative inventory and scrolls down to the Glock entry. Minecraft crashes when the Glock is about to be drawn. A previous fixed build with a separate creative tab and repaired PNG resources still crashed for the user.

### What is confirmed vs. what is not

- In a previous JAR, the Glock PNG and mod icon were malformed; that was a confirmed defect and both were repaired.
- The user subsequently reported that the crash continued. Therefore the PNG issue was not the only cause.
- No crash-report or stack trace has been supplied. The exact Java exception and exact runtime crash line remain unconfirmed.
- The strongest remaining suspect is the animated GeckoLib item renderer being called while Minecraft is rendering the item inside the creative GUI. The latest code deliberately removes the GeoItemRenderer from all non-hand display contexts. This is a targeted defensive fix, but it is not proven until the user tests it in Minecraft.

### Current intended renderer separation

- A private normal item `gunun:glock_17_display` is registered only as a baked preview source.
- It is not accepted into any creative tab.
- The weapon tab's icon uses the normal preview item.
- The real Glock item remains in the tab.
- `Glock17Renderer.renderByItem(...)` calls GeckoLib only for first-person and third-person hand contexts.
- For GUI, ground, fixed, head, and any other non-hand context, it renders the normal generated preview item through Minecraft's baked item renderer and returns without calling `super.renderByItem`.
- The intention is that scrolling over Glock in the creative inventory cannot invoke the GeckoLib animated model path.

If the latest JAR still crashes, request the actual newest file from `crash-reports/` and/or the relevant part of `logs/latest.log`. Do not guess another cause based only on the timing.

## Implemented code/resource changes in v0.2.0

- `Glock17Renderer.java`: GeckoLib rendering restricted to first-/third-person hand contexts; static generated-item preview for all other contexts.
- `ModItems.java`: internal `GLOCK_17_DISPLAY` plain Item.
- `ModCreativeTabs.java`: tab icon uses `GLOCK_17_DISPLAY`; actual Glock remains in displayItems.
- `models/item/glock_17_display.json` + `textures/item/glock_17_display.png`: plain generated static preview.
- `models/item/glock_17.json`: first-person scale 0.48 and third-person scale 0.34 rather than the old oversized 1.35 / 0.75 values.
- `geckolib/models/item/glock_17.geo.json`: new hand-authored model with 11 bones and 162 cuboids; grip angle -18 degrees and magazine angle -15 degrees.
- `geckolib/animations/item/glock_17.animation.json`: aim, aim_end, shoot and reload animation clips.
- `textures/item/glock_17.png`: 256×256 material atlas.
- `tools/validate_assets.py`: checks JSON/PNG chunk CRCs, GeoModel bone parent references and cycles, positive cube dimensions, UV origin bounds, animation bone references, texture references and presence of the GUI-safe renderer code.
- `build.gradle`: project version 0.2.0.
- `README.md`: updated project state.

## Latest successful v0.2.0 build

- Source commit used by the build: `5971da2cccc0b754a7e823789630eed2c94ffb45`.
- GitHub Actions run: https://github.com/makar-kondrayenkosalym-a11y/gunun/actions/runs/48802782745
- All CI stages succeeded: resource validation, Gradle build, and artifact upload.
- Artifact ID: `16532615444`.
- Artifact name: `gunun-forge-1.20.1`.
- JAR inside the artifact: `gunun-0.2.0.jar`.
- JAR size: `37,750` bytes.
- JAR SHA-256: `a9a5a04580521b6fbcbfb7490ff9ebff34bb8f737fba81a210e1816f20761004`.
- The downloaded ZIP passes its integrity test. All 9 JSON resources parse; all 4 PNG resources pass chunk CRC validation; the jar contains `icon.png`, `Glock17Renderer.class`, and `ModCreativeTabs.class`.
- This confirms CI compilation and packaged resource integrity. It does **not** confirm that Minecraft has been launched successfully on the user's PC.

## Current model details

The Glock GeoModel uses separate bones for:

- root
- slide
- frame
- grip (angled)
- magazine (angled)
- barrel
- front_sight
- rear_sight
- trigger_guard
- trigger
- controls

The geometry includes a layered slide shell, side serrations, ejection-port detail, extractor, rear plate, dust cover, under-barrel accessory rail, polymer grip panels, stippling, finger grooves, angled magazine, barrel and guide rod, iron sights, trigger guard, trigger, slide-stop/takedown controls and pins.

This is a custom Minecraft-style low-poly model assembled from GeoModel cuboids. It is a much more detailed prototype than the original first pass, but it still requires visual confirmation in Minecraft and further refinements based on the actual first-person screenshot. Do not describe it as photorealistic or finished.

## Full source layout

- `build.gradle`: ForgeGradle, Forge, and GeckoLib dependencies.
- `settings.gradle`, `gradle.properties`: Gradle setup.
- `src/main/java/com/makar/gunun/Gunun.java`: mod entrypoint.
- `src/main/java/com/makar/gunun/registry/ModItems.java`: Glock, GUI preview item, and 9 mm item.
- `src/main/java/com/makar/gunun/registry/ModCreativeTabs.java`: dedicated weapons tab.
- `src/main/java/com/makar/gunun/item/Glock17Item.java`: animated GeoItem, triggerable animations and NBT ammo state.
- `src/main/java/com/makar/gunun/client/renderer/Glock17Model.java`: GeckoLib model/texture/animation paths.
- `src/main/java/com/makar/gunun/client/renderer/Glock17Renderer.java`: hand-only GeoItem renderer with a normal baked preview fallback for all non-hand contexts.
- `src/main/java/com/makar/gunun/client/ClientInputHandler.java`: input handling, FOV modifier and firing input.
- `src/main/java/com/makar/gunun/client/ClientKeyMappings.java`: reload key R.
- `src/main/java/com/makar/gunun/network/ModNetwork.java`, `GunActionPacket.java`: client-server action packet.
- `src/main/java/com/makar/gunun/server/GunServerActions.java`: server-authoritative firing/reload logic.
- `src/main/resources/assets/gunun/geckolib/models/item/glock_17.geo.json`: custom 3D geometry.
- `src/main/resources/assets/gunun/geckolib/animations/item/glock_17.animation.json`: aim, aim_end, shoot and reload keyframes.
- `src/main/resources/assets/gunun/models/item/glock_17.json`: GeoItem display transforms.
- `src/main/resources/assets/gunun/models/item/glock_17_display.json`: generated GUI preview model.
- `src/main/resources/assets/gunun/textures/item/glock_17.png`: 256×256 weapon atlas.
- `src/main/resources/assets/gunun/textures/item/glock_17_display.png`: static inventory preview texture.
- `src/main/resources/assets/gunun/textures/item/nine_mm_round.png`: ammunition sprite.
- `src/main/resources/data/gunun/recipes/`: Glock and ammo recipes.
- `src/main/resources/assets/gunun/lang/en_us.json`, `ru_ru.json`: language strings and tab labels.
- `src/main/resources/icon.png`: user's supplied mod icon converted to PNG.
- `tools/validate_assets.py`: resource, model graph and animation validation.
- `.github/workflows/build.yml`: CI build and validation.
- `HANDOFF.md`: this handoff.

## Current gameplay

- Glock 17 item; stacks to 1.
- 17-round internal magazine count stored on the weapon ItemStack NBT.
- 9×19 mm round item.
- Ammo recipe yields 8 rounds from copper ingot + iron nugget + gunpowder.
- Glock recipe uses iron, leather, copper and redstone.
- Server-authoritative hitscan ray trace, block obstruction check, entity hit, 7 damage, 48-block max range, 5-tick fire interval.
- Reload fills the internal magazine from 9×19 mm ammo in inventory; creative mode fills instantly.
- Vanilla crossbow sound placeholders and CRIT particles are used for now.
- Aim FOV modifier: when the player is using the Glock, current FOV modifier is multiplied by 0.72.

## Known limitations

1. No Minecraft client launch or in-game visual verification has been performed by the assistant. CI compile success is not a substitute for runtime testing. The user must test the v0.2.0 JAR in a clean Forge 1.20.1 profile.
2. The exact creative-inventory crash remains unconfirmed without a crash-report. The latest renderer change is a defensive fix designed to remove GeckoLib rendering from the GUI path.
3. The model is a custom low-poly cuboid mesh, not a photorealistic asset. Refine transforms, proportions and details after the user sends an in-game screenshot.
4. Iron sights have not yet been visually aligned to the center of the camera.
5. The reload animation moves the magazine bone and slide. It does not spawn a separate magazine object, and the server ammo count changes immediately rather than being timed to animation keyframes.
6. No custom gunshot/reload audio assets yet; vanilla crossbow sounds are placeholders.
7. No proper custom muzzle flash, shell casing ejection, bullet tracer, ammo HUD, crosshair overlay, or reload progress/timer yet.
8. No attachments/menu/weapon workbench yet. The X customization menu, optics/suppressors/magazines, attachment meshes, crafting manual and workbench are planned later.
9. Only Glock 17 and 9×19 mm rounds exist. All other weapons remain planned.
10. Current firing checks the main hand only. Test multiplayer and add stricter server-side state/rate validation before production use.

## Agreed future arsenal

- Pistols: Glock 17, Desert Eagle.
- Revolver: Colt Python (rotating cylinder).
- Shotguns: Remington 870 pump-action and double-barrel shotgun.
- Assault rifles: AK-74M, M4A1, SCAR-L.
- Sniper rifles: SVD, AWM, Mosin.
- Grenade launcher: M79 (proposed).
- Future systems: varied ammunition types/recipes, weapon workbench, separate recipe guidebook, X attachment menu, sights and other physical model attachments.

## Next tasks

1. Install Forge 1.20.1 + GeckoLib Forge 1.20.1 4.4.9 + the latest Gunun JAR in a clean profile.
2. Test that the separate Gunun tab opens and scroll to the Glock; this specifically validates the new GUI renderer isolation.
3. Test first/third-person model size, aim/FOV, firing, reload and recipes.
4. If the GUI still crashes, inspect the newest crash-report and latest.log before making another hypothesis.
5. Tune the first-person model placement and align iron sights using screenshots.
6. Approve/refine the Glock model and animations.
7. After Glock is stable, implement one rifle (M4A1) and one sniper rifle (SVD) with the shared framework.
8. Add sounds, muzzle flash, casings, ammo HUD, attachments, workbench and recipe guidebook.

## Continuation instructions for another GPT

Continue from the latest `main` branch. Read this file and inspect the current sources before editing. v0.2.0 was built from source commit `5971da2cccc0b754a7e823789630eed2c94ffb45` (Actions run `48802782745`, artifact `16532615444`). Check any newer GitHub Actions run and the artifact that corresponds to its commit. The resource validator and Gradle build must both pass. Do not claim that the mod is game-tested until the client has been launched.

Do not copy TaCZ models, animations, sounds or textures. Use TaCZ as gameplay inspiration only; keep Gunun's assets and implementation original. Verify licenses before importing any third-party model or texture. If changing a file through the GitHub API, fetch its latest SHA first. Do not overwrite or delete user changes blindly.
