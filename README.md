# Gunun

A custom animated 3D firearm mod for **Minecraft Java 1.20.1 / Forge**.

## Current prototype

- Glock 17 as the first animated GeckoLib GeoItem.
- Right mouse button: aim / hold-to-aim state and FOV zoom.
- Left mouse button: fire.
- R: reload from 9×19 mm rounds in the inventory.
- 17-round internal magazine stored on the weapon.
- Server-authoritative hitscan damage and ammunition handling.
- Separate **Gunun Weapons** creative tab, ordered before the vanilla Combat tab.
- The Glock and 9×19 mm ammunition are no longer injected into the vanilla Combat tab.
- GeckoLib 4 model and animation support.

## Requirements

- Minecraft 1.20.1
- Minecraft Forge 47.x (tested against 47.2.20)
- Java 17
- GeckoLib Forge 1.20.1, version 4.4.9

## Build

Run `gradle build` with Gradle 8.8 and Java 17. The output will be in `build/libs/`.

GitHub Actions runs `tools/validate_assets.py` before Gradle. It checks every resource JSON and validates PNG chunk CRCs, including IDAT data, so malformed textures fail CI before a jar can be published.

## Controls

| Key | Action |
|---|---|
| RMB | Aim |
| LMB | Fire |
| R | Reload |

## Project notes

This is an original implementation. GeckoLib is used as the animation/rendering library; TaCZ is a gameplay reference only. Do not copy TaCZ code or copyrighted TaCZ assets.
