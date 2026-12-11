# Gunun

A custom animated 3D firearm mod for **Minecraft Java 1.20.1 / Forge**.

## Current prototype

- Glock 17 as the first animated GeckoLib GeoItem.
- Right mouse button: aim / hold-to-aim state and FOV zoom.
- Left mouse button: fire.
- R: reload from 9×19 mm rounds in the inventory.
- 17-round internal magazine stored on the weapon.
- Server-authoritative hitscan damage and ammunition handling.
- Separate **Оружие Gunun** creative tab before vanilla Combat.
- Creative inventory, item frames, dropped items and other non-hand contexts use a normal baked preview item. GeckoLib is used only while the Glock is held in first/third person.
- Glock mesh uses 11 separate bones and more than 160 cuboids for the slide, frame, angled grip and magazine, barrel, sights, trigger, and controls.

## Requirements

- Minecraft 1.20.1
- Minecraft Forge 47.x (tested against 47.2.20)
- Java 17
- GeckoLib Forge 1.20.1, version 4.4.9

## Build

Run `gradle build` with Gradle 8.8 and Java 17. GitHub Actions runs `tools/validate_assets.py` before Gradle.

The validator checks JSON/PNG integrity, GeoModel bone hierarchy (including cycles), cube sizes, UV ranges, animation bone references, baked item texture references, and the GUI-safe rendering branch.

## Controls

| Key | Action |
|---|---|
| RMB | Aim |
| LMB | Fire |
| R | Reload |

## Project notes

This is an original implementation. GeckoLib is used as the animation/rendering library; TaCZ is a gameplay reference only. Do not copy TaCZ code or copyrighted TaCZ assets.
