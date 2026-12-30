# Steam Workshop Submission Guide

## 1. Staged Files Ready for Upload

Run `.\scripts\build.ps1` (or inspect `dist/workshop/`) to verify the clean Workshop payload:

- `dist/workshop/WhiskerAllInOne.pak`
- `dist/workshop/WhiskerAllInOne.uplugin`
- `dist/workshop/README.txt`
- Preview image: `assets/icon.jpg` (`JPEG`, under Steam's 1 MB limit)

*(Do not include `*.uasset` / `*.lm` source files inside `dist/workshop/` — only `.pak`, `.uplugin`, and `README.txt`.)*

## 2. Uploading via SteamCMD

1. Install [SteamCMD](https://developer.valvesoftware.com/wiki/SteamCMD) if not already installed.
2. Review `workshop.vdf` in the repo root (update `"publishedfileid"` from `"0"` after your first upload when pushing updates).
3. Run:

```powershell
steamcmd +login <your_steam_username> +workshop_build_item "D:\Whiskerwood-Project\My-mods\WhiskerAllInOne\workshop.vdf" +quit
```

4. After Steam creates the item, copy the new `publishedfileid` back into `workshop.vdf`, set visibility to **Public** (or **Friends Only** / **Hidden** while testing) on Steam Workshop, and add the screenshots from [the gallery](assets/gallery/).

## 3. Ready-to-Paste Steam Workshop Description

```text
Subscribe, launch Whiskerwood and load a colony. Click [b]Tweaks[/b] in the upper left to open the panel. Hold the left mouse button and drag Tweaks anywhere on screen.

[h2]Whisker Tweaks[/h2]
Adjust 23 settings for each colony. Reset a single slider, a category or the whole panel.
[list]
[*]Change movement speed, carrying capacity, productivity and debuff penalties.
[*]Tune crop growth, harvest yields, soil recovery and farm rock clearing.
[*]Adjust cutting and mining speeds, separate wood, ore and stone yields, and Earthworks. Choose 1 to 5 stone per normal block.
[*]Change crafting, research, education, land transport and tool wear.
[*]Set Naval Travel Speed separately for rafts and your ships.
[/list]
The Mine Tool opens with natural terrain colors by default. Select [b]All Ores[/b] or a specific ore to highlight deposits.

[b]Before removing the mod[/b], reset yield multipliers to 1x and save your colony.

[url=https://github.com/souvikpodder/WhiskerAllInOne]Source code on GitHub[/url]
```

### Suggested Steam Tags
`Gameplay`, `Balance`, `Quality of Life`, `UI`
