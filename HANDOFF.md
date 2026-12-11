# Gunun — project handoff

Updated: 2026-12-11

## Project state

The GitHub repository was empty when work started. A new Forge project has been bootstrapped from scratch.

- Repository: https://github.com/makarkondrayenkosalym-a11y/gunun
- Minecraft: Java Edition 1.20.1
- Loader: Forge 47.2.20
- Java: 17
- Animation/rendering library: GeckoLib Forge 1.20.1, 4.4.9
- Mod id: gunun
- Main package: com.makar.gunun

## Implemented in source (not yet confirmed by a successful build)

- Glock 17 GeoItem registration.
- Custom GeckoLib geometry and texture atlas for Glock 17.
- GeckoLib animation clips: aim, aim_end, shoot, reload.
- RMB begins aiming; releasing RMB triggers aim_end.
- LMB sends a server packet to fire.
- R sends a server packet to reload.
- 17-round loaded-ammo count stored on the Glock ItemStack NBT.
- 9×19 mm round item and crafting recipe (8 rounds per craft).
- Glock crafting recipe.
- Server-authoritative ammo decrement, reload inventory scan, cooldown, hitscan ray trace, entity damage, particles and sounds.
- Creative tab registration.
- GitHub Actions workflow builds and uploads the jar artifact.

## Files to know

- build.gradle: ForgeGradle + GeckoLib dependencies.
- src/main/java/com/makar/gunun/item/Glock17Item.java: animated gun item.
- src/main/java/com/makar/gunun/server/GunServerActions.java: firing/reload server logic.
- src/main/java/com/makar/gunun/network/: client-to-server action packet.
- src/main/java/com/makar/gunun/client/: R key and left-click input handling.
- src/main/resources/assets/gunun/geckolib/models/item/glock_17.geo.json: 3D geometry.
- src/main/resources/assets/gunun/geckolib/animations/item/glock_17.animation.json: animation keyframes.
- src/main/resources/data/gunun/recipes/: initial recipes.

## Controls

- RMB: aim (hold).
- LMB: fire.
- R: reload from 9×19 mm rounds in inventory.

## Important known gaps / things to verify

1. Build has not been confirmed yet. Inspect the GitHub Actions run and fix all compile/resource errors first.
2. GeckoLib is a required runtime dependency; install GeckoLib Forge 1.20.1 (4.4.9 or compatible 4.x) beside this mod.
3. In-game first-person scale/rotation and GUI rendering of the GeoItem need visual testing.
4. The current model is an original hand-authored low-poly/voxel Geo model, not a finished photorealistic Blockbench model. Improve proportions, grip, slide details, UV/texture and animation after viewing it in-game.
5. The aiming animation moves the Geo root slightly but does not yet implement a true iron-sight camera alignment or scoped camera zoom.
6. Reload animation currently moves the magazine bone and slide; no separate physical magazine entity/item is detached.
7. No custom gunshot/reload audio assets yet; the prototype uses vanilla crossbow sounds.
8. Add HUD ammo display, creative/test commands, server-side validation/rate limits, and multiplayer testing.
9. Only Glock 17 and 9×19 mm ammunition exist so far; remaining agreed weapons are planned, not implemented.

## Agreed longer-term weapon roster

- Pistols: Glock 17, Desert Eagle.
- Revolver: Colt Python.
- Shotguns: Remington 870, double-barrel shotgun.
- Assault rifles: AK-74M, M4A1, SCAR-L.
- Sniper rifles: SVD, AWM, Mosin.
- Grenade launcher: M79 (proposed).
- Custom weapon workbench, X attachment menu, sights/suppressors/magazines, recipe handbook and additional ammo types are planned.

## Continuation instructions

Continue from the current main branch. First inspect the latest GitHub Actions run for Build Gunun. Do not describe the jar as usable until the workflow has succeeded and the client has been launched to test it. If the build fails, fix the actual log error, commit the correction, and rerun the build.

Do not delete or overwrite user changes without inspecting the latest file SHA first.
