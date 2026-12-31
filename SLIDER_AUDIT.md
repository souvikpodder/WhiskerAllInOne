# Slider checks for Whisker Tweaks 1.1.12

Checked against Whiskerwood 0.7.216.0. The editor tests construct the compiled panel, check the 23 setting keys and their ranges, and exercise dragging and row resets. They also run the compiled effect functions on in-memory objects. The mining, Earthworks and plant tests use game templates. Production, research and education calculations use the shipped tables.

The editor has no running colony. These checks establish which values change. Actual completion times also depend on worker productivity, the simulation tick, travel, queues, tools and supplies. The tests do not simulate mouse input, live ModAPI writes, or an entire save and reload.

| Slider | Effect checked | Timing and limits |
| --- | --- | --- |
| Movement Speed | Changes each whisker's derived walking speed. | Retains current bonuses and penalties. Separate ladder control. |
| Carry Capacity | Multiplies total capacity after bonuses. | Whole items, minimum one. Previously labeled Carry Bonus Multiplier. |
| Work Productivity | Changes the derived work stat. | Can combine with a shorter work timer. |
| Debuff Penalty Scale | Scales negative speed, productivity and carry modifiers. | Positive modifiers stay intact. Other effects such as cold remain. |
| Crop Harvest Yield | Scales planted crops including wood, plus wild berries and flax. | Standing plants adjust once. Partially harvested crops keep their prior yield. |
| Crop Growth Speed | Scales terrain growth while preserving changes to the underlying growth bonus. | A zero starting modifier selects the crop period fallback. |
| Soil Fertility Recovery | Divides the full nutrient recovery period by the multiplier. | The game controls when land can recover. |
| Farm Rock Clearing Speed | Scales observed rock removal on active fields, keeping fractional progress. | Samples every half second. Very short clearing jobs can finish between samples. |
| Tree Cutting Speed | Shortens the woodcutting timer, including the first cut. | Leaves berry and flax gathering alone. Planted trees grow as crops. |
| Stone Mining Speed | Controls the stone override and the stone fallback. | Independent of the ore multiplier, including during an active cycle. |
| Ore Mining Speed | Controls non-stone overrides and the fallback for unlisted ores. | The tests cover all entries in the mining template and an unlisted resource. |
| Wood Drop Yield | Scales wild wood supply and collection per cut. | Planted wood uses Crop Harvest Yield. |
| Ore Drop Yield | Scales ore supply, selection preview and collection per cycle. | The game caps a cell at 255 whole units. |
| Stone Drop Yield | Scales recoverable supply, selection preview and collection per cycle. | The game caps a cell at 255 whole units. |
| Earthworks Fill Speed | Divides work time per fill cycle. Also catches replacement cells when the cell count stays constant. | The next worker cycle uses the new time. Stone delivery and required cycle count stay unchanged. |
| Earthworks Stone per Block | Sets the number of work cycles for a normal fill block from 1 to 5. Each cycle requires one stone. | Default 5 restores the original count. Partial blocks keep at least one finishing cycle. The game handles reservations and deliveries. |
| Earthworks Stone Storage | Changes the stone slot at each camp. | Auto restores its original capacity. A reduction protects stored and incoming stone. |
| Industry / Crafting Speed | Shortens ordinary recipe durations, including the copy held by each factory. | Next cycle. Recipe times round to whole units with a minimum of one for positive durations. |
| Research Speed / Cost | Shortens both science recipes and reduces unlock costs. Updates the selected technology's target. | Keeps accumulated progress. The game supplies the difficulty adjustment. |
| Education / Guild Speed | Shortens the seven education durations in SystemTunes. | Verified the table keys and arithmetic. Graduation in a running school still needs live confirmation. |
| Naval Travel Speed | Scales raft speed, acceleration and braking and player ship speed and acceleration. Checks ownership changes and resets. | Time actual crossings and check docking at high multipliers in a live colony before release. |
| Ladder, Stair & Transport | Changes ladder spacing and accelerated exit timing, stair speed, and slide and elevator speed and acceleration. | At 0.5×, ladder entries are spaced farther apart and climbing itself stays at normal speed. |
| Tool Wear Rate | Scales wear on harvesting and factory components. | Includes mining and woodcutting. Does not change durability already spent. |

## Existing saves

The Earthworks slider uses the game's rock height to estimate progress on partially worked blocks. Tests exercise the shipped progress event at every step from zero through four completed cycles. Changing the requirement updates the displayed fraction so another edit preserves the same amount of work. The mod leaves surface markers, stockpile contents and workers alone.

The game saves the cutting or mining countdown separately from its configured duration. The first pass keeps positive saved times that fit the selected duration. Older, longer countdowns are converted proportionally. There is no marker distinguishing an old partial timer that already fits from one scaled before saving. Completed cycles keep zero or negative time so the game can finish extraction. Subsequent slider changes preserve the fraction of work remaining.

## Reproducing the checks

Run the [build and test commands](README.md#build-and-test). The [Blueprint tests](scripts/test_blueprints.py) check the panel, timers, settings and resets, including 89 recipe rows, 207 unlock rows and seven education durations from the game. Additional workshop rows depend on the active colony. The [benchmark](scripts/benchmark_blueprints.py) times routine checks and a full Earthworks update separately.
