# Whisker All-In-One Tweaks

A live, in-game-styled configuration mod for **Whiskerwood** (`0.7.216.0` / Unreal Engine `5.8`). Open the floating draggable tweaks window at any time with **`F8`** or the **`Tweaks [F8]`** button in the top-left HUD.

## Features

- **In-game floating UI** styled with Whiskerwood's parchment/wood palette and fonts, toggled by `Tweaks [F8]` or `F8`.
- **Per-save persistence** via `ModAPI.WriteModSaveData`, with a `1.0s` watchdog that keeps global whisker multipliers intact across weather, temperature, day transitions, and new arrivals.
- **Per-row `Rst`, per-category `Reset`, and global `Reset All`** controls.
- **Clean map unload** — `ReceiveEndPlay` removes the active world effect/modifier and restores vanilla DataTable and component baselines so boosted values are not baked into saves.

## Multipliers (19 Sliders)

| Category | Slider | Range | Default | Notes |
| --- | --- | --- | --- | --- |
| **Whiskers** | Movement Speed | `0.5x – 21.0x` | `1.0x` | Global speed modifier (`speedMod`) |
| **Whiskers** | Carry Bonus Multiplier | `0.5x – 21.0x` | `1.0x` | Global carry bonus (`carryMod`) |
| **Whiskers** | Work Productivity | `0.5x – 21.0x` | `1.0x` | Global productivity (`productivityMod`) |
| **Whiskers** | Debuff Penalty Scale | `0.0x – 2.0x` | `1.0x` | Scales negative `AgentModifiers` rows |
| **Crops & Farming** | Crop Harvest Yield | `0.5x – 21.0x` | `1.0x` | Scales `GlobalCropYieldFactor` & terrain yield |
| **Crops & Farming** | Crop Growth Speed | `0.5x – 21.0x` | `1.0x` | Scales `Crops.GrowthPeriodInYears` & terrain growth |
| **Crops & Farming** | Soil Fertility Recovery | `0.5x – 21.0x` | `1.0x` | Scales `YearsForFullNutrientRecovery` |
| **Crops & Farming** | Farm Rock Clearing Speed | `0.5x – 21.0x` | `1.0x` | Accelerates rock reduction on active fields |
| **Forestry, Mining & Earthworks** | Tree Cutting Speed | `0.5x – 21.0x` | `1.0x` | Wild tree `baseChopTime` |
| **Forestry, Mining & Earthworks** | Stone Mining Speed | `0.5x – 21.0x` | `1.0x` | Mineable stone `baseChopTime` |
| **Forestry, Mining & Earthworks** | Ore Mining Speed | `0.5x – 21.0x` | `1.0x` | Ore `oreChopTimes` & non-stone mineables |
| **Forestry, Mining & Earthworks** | Wood Drop Yield | `0.5x – 21.0x` | `1.0x` | Wild tree `nReturnedOnChop` |
| **Forestry, Mining & Earthworks** | Ore & Stone Drop Yield | `0.5x – 21.0x` | `1.0x` | Mined block `nReturnedOnChop` |
| **Forestry, Mining & Earthworks** | Earthworks Fill Speed | `0.5x – 21.0x` | `1.0x` | `TerraformCell.workTimePerCycle` |
| **Industry, Research & Transport** | Industry / Crafting Speed | `0.5x – 21.0x` | `1.0x` | `IndustryRecipes.recipeTime` |
| **Industry, Research & Transport** | Research Speed / Cost | `0.5x – 21.0x` | `1.0x` | `unlocks.scienceCost` & lab recipes |
| **Industry, Research & Transport** | Education / Guild Speed | `0.5x – 21.0x` | `1.0x` | `SystemTunes` `education*Duration` |
| **Industry, Research & Transport** | Ladder, Stair & Transport | `0.5x – 21.0x` | `1.0x` | Mining shaft ladders (`ULadder`), `UStairs`, `USlide`, `AElevator` |
| **Industry, Research & Transport** | Tool Wear Rate | `0.0x – 2.0x` | `1.0x` | `UChoppable.baseToolWear` |

## Project Structure

- `mod/` — Loom `.lm` Blueprint/Widget sources, `PAL_WhiskerAllInOne.uasset` (ChunkId `1`), `WhiskerAllInOne.uplugin`, and `README.txt`
- `scripts/build.ps1` — Runs `loom.exe check`, `LoomBuild`, `WWModCook`, and stages `dist/workshop/`
- `assets/preview.png` — Steam Workshop preview thumbnail
- `workshop.vdf` & `WORKSHOP.md` — SteamCMD upload template and Workshop listing copy

## Building from Source

Requires the Whiskerwood modkit ([Whiskerwood-Project](https://github.com/Whiskerwood-Modding/Whiskerwood-Project)) and custom UE 5.8, with `D:\Whiskerwood-Project\Content\Mods\WhiskerAllInOne` linked to `mod/`:

```powershell
.\scripts\build.ps1
```

This checks the Loom sources, builds Blueprints, cooks `WhiskerAllInOne.pak` into `%LOCALAPPDATA%\Whiskerwood\Saved\mods\WhiskerAllInOne\`, and stages the ready-to-upload Steam Workshop folder in `dist\workshop\`.

## Credits

Created using the Whiskerwood modkit: https://github.com/Whiskerwood-Modding/Whiskerwood-Project
