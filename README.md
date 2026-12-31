<a href="assets/icon.jpg"><img src="assets/icon.jpg" width="160" align="right" alt="Whisker Tweaks cover"></a>

# Whisker Tweaks

**1.1.12** uses the WhiskerTweaks package ID. On first load it imports previous colony settings, HUD position and yield records. Keep a backup of your save before upgrading.

**New in 1.1.11** — Set Naval Travel Speed independently for rafts and player-owned ships. Existing colonies start at 1×.

Whisker Tweaks appears in the mod list as **Whisker Tweaks**. It works without UE4SS.

Open **Tweaks [F8]** or press **F8** in a colony to adjust 23 settings. Click the same button again to close the panel. Each row, each category, and the full panel have their own reset controls. The mod saves settings per colony.

Drag the **Tweaks [F8]** button with the left mouse button to move it anywhere on screen. Release to save its position for this colony. A click opens or closes the panel. Drag the panel's title bar to move it independently.

Use the mouse for the panel controls. Gameplay shortcuts stay active while the panel is open and after it closes, including **Space** to pause or resume with the default bindings.

## Gameplay

Colony overview | Whiskers and farming
--- | ---
[![Colony overview](assets/gallery/01-Colony.jpg)](assets/gallery/01-Colony.jpg) | [![Whiskers and farming](assets/gallery/02-Tweaks.jpg)](assets/gallery/02-Tweaks.jpg)

Industry and transport | Mine Tool with natural colors
--- | ---
[![Industry and transport](assets/gallery/03-Transport.jpg)](assets/gallery/03-Transport.jpg) | [![Mine Tool with natural colors](assets/gallery/04-Normal.jpg)](assets/gallery/04-Normal.jpg)

All Ores overlay | Tweaks moved to the lower right
--- | ---
[![All Ores overlay](assets/gallery/05-All-Ores.jpg)](assets/gallery/05-All-Ores.jpg) | [![Tweaks moved to the lower right](assets/gallery/06-Dragged.jpg)](assets/gallery/06-Dragged.jpg)

## Mining view

Opening the Mine Tool selects **None** on the ore bar so terrain keeps its normal colors. Click **All Ores** or an individual ore to turn on the survey overlay for the rest of that session. Closing and reopening the tool uses your starting preference again.

To restore the game's dark survey view on opening, choose **All Ores** under **Settings → Mods → Whisker Tweaks - Starting ore highlight**. This preference works independently of the F8 yield sliders. It leaves mining marks, hover amounts and drag selection available.

## Whiskers

Movement, carry capacity, and productivity use each whisker's current characteristics and active global and personal bonuses. The debuff slider scales negative bonuses before applying the multipliers. For example, a whisker with 3 base carry slots and a +1 bonus can carry 8 items at 2×.

Slider changes take effect immediately. While a whisker adjustment is active, the mod refreshes the population in batches over roughly 0.25 seconds. New arrivals join the next pass. Each update starts from the underlying stats so boosts do not compound. Resetting a stat restores the current unscaled value and stops controlling it. No world effect is spawned. The startup definitions and one-time cleanup on load support saves from earlier versions.

## Controls

| Category | Controls | Range |
| --- | --- | --- |
| Whiskers | Movement Speed, Carry Capacity, Work Productivity | 0.5×–21× |
| Whiskers | Debuff Penalty Scale | 0×–2× |
| Crops & Farming | Crop Harvest Yield, Crop Growth Speed, Soil Fertility Recovery, Farm Rock Clearing Speed | 0.5×–21× |
| Forestry, Mining & Earthworks | Tree Cutting Speed, Stone Mining Speed, Ore Mining Speed, Wood Drop Yield, Ore Drop Yield, Stone Drop Yield, Earthworks Fill Speed | 0.5×–21× |
| Forestry, Mining & Earthworks | Earthworks Stone per Block | 1–5, default **5** |
| Forestry, Mining & Earthworks | Earthworks Stone Storage | 13–233, with 21 selecting **Auto** |
| Industry, Research & Transport | Industry / Crafting Speed, Research Speed / Cost, Education / Guild Speed, Ladder, Stair & Transport, Naval Travel Speed | 0.5×–21× |
| Industry, Research & Transport | Tool Wear Rate | 0×–2× |

Multipliers default to 1×. **Auto** leaves storage under the game's control or restores the capacity captured before the first adjustment. Lowering the limit preserves stored stone and reserved deliveries. The cap falls as the camp empties. If Groundworks+ controls this setting, leave it on Auto here.

Tool wear affects harvesting and industry. The two research recipes use the research slider independently of other crafting. Research also scales unlock costs, including the selected technology. The [slider audit](SLIDER_AUDIT.md) lists what each setting affects and how it was checked.

### Work speed

Tree Cutting Speed applies to woodcutting. Wild berries and flax keep their normal harvesting times. Planted trees grow as farm crops. Stone Mining Speed controls plain stone, while Ore Mining Speed controls deposits such as iron, coal and gold. Moving or resetting these sliders keeps the fraction of work left in the current cycle.

Industry and science production pick up new durations on the next cycle.

### Earthworks

