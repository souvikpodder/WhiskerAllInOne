Whisker Tweaks v1.1.12
Whiskerwood / Unreal Engine 5.8 / Official .pak Mod

Upgrading from 1.1.11 or earlier
Keep your existing Workshop subscription. If you installed a separate
local copy, remove it before launching. Back up your colony before upgrading.
The mod imports previous colony settings, button position and yield records
when you load the colony. Save the colony to keep the imported values.

Features:
- Click Tweaks [F8] to open or close the panel. Left-drag the button to move it.
  It starts at the top left and remembers its position for each colony.
- Use the mouse for sliders and resets. Space still pauses and resumes the game with the panel open or closed.
- Draggable floating configuration menu styled to match Whiskerwood
- Direct whisker stat changes without the repeated world-effect notification
- Live multipliers saved per colony (ModAPI WriteModSaveData) and cleanly restored on map exit
- Harvest speeds, yields, fill speed, stone per block, tool wear, industry and research preview while dragging and apply on release.

Mining view:
The Mine Tool opens with None selected so the terrain keeps its normal colors.
Select All Ores or a specific ore to enable the survey view until you close the tool.
To restore the game's default, choose All Ores in Settings > Mods > Whisker Tweaks - Starting ore highlight.

Sliders:
[WHISKERS]
- Movement Speed: 0.5x - 21.0x (default 1.0x)
- Carry Capacity: 0.5x - 21.0x (default 1.0x), including bonuses
- Work Productivity: 0.5x - 21.0x (default 1.0x)
- Debuff Penalty Scale: 0.0x - 2.0x (default 1.0x)

[CROPS & FARMING]
- Crop Harvest Yield: 0.5x - 21.0x (default 1.0x)
  Covers planted crops including trees, plus wild berries and flax.
- Crop Growth Speed: 0.5x - 21.0x (default 1.0x)
- Soil Fertility Recovery: 0.5x - 21.0x (default 1.0x)
- Farm Rock Clearing Speed: 0.5x - 21.0x (default 1.0x)

[FORESTRY, MINING & EARTHWORKS]
- Tree Cutting Speed: 0.5x - 21.0x (default 1.0x)
  Applies to woodcutting. Planted wood uses the farm system.
- Stone Mining Speed: 0.5x - 21.0x (default 1.0x)
- Ore Mining Speed: 0.5x - 21.0x (default 1.0x)
  Stone and ore have separate speeds. Cutting and mining preserve work in progress.
- Wood Drop Yield: 0.5x - 21.0x (default 1.0x)
  Applies to wild trees. Use Crop Harvest Yield for planted trees.
- Ore Drop Yield: 0.5x - 21.0x (default 1.0x)
- Stone Drop Yield: 0.5x - 21.0x (default 1.0x)
  Both start at the old combined value in existing colonies.
  Each changes the remaining supply and the amount collected per work cycle.
  Large selections update in batches. The game stores up to 255 per cell.
  Reset yields to 1x and save before removing the mod to restore supplies.
- Earthworks Fill Speed: 0.5x - 21.0x (default 1.0x)
  Applies when a worker starts a fill cycle. Stone deliveries and travel take their usual time.
- Earthworks Stone per Block: 1 - 5 (default 5)
  Set to 1 for one stone and one work cycle per normal block.
  Partial blocks keep at least one finishing cycle. Deliveries already made are not refunded.
  Large selections update in batches after you release the slider.
- Earthworks Stone Storage: 13 - 233 (21 selects Auto to restore each camp's original capacity)
  Reducing capacity protects stored stone and incoming deliveries.

[INDUSTRY, RESEARCH & TRANSPORT]
- Industry / Crafting Speed: 0.5x - 21.0x (default 1.0x)
  Applies from the next production cycle.
- Research Speed / Cost: 0.5x - 21.0x (default 1.0x)
  Speeds up science production and reduces unlock costs, including the selected technology.
- Education / Guild Speed: 0.5x - 21.0x (default 1.0x)
- Ladder, Stair & Transport: 0.5x - 21.0x (default 1.0x) - mining ladders, stairs, slides, elevators
- Naval Travel Speed: 0.5x - 21.0x (default 1.0x) - raft shuttles and player ships. Dock timers stay unchanged.
- Tool Wear Rate: 0.0x - 2.0x (default 1.0x), for harvesting and industry

Per-row Rst, per-category Reset, and global Reset All buttons are included.

Above 1x, transport speeds up both climbing and descending mining ladders.
At 0.5x, whiskers wait longer between entries and climb at normal speed.

If Groundworks+ manages stone storage, leave this mod's storage slider on Auto.

Built with the Whiskerwood modkit:
https://github.com/Whiskerwood-Modding/Whiskerwood-Project
