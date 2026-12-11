# Gunun — Glock 17 TaCZ gun pack

The playable Glock 17 prototype is delivered as a **standalone TaCZ gun-pack ZIP**, not as a Forge-rendered item. This is intentional: TaCZ owns the first-person weapon renderer, ADS pose, recoil, ballistic shot logic, muzzle effects, shell ejection, reload and movement animations.

## Install the Glock pack

1. Install Minecraft Java 1.20.1 with Forge 47.2.x.
2. Install **TaCZ Forge for Minecraft 1.20.1**, version **1.2.0-hotfix2** (or later 1.2.0 hotfix build).
3. Close Minecraft.
4. Open the active profile's game directory (the same directory that contains `mods`).
5. Create a folder named `tacz` if it does not exist.
6. Copy `Gunun_Glock_17_TaCZ_0.1.1.zip` directly into that folder. Do not extract the ZIP.
7. Launch Minecraft. TaCZ scans the `tacz` folder while building its resource packs. If the pack is not shown on the first launch, fully restart the game once.

Expected path:

```
.minecraft/
  mods/
    tacz-forge-1.20.1-1.2.0-hotfix2.jar
  tacz/
    Gunun_Glock_17_TaCZ_0.1.1.zip
```

The standalone gun pack does **not** require the Gunun Forge JAR. TaCZ itself is required.

## What TaCZ provides

The pack uses TaCZ's native gun-pack API and the default TaCZ v2 state machine. This provides:
- first-/third-person weapon hold and two-hand pose support;
- draw, put-away, idle, walk and run states;
- ADS positioning and FOV interpolation;
- camera recoil and weapon kick;
- TaCZ ballistic firing;
- muzzle flash and smoke;
- physical casing ejection;
- tactical reload and empty reload;
- built-in TaCZ sound events.

The Gunun pack contains its own converted model, original animation clips, weapon data, recipes and localization. It does not redistribute TaCZ's model, texture, animation or sound assets.

## Current user model status

The supplied `.bbmodel` was an early greybox draft: 23 source cuboids, one zero-volume element removed, a mostly flat 16×16 texture, and no authored animation tracks. The converted model has 16 animation/effect bones and 22 remaining geometry cubes. Some part assignments are provisional because the source groups were not yet separated into named moving components.

The pack includes 25 TaCZ-compatible animation clips:
`static_idle`, `draw`, `put_away`, `aim_start`, `aim`, `aim_end`, `shoot`, `reload_tactical`, `reload_empty`, `inspect`, `inspect_empty`, `bolt`, `slide`, `slide_idle`, `slide_back`, `idle`, `walk_forward`, `walk_backward`, `walk_sideway`, `walk_aiming`, `run_start`, `run`, `run_hold`, and `run_end`.

For a genuinely polished weapon, send a Blockbench model with separate groups named `slide`, `frame`, `grip`, `magazine`, `barrel`, `trigger`, and `sights`, plus a detailed UV texture. The current model is only a functional draft, not a finished detailed Glock.

## Source project

The Forge project remains as the Gunun core/compatibility project, but the playable Glock pack is installed separately using the steps above. GitHub Actions validates ordinary Gunun resource JSON/PNG and compiles the core JAR; it does not embed or copy the gun-pack ZIP into that JAR.