**Earthworks Stone per Block** sets the number of stone and work cycles a normal block needs. Choose **1** to finish a fresh block in one cycle. The default **5** restores the original requirement. The setting applies to existing orders and new placements. A partially filled block keeps at least one finishing cycle. Changing the cost leaves stone already delivered and deliveries in transit under game control.

**Earthworks Fill Speed** changes the duration assigned when a worker begins each cycle. **Earthworks Stone Storage** changes the camp's capacity. Travel and stone delivery still take time.

### Harvest and mining yields

- **Ore Drop Yield** and **Stone Drop Yield** start at the previous combined value in existing colonies. Each independently scales the supply in each mining target and the amount a whisker can take per work cycle. A fresh block with 2 stone has 42 at 21×. Unmarked previews use the original supply. Partly mined ore with only 1 or 2 units can preview as stone until the job identifies the resource.
- **Wood Drop Yield** scales wild trees.
- **Crop Harvest Yield** scales wild berries and flax, plus all farm crops including planted trees. When the slider changes, standing crops that have yet to be harvested adjust once. Partially harvested crops keep their accumulated yield.

Wild resources and deposits hold whole units, capped at 255 by the game. The mod tracks adjusted cells in the colony's mod save data to avoid multiplying a saved amount again. Resetting a yield restores the unscaled share remaining. To remove the mod, first reset yields to 1× and save the colony.

### Mining ladders

**Naval Travel Speed** defaults to 1×. It scales the speed cap and acceleration of raft shuttles and player-owned ships, plus raft braking. It leaves dock waits, loading, policy bonuses and other factions alone. A 2× setting won’t necessarily halve the whole journey. New vessels are checked once a second while the setting is active.

Above 1×, **Ladder, Stair & Transport** speeds up both ascent and descent. At 0.5×, the delay between entries doubles and climbing stays at normal speed.

Patch 35 advances climbers at a fixed rate. The mod measures each active whisker's vertical progress, adjusts its animation and asks the game to finish the climb at the selected fraction of the normal distance. Each accelerated landing uses the same tile center and destination height as a normal climb. Waiting and passing whiskers stay under the game's control. The first successful exit or declined request is recorded in `modlog.txt` for each colony session.

## Performance

The mod checks for new harvesting and transport components once a second while their respective tweaks are active. Resetting harvesting speeds, yields and tool wear stops the harvesting scan. Removing a mining target or switching a ladder between idle and busy leaves the other components alone. Large batches of new mining targets and selection previews are each processed up to 32 per frame. The preview also works while paused.

Harvesting speeds, yields, fill speed, stone per block, tool wear, industry and research preview while dragging and apply on release. Large Earthworks adjustments run in batches of 64 cells, including while paused. While either fill setting is active, each routine check picks up newly registered fill cells. A population pass shares one snapshot of colony bonuses. Day changes refresh terrain without rewriting static tables.

## Build and test

This version targets **Whiskerwood 0.7.216.0**. It requires the [Whiskerwood modkit](https://github.com/Whiskerwood-Modding/Whiskerwood-Project), its custom Unreal Engine 5.8, and Python 3.10+ on PATH. The modkit must contain the patch 35 schema in its checkout or have commit `f194eff` available in local Git history. Configure the modkit's `GameInstallDirectory.txt` first.

Run from this repository in PowerShell.

```powershell
.\scripts\build.ps1 -SkipCook    # Compile and run Blueprint tests
.\scripts\build.ps1 -StageOnly   # Also cook, verify, and stage in dist\workshop
.\scripts\build.ps1              # Also install in the local Whiskerwood mods folder
```

The default paths are `D:\Whiskerwood-Project` and `D:\UE5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe`. Override them with `-ProjectDir` and `-UECmd`.

Use the build script for these sources. It prepares a private project in the modkit's `Intermediate\WhiskerTweaks` directory. The script exposes the required fields, the single-agent ladder exit and the Mine Tool's HUD action in a private copy of the editor schema so Loom can compile the mod. The shared modkit, the game executable, and the original class definitions stay unchanged. The final pak contains only the cooked Blueprint files. The Workshop staging directory also includes the plugin descriptor and player readme.

The tests run compiled Blueprints on in-memory editor objects. They cover stat updates and resets, changing modifiers, storage reservations, harvesting, terrain, transport, and industry. Ladder tests check exit timing in both directions, queued whiskers and animation cleanup. The modkit has no native colony simulation. Before publishing, compare a single climb at 1× and 21× in the game, check that the whisker continues its job, and verify the HUD, day changes, new arrivals, education, research costs and save/reload.

For repeatable timings, run the following from the repository after building. The benchmark uses synthetic editor objects for 96 population entries, 2,876 targets, 4,134 fill cells, 440 ladders and 111 stairs. It times Blueprint calls with a simulated 60 Hz interval. It excludes rendering, native pathfinding and actual ladder exits. Look for `WWPERF` in the editor log.

```powershell
$project = 'D:\Whiskerwood-Project\Intermediate\WhiskerTweaks\Whiskerwood.uproject'
& 'D:\UE5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' $project -run=PythonScript "-script=$PWD\scripts\benchmark_blueprints.py" -nullrhi -unattended -nop4 -nosplash -notraceserver
```
