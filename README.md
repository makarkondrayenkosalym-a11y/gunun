# Gunun

A custom 3D firearm mod for Minecraft Java 1.20.1 / Forge 47.2.x.

## v0.3.0 — stability rebuild

The Glock 17 is now a standard Minecraft `Item` rendered entirely through Minecraft's baked item-model pipeline. The custom GeckoLib item renderer, GeoItem interfaces, hidden GUI preview item, and GeckoLib runtime dependency were removed.

The Glock's native model contains **63 separate cuboid elements** with six small material textures:
- gunmetal slide
- polymer frame
- textured grip
- dark recess/detail material
- steel controls and sights
- bright sight inserts

Because the item is a normal baked model, the same native 3D model is used in the creative inventory, player inventory, first/third person, dropped-item and item-frame contexts. There is no custom per-context GUI render callback.

## Gameplay retained

- Glock 17 with a 17-round magazine stored on the ItemStack.
- 9×19 mm ammunition and crafting recipes.
- RMB hold to aim; client FOV zoom remains active.
- LMB fire through the server-authoritative action packet.
- R reload from ammunition in the player's inventory.
- Separate **Оружие Gunun** creative tab before vanilla Combat.

## Temporary trade-off

Slide, trigger and magazine animations are disabled in this stability build. The model is static but fully 3D. Do not re-add GeckoLib or a custom item renderer until the user confirms that the item can be picked up, moved, displayed and held without crashing.

## Requirements

- Minecraft 1.20.1
- Minecraft Forge 47.2.x (project CI uses 47.2.20)
- Java 17

**GeckoLib is no longer a dependency of Gunun v0.3.0.** Other mods in the user's profile may still independently require GeckoLib.

## Build and validation

Run `gradle build` with Gradle 8.8 and Java 17. GitHub Actions runs `tools/validate_assets.py` before Gradle.

The validator checks JSON and PNG integrity, native baked-model element bounds, supported element rotations, face UVs, material texture references, model complexity, and absence of custom GeckoLib item rendering code/dependencies.

## Controls

| Key | Action |
|---|---|
| RMB | Aim |
| LMB | Fire |
| R | Reload |
