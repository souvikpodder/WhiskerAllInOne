# Steam Workshop Submission Guide

## 1. Staged Files Ready for Upload

Run `.\scripts\build.ps1` (or inspect `dist/workshop/`) to verify the clean Workshop payload:

- `dist/workshop/WhiskerAllInOne.pak`
- `dist/workshop/WhiskerAllInOne.uplugin`
- `dist/workshop/README.txt`
- Preview image: `assets/preview.png` (`1280x720`, under Steam's 1 MB limit)

*(Do not include `*.uasset` / `*.lm` source files inside `dist/workshop/` — only `.pak`, `.uplugin`, and `README.txt`.)*

## 2. Uploading via SteamCMD

1. Install [SteamCMD](https://developer.valvesoftware.com/wiki/SteamCMD) if not already installed.
2. Review `workshop.vdf` in the repo root (update `"publishedfileid"` from `"0"` after your first upload when pushing updates).
3. Run:

```powershell
steamcmd +login <your_steam_username> +workshop_build_item "C:\Users\souvi\.gemini\antigravity\scratch\WhiskerAllInOne\workshop.vdf" +quit
```

4. After Steam creates the item, copy the new `publishedfileid` back into `workshop.vdf`, set visibility to **Public** (or **Friends Only** / **Hidden** while testing) on Steam Workshop, and add your in-game screenshots!

## 3. Ready-to-Paste Steam Workshop Description

```text
[h1]Whisker All-In-One Tweaks[/h1]
A floating, draggable, in-game-styled configuration menu for live colony balancing without editing files or restarting.

Toggle the panel anytime with [b]F8[/b] or the [b]Tweaks [F8][/b] button in the top-left HUD.

[h2]Features[/h2]
[list]
[*][b]Live sliders[/b] saved automatically per colony and cleanly restored on exit.
[*][b]Per-row Rst[/b], [b]per-category Reset[/b], and global [b]Reset All[/b] buttons.
[*][b]Whiskers:[/b] Movement Speed, Carry Bonus Multiplier, Work Productivity, Debuff Penalty Scale (`0.0x - 2.0x`).
[*][b]Crops & Farming:[/b] Crop Harvest Yield, Crop Growth Speed, Soil Fertility Recovery, Farm Rock Clearing Speed.
[*][b]Forestry, Mining & Earthworks:[/b] Tree Cutting Speed, Stone Mining Speed, Ore Mining Speed, separate [b]Wood Drop Yield[/b] and [b]Ore & Stone Drop Yield[/b], Earthworks Fill Speed.
[*][b]Industry, Research & Transport:[/b] Industry / Crafting Speed, Research Speed / Cost, Education / Guild Speed, [b]Ladder, Stair & Transport[/b] (speeds up mining shaft ladders, stairs, slides, and elevators), Tool Wear Rate (`0.0x - 2.0x`).
[/list]

[h2]Compatibility Notes[/h2]
[list]
[*]Safe to adjust live at any time; settings apply to both existing and newly built/spawned whiskers, trees, mines, ladders, and buildings.
[*]If you also run mods such as [i]Groundworks+[/i] for Earthworks Stone Storage, leave overlapping speed sliders in the other mod at 1x to avoid double-scaling.
[/list]

Created using the Whiskerwood modkit: https://github.com/Whiskerwood-Modding/Whiskerwood-Project
```

### Suggested Steam Tags
`Gameplay`, `Balance`, `Quality of Life`, `UI`
