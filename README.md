# Gunun

A custom 3D firearm mod for **Minecraft Java 1.20.1 / Forge**.

## Current prototype

- Glock 17 as the first animated GeoItem.
- Right mouse button: aim / hold-to-aim state.
- Left mouse button: fire.
- R: reload from 9×19 mm rounds in the inventory.
- 17-round internal magazine state stored on the weapon.
- Server-authoritative hitscan damage and ammunition handling.
- GeckoLib 4 model and animation support.

## Requirements

- Minecraft 1.20.1
- Minecraft Forge 47.x
- Java 17
- GeckoLib Forge 1.20.1, version 4.4.9 or newer in the 4.x line

## Build

Run `gradle build` with Gradle 8.8 and Java 17. The output will be in `build/libs/`.

A GitHub Actions workflow builds the mod on pushes and pull requests.

## Controls

| Key | Action |
|---|---|
| RMB | Aim |
| LMB | Fire |
| R | Reload |

## Project notes

This is an original implementation. GeckoLib is used as the animation/rendering library; no TaCZ code or copyrighted TaCZ assets are copied.
