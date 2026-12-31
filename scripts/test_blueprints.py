"""Run on the compiled Blueprints in a fresh Unreal Python commandlet.

All fixtures are in-memory modkit defaults, discarded when the commandlet exits.
No game save, PIE session, or native gameplay implementation is needed.
"""

import math

import unreal as u


def cdo(name):
    path = name if name.startswith("/") else "/Script/ProjectArco." + name
    return u.get_default_object(u.load_class(None, path))


def get(obj, name):
    return obj.get_editor_property(name)


def put(obj, name, value):
    obj.set_editor_property(name, value)


def close(actual, expected):
    assert math.isclose(actual, expected, abs_tol=0.001), (actual, expected)


# Slate treats Space as a click on the focused button. Check the compiled
# templates, including the shared row used by every slider and reset button.
for widget, controls in {
    "WBP_HudToggle": ("ToggleButton",),
    "WBP_ConfigPanel": ("CloseButton", "ResetButton", "ResetWhiskersBtn",
                        "ResetCropsBtn", "ResetMiningBtn", "ResetIndBtn", "RowsScroll"),
    "WBP_MultiplierRow": ("ValueSlider", "RowResetBtn"),
}.items():
    path = f"/Game/Mods/WhiskerTweaks/{widget}.{widget}_C"
    assert not get(cdo(path), "bIsFocusable"), widget
    for name in controls:
        control = u.find_object(None, f"{path}:WidgetTree.{name}")
        assert control, (widget, name)
        prop = "bIsFocusable" if isinstance(control, u.ScrollBox) else "IsFocusable"
        assert not get(control, prop), (widget, name)
u.log("WWTEST Tweaks keyboard focus passed")

hud = cdo("/Game/Mods/WhiskerTweaks/WBP_HudToggle.WBP_HudToggle_C")
vec = u.Vector2D
put(hud, "PressPoint", vec(38, 26))
put(hud, "Origin", vec(18, 16))
hud.call_method("DragPoint", args=(vec(41, 30),))
assert not get(hud, "Moved")
dest = hud.call_method("DragPoint", args=(vec(320, 260),))
assert get(hud, "Moved")
close(dest.x, 300)
close(dest.y, 250)
hud.call_method("DragPoint", args=(vec(38, 26),))
assert get(hud, "Moved")
put(hud, "Moved", False)
for bounds, x, y in [(vec(960, 540), 810, 506), (vec(100, 30), 0, 0)]:
    for point, ex, ey in [(vec(-1, -5), 0, 0), (vec(3000, 3000), x, y)]:
        pos = hud.call_method("Constrain", args=(point, vec(150, 34), bounds))
        close(pos.x, ex)
        close(pos.y, ey)
u.log("WWTEST HUD click tolerance, drag offset, return and bounds passed")


mod = cdo("/Game/Mods/WhiskerTweaks/BP_MapLoad.BP_MapLoad_C")
systems = cdo("ArcoSystems")
agent = cdo("Prototype_Agent")
library = u.get_default_object(u.SystemLibrary)
row = cdo("/Game/Mods/WhiskerTweaks/WBP_MultiplierRow.WBP_MultiplierRow_C")
for name, kind in (("ValueText", u.TextBlock), ("ValueSlider", u.Slider)):
    library.call_method("SetObjectPropertyByName", args=(row, name, u.new_object(kind)))
library.call_method("SetStringPropertyByName", args=(row, "Key", "oreMineSpeed"))
row.call_method("BeginSliderDrag")
assert get(row, "DeferChange")
for value in (2.0, 4.5, 6.0):
    row.call_method("HandleSliderChanged", args=(value,))
    close(get(row, "PendingValue"), value)
row.call_method("EndSliderDrag")
assert not get(row, "DeferChange")
close(get(row, "PendingValue"), -1)
row.call_method("BeginSliderDrag")
row.call_method("HandleSliderChanged", args=(7.0,))
row.call_method("SetDisplayValue", args=(1.0,))
close(get(row, "PendingValue"), -1)
row.call_method("EndSliderDrag")
library.call_method("SetStringPropertyByName", args=(row, "Key", "moveSpeed"))
row.call_method("BeginSliderDrag")
assert not get(row, "DeferChange")
row.call_method("HandleSliderChanged", args=(2.0,))
close(get(row, "PendingValue"), -1)
row.call_method("EndSliderDrag")
u.log("WWTEST slider drag, cancellation and immediate controls passed")

library.call_method("SetObjectPropertyByName", args=(mod, "Sys", systems))
world = get(systems, "m_worldMeta")
population = get(world, "Population")
agents = get(population, "agents")
agents[1] = agent
state = get(agent, "m_state")
run = mod.call_method
assert get(mod, "ModId") == "WhiskerTweaks"
assert get(mod, "YieldStore") == "WhiskerTweaks.YieldCells"
run("InitDefaultSettings")
settings = get(mod, "Settings")
assert len(settings) == 23
assert settings["earthworksStonePerBlock"] == 5
assert settings["earthworksStorage"] == 21

# Exercise the panel's actual registrations with in-memory Slate controls.
panel_path = "/Game/Mods/WhiskerTweaks/WBP_ConfigPanel.WBP_ConfigPanel_C"
panel = cdo(panel_path)
for widget in u.ObjectIterator():
    if not u.Object.get_path_name(widget).startswith(panel_path + ":WidgetTree."):
        continue
    name = u.Object.get_name(widget)
    if widget.get_class().get_name() == "WBP_MultiplierRow_C":
        for prop, control in (("ValueSlider", u.Slider), ("ValueText", u.TextBlock),
                              ("LabelText", u.TextBlock)):
            library.call_method("SetObjectPropertyByName", args=(widget, prop, u.new_object(control)))
    elif not (name.startswith("Reset") or name == "CloseButton"):
        continue
    library.call_method("SetObjectPropertyByName", args=(panel, name, widget))

panel.call_method("Construct")
rows = get(panel, "RowsByKey")
assert set(rows.keys()) == set(settings.keys())
for key, control in rows.items():
    assert get(control, "Key") == key
    assert str(get(get(control, "LabelText"), "Text"))
    low, high, step = 0.5, 21, 0.5
    if key == "earthworksStorage":
        low, high, step = 13, 233, 1
    elif key == "earthworksStonePerBlock":
        low, high, step = 1, 5, 1
    elif key in ("toolWear", "debuffScale"):
        low, high, step = 0, 2, 0.1
    slider = get(control, "ValueSlider")
    for prop, expected in (("MinValue", low), ("MaxValue", high), ("StepSize", step),
                           ("Value", settings[key])):
        close(get(slider, prop), expected)
    control.call_method("BeginSliderDrag")
    control.call_method("HandleSliderChanged", args=(high + step,))
    if get(control, "DeferChange"):
        close(get(control, "PendingValue"), high)
    if key in ("earthworksSpeed", "earthworksStonePerBlock"):
        assert get(control, "DeferChange")
    expected = str(high) if key in ("earthworksStorage", "earthworksStonePerBlock") else f"{high:.1f}x"
    assert str(get(get(control, "ValueText"), "Text")) == expected, key
    if key == "earthworksStonePerBlock":
        control.call_method("HandleSliderChanged", args=(2.1,))
        close(get(control, "PendingValue"), 2)
        control.call_method("HandleSliderChanged", args=(0.0,))
        close(get(control, "PendingValue"), 1)
        assert str(get(get(control, "ValueText"), "Text")) == "1"
    control.call_method("EndSliderDrag")
    control.call_method("SetDisplayValue", args=(float(low),))
    control.call_method("HandleResetClicked")
    close(get(slider, "Value"), settings[key])
    expected = {"earthworksStorage": "Auto", "earthworksStonePerBlock": "5"}.get(key, "1.0x")
    assert str(get(get(control, "ValueText"), "Text")) == expected, key
u.log("WWTEST all 23 compiled panel rows, ranges, labels and resets passed")


def expect_stats(speed, capacity, work):
    close(get(state, "derived_speedPercent"), speed)
    close(get(state, "derived_carryCapacity"), capacity)
    close(get(state, "derived_productivity"), work)


settings["moveSpeed"] = 2.0
settings["carryCap"] = 3.0
settings["workSpeed"] = 4.0
for _ in range(10):
    run("ApplyAgentModifiers")
    expect_stats(200, 9, 400)

# Model an engine refresh between ticks.
put(state, "derived_speedPercent", 100.0)
run("ApplyAgentModifiers")
expect_stats(200, 9, 400)
camp = cdo("TerraformCamp")
get(world, "m_terraformCamps").add(camp)
stock = get(camp, "m_storageStockpile")
stock.import_text('(Slots=(("stone",(capacity=21,count=19,reservedSpaceForDropoff=4))))')
slots = get(stock, "Slots")
settings["earthworksStorage"] = 144.0
run("ApplyStoneStorage")
close(get(slots["stone"], "capacity"), 144)
settings["earthworksStorage"] = 13.0
run("ApplyStoneStorage")
close(get(slots["stone"], "capacity"), 23)
close(get(slots["stone"], "count"), 19)
close(get(slots["stone"], "reservedSpaceForDropoff"), 4)
u.log("WWTEST storage passed")
mods = get(state, "modifierState")
mods.import_text('(activeModifiers_all=(("test.weather",(speedMod=-20,productivityMod=-10,carryMod=1))))')
run("ApplyAgentModifiers")
expect_stats(160, 12, 360)
u.log("WWTEST mods passed")

global_mods = get(population, "m_globalModifiersState")
global_mods.import_text('(activeModifiers_all=(("test.food",(speedMod=10,productivityMod=20,carryMod=1))))')
settings["debuffScale"] = 0.5
run("ApplyAgentModifiers")
expect_stats(200, 15, 460)
settings["debuffScale"] = 0.0
run("ApplyAgentModifiers")
expect_stats(220, 15, 480)
run("InitDefaultSettings")
run("ApplyAgentModifiers")
expect_stats(90, 5, 110)
# With all four sliders reset, future native changes belong to the game.
put(state, "derived_speedPercent", 80)
run("ApplyAgentModifiers")
expect_stats(80, 5, 110)
u.log("WWTEST active modifiers and reset passed")

stock.import_text('(Slots=(("stone",(capacity=23,count=10,reservedSpaceForDropoff=2))))')
run("ApplyStoneStorage")
close(get(get(stock, "Slots")["stone"], "capacity"), 21)
cell = cdo("TerraformCell")
put(cell, "workTimePerCycle", 14.0)
get(world, "m_terraformCells").add(cell)
settings["earthworksSpeed"] = 7.0
run("ApplyEarthworks")
close(get(cell, "workTimePerCycle"), 2)
fill_cells = get(world, "m_terraformCells")
fill_kind = u.load_class(None, "/Script/ProjectArco.TerraformCell")
other_cell = u.new_object(fill_kind)
put(other_cell, "workTimePerCycle", 10.0)
fill_cells.add(other_cell)
run("RefreshFillCells")
close(get(other_cell, "workTimePerCycle"), 10 / 7)
fill_cells.discard(other_cell)
replacement = u.new_object(fill_kind)
put(replacement, "workTimePerCycle", 10.0)
fill_cells.add(replacement)
put(cell, "workTimePerCycle", 1.75)
run("RefreshFillCells")
close(get(cell, "workTimePerCycle"), 1.75)
close(get(replacement, "workTimePerCycle"), 10 / 7)
settings["earthworksSpeed"] = 21.0
run("ApplyCategory", args=("earthworksSpeed",))
close(get(replacement, "workTimePerCycle"), 10 / 21)
close(get(cell, "workTimePerCycle"), 14 / 21)
u.log("WWTEST earthworks passed")

# Stone cost controls the number of work cycles, independently of worker
# timing and camp capacity. A surface marker can inherit a parent's settings.
cost_key = "earthworksStonePerBlock"
topper = u.new_object(fill_kind)
put(topper, "m_isTopperCell", True)
put(topper, "nCyclesRequired", 1)
fill_cells.add(topper)
short_block = u.new_object(fill_kind)
put(short_block, "nCyclesRequired", 3)
fill_cells.add(short_block)
for cost in (1, 2, 4, 3, 5):
    settings[cost_key] = float(cost)
    run("ApplyCategory", args=(cost_key,))
    close(get(cell, "nCyclesRequired"), cost)
    close(get(replacement, "nCyclesRequired"), cost)
    close(get(replacement, "workTimePerCycle"), 10 / 21)
    close(get(topper, "nCyclesRequired"), 1)
    close(get(short_block, "nCyclesRequired"), min(3, cost))
    close(get(get(stock, "Slots")["stone"], "capacity"), 21)
settings["earthworksSpeed"] = 1.0
settings[cost_key] = 1.0
run("ApplyEarthworks")
close(get(cell, "workTimePerCycle"), 14)
close(get(cell, "nCyclesRequired"), 1)
new_fill = u.new_object(fill_kind)
put(new_fill, "nCyclesRequired", 5)
fill_cells.discard(replacement)
fill_cells.add(new_fill)
run("RefreshFillCells")
close(get(new_fill, "nCyclesRequired"), 1)
settings["earthworksSpeed"] = 21.0
run("ApplyCategory", args=("earthworksSpeed",))
close(get(new_fill, "nCyclesRequired"), 1)
close(get(cell, "workTimePerCycle"), 14 / 21)
u.log("WWTEST stone per block range, replacement, toppers, speed and camp independence passed")

industry = cdo("Industry")
get(world, "industries_components").add(industry)
put(industry, "m_activeRecipeKey", "recipe.lumbermill")
recipe = get(industry, "m_recipe")
put(recipe, "baseRecipeTime", 233.0)
durations = get(mod, "OrigRecipeTimes")
durations["recipe.lumbermill"] = 233
durations["recipe.basicResearch"] = 144
settings["toolWear"] = 0.5
settings["industrySpeed"] = 2.0
settings["researchSpeed"] = 3.0
for _ in range(2):
    run("ApplyIndustryComponents")
    close(get(recipe, "baseRecipeTime"), 117)
    close(get(industry, "m_baseToolWear"), 0.01)
put(industry, "m_activeRecipeKey", "recipe.basicResearch")
put(recipe, "baseRecipeTime", 144.0)
run("ApplyIndustryComponents")
close(get(recipe, "baseRecipeTime"), 48)
research = get(systems, "m_researchState")
research.import_text("(activeResearch=test.tech,activeResearchTier=2,activeResearchRequiredProgress=3300)")
run("RefreshResearchTarget", args=("other.tech", 9))
close(get(research, "activeResearchRequiredProgress"), 3300)
run("RefreshResearchTarget", args=("test.tech", 11))
close(get(research, "activeResearchRequiredProgress"), 1100)
close(get(research, "activeResearchTier"), 2)
run("RefreshResearchTarget", args=("test.tech", 33))
close(get(research, "activeResearchRequiredProgress"), 3300)
u.log("WWTEST industry passed")

chop = cdo("Choppable")
put(chop, "ResourceType", "wood")
put(chop, "currentChopTimeRemaining", 5.0)
get(world, "harvestableComponents").add(chop)
settings["treeChopSpeed"] = 5.0
settings["woodYield"] = 4.0
settings["stoneYield"] = 3.0
settings["oreYield"] = 5.0
settings["stoneMineSpeed"] = 2.0
settings["oreMineSpeed"] = 2.5
run("ApplyChoppables")
close(get(chop, "baseChopTime"), 1.0)
close(get(chop, "currentChopTimeRemaining"), 1.0)
close(get(chop, "nReturnedOnChop"), 8)
close(get(chop, "baseToolWear"), 0.0125)
put(chop, "bMineable", True)
put(chop, "ResourceType", "stone")
run("ApplyChoppables")
close(get(chop, "baseChopTime"), 2.5)
close(get(chop, "nReturnedOnChop"), 6)
put(chop, "ResourceType", "copper")
run("ApplyChoppables")
close(get(chop, "baseChopTime"), 2.0)
close(get(chop, "nReturnedOnChop"), 10)
u.log("WWTEST harvesting passed")

ladder = cdo("Ladder")
stairs = cdo("Stairs")
slide = cdo("Slide")
elevators = cdo("ElevatorSystem")
elevator = cdo("Elevator")
library.call_method("SetObjectPropertyByName", args=(systems, "m_elevatorSystem", elevators))
get(elevators, "m_elevatorShafts").append(elevator)
put(elevator, "m_platformMaxSpeed", 120.0)
put(elevator, "m_platformAccel", 50.0)
get(world, "ladders_components").add(ladder)
get(world, "ladders_components_ticking").add(ladder)
get(world, "stairs_components").add(stairs)
get(world, "slides_components").add(slide)
settings["transportSpeed"] = 4.0
run("ApplyTransport")
close(get(ladder, "ladderSpeedMult"), 4.0)
close(get(ladder, "timeBetweenClimbers"), 0.5)
close(get(get(stairs, "m_config"), "m_stairBaseSpeed"), 240)
close(get(slide, "m_maxSpeed"), 840)
close(get(elevator, "m_platformMaxSpeed"), 480)
close(get(elevator, "m_platformAccel"), 200)
put(slide, "m_maxSpeed", 800)
run("RefreshTransport", args=(True,))
close(get(slide, "m_maxSpeed"), 800)
run("InitDefaultSettings")
for method in ("ApplyChoppables", "ApplyIndustryComponents", "ApplyTransport", "ApplyEarthworks"):
    run(method)
close(get(chop, "baseChopTime"), 5.0)
close(get(chop, "nReturnedOnChop"), 2)
close(get(cell, "workTimePerCycle"), 14)
close(get(replacement, "workTimePerCycle"), 10)
assert not len(get(mod, "KnownFillCells"))
assert not len(get(mod, "OrigFillCycles"))
close(get(new_fill, "nCyclesRequired"), 5)
close(get(cell, "nCyclesRequired"), 5)
close(get(short_block, "nCyclesRequired"), 3)
close(get(ladder, "ladderSpeedMult"), 1.0)
close(get(slide, "m_maxSpeed"), 210)
close(get(elevator, "m_platformMaxSpeed"), 120)
close(get(elevator, "m_platformAccel"), 50)
close(get(recipe, "baseRecipeTime"), 144)
close(get(industry, "m_baseToolWear"), 0.02)
u.log("WWTEST transport and reset passed")

routes = cdo("RaftRouteAssignments")
raft = cdo("RaftShuttle")
navy = cdo("NavySystem")
ocean = cdo("/Script/NauticalKit.NauticalOcean")
ship = cdo("/Script/NauticalKit.NauticalShip")
island = cdo("/Script/NauticalKit.NauticalIsland")
for owner, prop, obj in [(systems, "m_raftRouteAssignments", routes),
                         (systems, "m_navySystem", navy), (navy, "ocean", ocean),
                         (ship, "owningIsland", island)]:
    library.call_method("SetObjectPropertyByName", args=(owner, prop, obj))
get(routes, "allShuttles").add(raft)
get(get(ocean, "State"), "ships")[11] = ship
get(island, "State").import_text("(faction=Player)")
for key, value in [("m_maxSpeed", 100), ("m_accel", 40), ("m_brakeAccel", 60)]:
    put(raft, key, float(value))
get(ship, "config").import_text("(moveSpeedMax=90,Acceleration=35,rotateSpeed=15)")


def check_naval(r, s):
    close(get(raft, "m_maxSpeed"), 100 * r)
    close(get(raft, "m_accel"), 40 * r)
    close(get(raft, "m_brakeAccel"), 60 * r)
    cfg = get(ship, "config")
    close(get(cfg, "moveSpeedMax"), 90 * s)
    close(get(cfg, "Acceleration"), 35 * s)
    close(get(cfg, "rotateSpeed"), 15)


settings["transportSpeed"] = 4.0
run("ApplyTransport")
check_naval(1, 1)
settings["transportSpeed"] = 1.0
run("ApplyTransport")
for factor in (4.0, 21.0, 0.5, 1.0, 3.0):
    settings["navalSpeed"] = factor
    run("ApplyCategory", args=("navalSpeed",))
    run("RefreshNaval", args=(True,))
    check_naval(factor, factor)
get(island, "State").import_text("(faction=Pirate)")
run("RefreshNaval", args=(True,))
check_naval(3, 1)
get(island, "State").import_text("(faction=Player)")
run("RefreshNaval", args=(True,))
check_naval(3, 3)
run("InitDefaultSettings")
run("RefreshNaval", args=(False,))
check_naval(1, 1)
u.log("WWTEST naval speed, ownership, independent transport and reset passed")

# The editor has no native ladder movement. Feed simulated positions into the
# compiled tick's collection step and check exactly which exits it requests.
ladder_data = get(ladder, "m_data")


def set_climb(down=False):
    target = 50 if down else 150
    ladder_data.import_text(
        '(groundPos=(X=12,Y=28,Z=100),m_climbingAgents=('
        '(destination=(X=7,Y=8,Z=150)),'
        f'(Agent="{agent.get_path_name()}",destination=(X=10,Y=20,Z={target}),wantGoDown={down})))')
    assert get(get(ladder_data, "m_climbingAgents")[1], "Agent") == agent


def check_climb(z, mult, should_exit, display_offset):
    put(state, "position", u.Vector(10, 20, z))
    exits = run("CollectClimbExits", args=(mult,))
    assert len(exits) == int(should_exit), (z, mult, exits)
    if should_exit:
        assert exits[agent] == ladder
    climbers = get(ladder_data, "m_climbingAgents")
    if len(climbers):
        assert get(climbers[0], "destination") == u.Vector(7, 8, 150)
        dest = get(climbers[1], "destination")
        close(dest.z, 50 if get(climbers[1], "wantGoDown") else 150)
        if should_exit:
            close(dest.x, 12)
            close(dest.y, 28)
    close(get(state, "position").z, z)
    offset = get(state, "animationPositionOffset")
    close(offset.x, 3)
    close(offset.y, 4)
    close(offset.z, display_offset)


set_climb()
put(state, "animationPositionOffset", u.Vector(3, 4, 5))
check_climb(100, 21, False, 5)
for _ in range(2):
    check_climb(102.3, 21, False, 51)
assert get(get(ladder_data, "m_climbingAgents")[1], "destination") == u.Vector(10, 20, 150)
check_climb(102.4, 21, True, 5)
set_climb()
check_climb(112.4, 4, False, 42.2)
check_climb(112.5, 4, True, 5)
set_climb()
check_climb(149, 1, False, 5)
check_climb(149, 0.5, False, 5)
set_climb(down=True)
check_climb(102, 21, False, 5)
check_climb(97.7, 21, False, -41)
check_climb(97.6, 21, True, 5)
check_climb(98, 21, False, -35)
run("ApplyTransport")
close(get(state, "animationPositionOffset").z, 5)
check_climb(98, 21, False, -35)
ladder_data.import_text(
    f'(m_climbingAgents=(),m_waitingAgents=((Agent="{agent.get_path_name()}",'
    'destination=(Z=50),wantGoDown=True)))')
assert get(get(ladder_data, "m_waitingAgents")[0], "Agent") == agent
check_climb(97, 21, False, 5)
assert not len(get(mod, "ClimbOffsets"))
set_climb()
check_climb(101, 4, False, 8)
# Don't restore a stale offset if the game has already taken over animation.
put(state, "animationPositionOffset", u.Vector(3, 4, 9))
check_climb(101, 1, False, 9)
u.log("WWTEST ladder ascent, descent, 21x threshold, centered exits and cleanup passed")

# The field simulation normally performs these rock reductions between polls.
terrain = get(systems, "m_terrain")
terrain.import_text("(FarmCells=((CellIndex=0,FieldIndex=0)),"
                    "FarmFields=((RemovingRocksActive=1)),Cells=((Rocks=10)))")
put(terrain, "ExternalCropGrowthModifier", 1.25)
put(terrain, "ExternalCropYieldModifier", 1.1)
for name in ("OrigExtCropGrowth", "LastCropGrowth"):
    library.call_method("SetDoublePropertyByName", args=(mod, name, 1.25))
settings["cropYield"] = 3.0
settings["cropGrowth"] = 2.0
settings["soilRecovery"] = 4.0
for _ in range(3):
    run("ApplyFarmTerrain")
    close(get(terrain, "GlobalCropYieldFactor"), 3)
    close(get(terrain, "ExternalCropYieldModifier"), 1.1)
    close(get(terrain, "ExternalCropGrowthModifier"), 2.5)
    close(get(get(terrain, "FarmCropConfig"), "YearsForFullNutrientRecovery"), 0.25)
put(terrain, "ExternalCropGrowthModifier", 1.5)
run("ApplyFarmTerrain")
close(get(terrain, "ExternalCropGrowthModifier"), 3.0)
settings["rockClearSpeed"] = 2.5
cells = get(terrain, "Cells")
rocks = cells[0]
run("ApplyRockClearing", args=(0.5,))
put(rocks, "Rocks", 9)
cells[0] = rocks
run("ApplyRockClearing", args=(0.5,))
close(get(cells[0], "Rocks"), 8)
put(rocks, "Rocks", 7)
cells[0] = rocks
run("ApplyRockClearing", args=(0.5,))
close(get(cells[0], "Rocks"), 5)
run("InitDefaultSettings")
run("ApplyFarmTerrain")
close(get(terrain, "ExternalCropGrowthModifier"), 1.5)
close(get(terrain, "GlobalCropYieldFactor"), 1.0)
settings["rockClearSpeed"] = 1.0
run("ApplyRockClearing", args=(0.5,))
assert len(get(mod, "PrevFarmRocks")) == 0
settings["rockClearSpeed"] = 0.5
run("ApplyRockClearing", args=(0.5,))
for expected in (5, 4):
    put(rocks, "Rocks", 4)
    cells[0] = rocks
    run("ApplyRockClearing", args=(0.5,))
    close(get(cells[0], "Rocks"), expected)
u.log("WWTEST crop, soil and rock clearing passed")

# A replacement with no count change still needs scaling. Existing components
# keep their live values across construction bursts and changes in ladder use.
run("InitDefaultSettings")
settings["stoneMineSpeed"] = 5.0
targets = get(world, "mineHarvestables")
kind = u.load_class(None, "/Script/ProjectArco.Choppable")


def stone_target():
    item = u.new_object(kind)
    put(item, "bMineable", True)
    put(item, "ResourceType", "stone")
    put(item, "baseChopTime", 5.0)
    return item


old = stone_target()
untouched = stone_target()
targets.add(untouched)
targets.add(old)
run("ApplyChoppables")
close(get(old, "baseChopTime"), 1)
targets.discard(old)
new = stone_target()
targets.add(new)
put(untouched, "baseChopTime", 3.25)
library.call_method("SetBoolPropertyByName", args=(mod, "IsReady", True))
get(world, "ladders_components_ticking").discard(ladder)
run("ReceiveTick", args=(1.0,))
close(get(new, "baseChopTime"), 1)
close(get(untouched, "baseChopTime"), 3.25)
assert len(get(mod, "PendingChops")) == 0
group = [stone_target() for _ in range(65)]
for item in group:
    targets.add(item)
run("ReceiveTick", args=(1.0,))
assert len(get(mod, "PendingChops")) == 33
assert sum(get(item, "baseChopTime") == 1 for item in group) == 32
run("ReceiveTick", args=(0.016,))
assert len(get(mod, "PendingChops")) == 1
settings["stoneMineSpeed"] = 1.0
run("ApplyChoppables")
assert len(get(mod, "PendingChops")) == 0
for item in group:
    close(get(item, "baseChopTime"), 5)
assert not get(mod, "WatchChops")
idle_target = stone_target()
targets.add(idle_target)
run("ReceiveTick", args=(1.0,))
assert not len(get(mod, "KnownMines"))
assert idle_target not in get(mod, "OrigChopTime")
settings["stoneMineSpeed"] = 5.0
run("ApplyCategory", args=("stoneMineSpeed",))
assert get(mod, "WatchChops")
close(get(idle_target, "baseChopTime"), 1)
settings["stoneMineSpeed"] = 1.0
run("ApplyCategory", args=("stoneMineSpeed",))
close(get(idle_target, "baseChopTime"), 5)
u.log("WWTEST mining replacements, batch limit, placement and reset passed")

settings["transportSpeed"] = 4.0
run("ApplyTransport")
extra = u.new_object(u.load_class(None, "/Script/ProjectArco.Ladder"))
put(extra, "timeBetweenClimbers", 2.0)
get(world, "ladders_components_ticking").add(extra)
run("RefreshTransport", args=(True,))
close(get(extra, "timeBetweenClimbers"), 0.5)
put(extra, "timeBetweenClimbers", 0.75)
get(world, "ladders_components").add(extra)
get(world, "ladders_components_ticking").discard(extra)
run("RefreshTransport", args=(True,))
close(get(extra, "timeBetweenClimbers"), 0.75)
settings["transportSpeed"] = 1.0
run("ApplyTransport")
close(get(extra, "timeBetweenClimbers"), 2.0)
u.log("WWTEST new and idle ladder discovery passed")

for i in range(2, 9):
    agents[i] = agent
settings["moveSpeed"] = 2.0
run("ApplyAgentModifiers")
close(get(state, "derived_speedPercent"), 180)
for expected in (2, 4, 6, 8):
    put(state, "derived_speedPercent", 100)
    run("RefreshAgentStats", args=(0.0625,))
    close(get(state, "derived_speedPercent"), 180)
    assert get(mod, "StatIndex") == expected
# A newly applied colony buff enters at the next pass boundary.
run("RefreshAgentStats", args=(0.0625,))
global_mods.import_text('(activeModifiers_all=(("test.food",(speedMod=25,productivityMod=20,carryMod=1))))')
run("RefreshAgentStats", args=(0.1875,))
close(get(state, "derived_speedPercent"), 180)
run("RefreshAgentStats", args=(0.0625,))
close(get(state, "derived_speedPercent"), 210)
global_mods.import_text('(activeModifiers_all=(("test.food",(speedMod=10,productivityMod=20,carryMod=1))))')
settings["moveSpeed"] = 1.0
run("ApplyAgentModifiers")
close(get(state, "derived_speedPercent"), 90)
u.log("WWTEST scheduled population updates and immediate reset passed")

# Terrain health caps what can actually be taken. Mirror the shipped deposit
# and wild plant sizes. Use a nonzero origin and a second layer to test indexing.
run("InitDefaultSettings")
terrain.import_text(
    "(Origin=(X=-3,Y=5,Z=-1),Extent=(X=6,Y=1,Z=2),Cells=("
    "(TypesAndFlags=160,Health=2),(TypesAndFlags=32,Health=3),"
    "(TypesAndFlags=32,Health=8),(TypesAndFlags=1,Health=5),"
    "(TypesAndFlags=2,Health=8),(TypesAndFlags=4,Health=6),"
    "(TypesAndFlags=1,Health=5),(TypesAndFlags=32,Health=0),"
    "(TypesAndFlags=6,Health=10),(TypesAndFlags=0,Health=5),"
    "(TypesAndFlags=32,Health=18),(TypesAndFlags=32,Health=2)),"
    "FarmCells=((CellIndex=6,CropIndex=7,PotentialYield=1.25),"
    "(CellIndex=8,CropIndex=0,PotentialYield=2),"
    "(CellIndex=9,CropIndex=1,PotentialYield=2,HarvestedYield=1)))")
cells = get(terrain, "Cells")
farm_cell = cells[6]
put(farm_cell, "FarmCellIndex", 0)
cells[6] = farm_cell
farm_rows = get(terrain, "FarmCells")
for i, fc in enumerate(farm_rows):
    put(fc, "GrowingNumberCached", 2)
    farm_rows[i] = fc


def pos(i):
    return u.IntVector(i % 6 - 3, 5, i // 6 - 1)


def amounts():
    return [get(c, "Health") for c in cells]


def remaining(i, value):
    cell = cells[i]
    put(cell, "Health", value)
    cells[i] = cell


base = [2, 3, 8, 5, 8, 6, 5, 0, 10, 5, 18, 2]
assert amounts() == base, amounts()
settings["stoneYield"] = 21.0
settings["oreYield"] = 21.0
settings["woodYield"] = 1.5
settings["cropYield"] = 3.0
# Preview the three stock deposit sizes before a mining job exists.
settings["stoneYield"] = 1.0
settings["oreYield"] = 4.0
for i in range(3):
    run("PreviewYieldCell", args=(pos(i), True))
assert amounts()[:3] == [2, 12, 32], amounts()
settings["stoneYield"] = 3.0
settings["oreYield"] = 1.0
run("RefreshYieldRecords")
for i in range(3):
    run("PreviewYieldCell", args=(pos(i), True))
assert amounts()[:3] == [6, 3, 8], amounts()
run("RetireYieldCells")
assert amounts() == base
u.log("WWTEST independent stone and ore previews and resets passed")
settings["stoneYield"] = 21.0
settings["oreYield"] = 21.0
for i in range(12):
    assert run("YieldIndex", args=(pos(i),)) == i
for bad in (u.IntVector(-4, 5, -1), u.IntVector(3, 5, 0), pos(12)):
    assert run("YieldIndex", args=(bad,)) == -1
    run("PreviewYieldCell", args=(bad, True))
for _ in range(2):
    for i in range(12):
        get(mod, "YieldSelection").add(pos(i))
        run("PreviewYieldCell", args=(pos(i), i in (0, 1, 2, 7, 10)))
    run("RetireYieldCells")
    assert amounts() == [42, 63, 168, 8, 24, 18, 5, 0, 10, 5, 255, 2], amounts()
assert len(get(mod, "YieldRecords")) == 7
get(mod, "YieldSelection").clear()
run("RetireYieldCells")
assert amounts() == base and not len(get(mod, "YieldOrder")), amounts()
u.log("WWTEST selection preview, cancellation, bounds, farms and byte limit passed")

# Test a real owner/footprint plus tool yield, then promote a preview to a job.
actor = cdo("GridActor")
footprint = get(actor, "liveFootprint")
footprint.import_text("(rootPosition=(X=-3,Y=5,Z=-1))")
block = u.new_object(kind, outer=actor)
put(block, "bMineable", True)
put(block, "ResourceType", "stone")
put(block, "nReturnedOnChop", 2)
targets.add(block)
run("PreviewYieldCell", args=(pos(0), True))
run("ApplyChoppables")
assert amounts()[0] == 42 and get(block, "nReturnedOnChop") == 42
assert get(mod, "YieldOwners")[0] == block
run("RetireYieldCells")
assert amounts()[0] == 42
settings["stoneYield"] = 7.5
run("ApplyCategory", args=("stoneYield",))
assert amounts()[0] == 15 and get(block, "nReturnedOnChop") == 15
settings["stoneYield"] = 1.0
run("ApplyCategory", args=("stoneYield",))
assert amounts()[0] == 2 and get(block, "nReturnedOnChop") == 2
footprint.import_text("(rootPosition=(X=-2,Y=5,Z=-1))")
put(block, "ResourceType", "copperore")
settings["oreYield"] = 4.0
run("ApplyCategory", args=("oreYield",))
assert amounts()[:2] == [2, 12] and get(block, "nReturnedOnChop") == 8
settings["oreYield"] = 1.0
run("ApplyCategory", args=("oreYield",))
assert amounts()[:2] == [2, 3] and get(block, "nReturnedOnChop") == 2
# A partial copper job with only two units must override the stone preview.
remaining(1, 2)
settings["stoneYield"] = 4.0
settings["oreYield"] = 3.0
run("PreviewYieldCell", args=(pos(1), True))
run("ApplyOneChoppable", args=(block,))
assert amounts()[1] == 6 and get(block, "nReturnedOnChop") == 6
settings["stoneYield"] = 1.0
settings["oreYield"] = 1.0
run("ApplyChoppables")
assert amounts()[1] == 2
remaining(1, 3)
targets.discard(block)
u.log("WWTEST marked stone 2 -> 42 -> 15 -> 2 and copper 3 -> 12 -> 3 passed")

settings["stoneYield"] = 21.0
settings["oreYield"] = 21.0
for i in (1, 2, 11):
    run("PreviewYieldCell", args=(pos(i), True))
remaining(1, 42)
remaining(2, 0)
remaining(11, 52)
# Rebuild the ledger with just the saved keys and the current terrain.
records = get(mod, "YieldRecords")
saved = {str(i): records[i] for i in records}
records.clear()
assert run("ReadYieldRecord", args=("1", saved["1"]))
for key in ("2", "11"):
    assert not run("ReadYieldRecord", args=(key, saved[key]))
assert not run("ReadYieldRecord", args=("not-an-index", saved["1"]))
assert not run("ReadYieldRecord", args=("3", saved["1"]))
assert not run("ReadYieldRecord", args=("12", saved["1"]))
run("RefreshYieldRecords")
assert amounts()[1:3] == [42, 0] and amounts()[11] == 52, amounts()
settings["stoneYield"] = 1.0
settings["oreYield"] = 1.0
run("RefreshYieldRecords")
assert amounts()[1:3] == [2, 0] and amounts()[11] == 52, amounts()
assert not len(get(mod, "YieldRecords"))
u.log("WWTEST partial extraction, depleted block, outside changes and reset passed")

for i, resource, expected in [(3, "wood", 8), (4, "berries", 24), (5, "flax", 18)]:
    footprint.import_text(f"(rootPosition=(X={i - 3},Y=5,Z=-1))")
    plant = u.new_object(kind, outer=actor)
    put(plant, "bMineable", False)
    put(plant, "ResourceType", resource)
    put(plant, "nReturnedOnChop", 2)
    run("ApplyOneChoppable", args=(plant,))
    assert amounts()[i] == expected, (resource, amounts())
    close(get(plant, "nReturnedOnChop"), 3 if resource == "wood" else 6)
run("ApplyFarmTerrain")
run("ApplyFarmTerrain")
farms = get(terrain, "FarmCells")
assert [get(fc, "PotentialYield") for fc in farms] == [3.75, 6, 2]
run("InitDefaultSettings")
run("ApplyFarmTerrain")
run("RefreshYieldRecords")
assert [get(fc, "PotentialYield") for fc in farms] == [1.25, 2, 2]
assert amounts()[3:6] == base[3:6]
u.log("WWTEST wild wood, berries, flax, planted wood, planted food and harvest safety passed")

# A stable drag selection should do no additional per-cell work. A change in
# location at the same size is still a real change, even during a pause.
settings["stoneYield"] = 21.0
settings["oreYield"] = 21.0
settings["woodYield"] = 2.0
selected = get(mod, "YieldMineSelection")
selected.add(pos(0))
run("QueueYieldPreview", args=([pos(3)],))
run("ApplyPendingPreview")
assert amounts()[0] == 42 and amounts()[3] == 10
run("QueueYieldPreview", args=([pos(3)],))
assert not len(get(mod, "PendingPreview"))
selected.clear()
selected.add(pos(1))
run("QueueYieldPreview", args=([],))
run("ApplyPendingPreview")
run("RetireYieldCells")
assert amounts()[:4] == [2, 42, 0, 5], amounts()
selected.clear()
run("QueueYieldPreview", args=([],))
run("RetireYieldCells")
assert amounts()[:4] == [2, 2, 0, 5]

terrain.import_text("(Origin=(X=0,Y=0,Z=0),Extent=(X=80,Y=1,Z=1),Cells=("
                    + ",".join(["(TypesAndFlags=32,Health=2)"] * 80) + "))")
cells = get(terrain, "Cells")
for i in range(80):
    selected.add(u.IntVector(i, 0, 0))
run("QueueYieldPreview", args=([],))
run("ApplyPendingPreview")
assert amounts().count(42) == 32
run("QueueYieldPreview", args=([],))
assert len(get(mod, "PendingPreview")) == 48
selected.clear()
run("QueueYieldPreview", args=([],))
assert not len(get(mod, "PendingPreview"))
for _ in range(3):
    run("RetireYieldCells")
assert amounts() == [2] * 80
u.log("WWTEST selection changes, batching and cancellation passed")

# Exercise the game's selection map and conversion from world coordinates.
viz = cdo("MineViz")
library.call_method("SetObjectPropertyByName", args=(systems, "m_mineViz", viz))
mesh = get(viz, "m_mineToolMeshes")
mesh.import_text("(Locations=(((X=0,Y=0,Z=0),()),((X=1,Y=0,Z=0),())))")
tool = cdo("MineTool")
hover = u.new_object(u.load_class(None, "/Script/ProjectArco.MineToolWidgetComponent"))
library.call_method("SetObjectPropertyByName", args=(mod, "YieldTool", tool))
library.call_method("SetObjectPropertyByName", args=(tool, "m_resourceHoverWidget", hover))
hover.set_visibility(True)
hover.set_world_location(u.Vector(175, 25, 100), False, True)
run("CollectYieldPreview", args=(1.0,))
run("ApplyPendingPreview")
assert amounts()[:4] == [42, 42, 2, 42], amounts()[:4]
hover.set_visibility(False)
mesh.import_text("(Locations=())")
run("CollectYieldPreview", args=(2.0,))
assert amounts() == [2] * 80
u.log("WWTEST native mining drag and hover coordinates passed")

# Entry zero is the game's own None button. The editor has no native tool
# implementation, so test which actions the live Blueprint would send.
controller = cdo("/Game/Code/UnrealComponents/BP_PlayerController_Play.BP_PlayerController_Play_C")
mine_class = get(controller, "m_mineToolClass")
tool_bp = u.get_default_object(mine_class)
params = get(tool_bp, "MetaDataParameters")
ore_values = [get(p, "DefaultValue") for p in get(params, "ScalarParameters")
              if str(get(p, "ParameterName")) == "OreIndex"]
assert ore_values == [-1.0], ore_values
assert get(tool_bp, "m_surveyorWidgetClass")


def survey(actor, selected, first="no_item"):
    get(actor, "m_surveyorInfo").import_text(
        f'(surveyButtons=((oreType="{first}",oreIdx=-1),'
        '(oreType="resource.allores",oreIdx=100),(oreType="goldore",oreIdx=4)),'
        f'currentButtonIdx={selected})')


def start_clear(enabled):
    library.call_method("SetBoolPropertyByName", args=(mod, "StartMiningClear", enabled))


def should_clear(actor):
    return run("ShouldClearMiningView", args=(actor,))


survey(tool, 1)
start_clear(False)
assert not should_clear(tool)
start_clear(True)
assert not should_clear(None)
assert should_clear(tool)
assert get(mod, "HandledMineTool") == tool
for selected in (0, 2, 1):
    survey(tool, selected)
    assert not should_clear(tool)
# New instance, already selected by the player. Returning to All Ores must
# never trigger a second change in the same tool session.
survey(tool_bp, 2)
assert not should_clear(tool_bp)
survey(tool_bp, 1)
assert not should_clear(tool_bp)
get(tool, "m_surveyorInfo").import_text("(surveyButtons=(),currentButtonIdx=1)")
assert not should_clear(tool)
assert get(mod, "HandledMineTool") == tool_bp
survey(tool, 1)
assert should_clear(tool)
survey(tool_bp, 1, "unrelated")
assert not should_clear(tool_bp)
assert get(mod, "YieldTool") == tool
# Exercise the real tick while paused with the yield multiplier at default.
clock = cdo("WorldTime")
library.call_method("SetObjectPropertyByName", args=(systems, "m_worldTime", clock))
library.call_method("SetBoolPropertyByName", args=(clock, "m_paused", True))
library.call_method("SetObjectPropertyByName", args=(mod, "HandledMineTool", None))
settings["stoneYield"] = 1.0
settings["oreYield"] = 1.0
survey(tool, 1)
run("ReceiveTick", args=(0.0,))
assert get(mod, "HandledMineTool") == tool
assert not should_clear(tool)
library.call_method("SetBoolPropertyByName", args=(clock, "m_paused", False))
start_clear(False)
u.log("WWTEST mining entry, manual filter choices, reopened tool and disabled option passed")

# Use the actual game templates. The mining indicator's default duration is
# different from the resource overrides that the worker uses in play.
def harvest_template(asset):
    path = "/Game/GridActors/" + asset + "." + asset.split("/")[-1] + "_C"
    assert u.load_class(None, path)
    return u.find_object(None, path + ":Choppable_GEN_VARIABLE")


def timed_target(template, resource, duration, mineable):
    item = u.new_object(kind)
    put(item, "bMineable", mineable)
    put(item, "ResourceType", resource)
    put(item, "baseChopTime", get(template, "baseChopTime"))
    put(item, "oreChopTimes", get(template, "oreChopTimes"))
    put(item, "currentChopTimeRemaining", duration)
    return item


def expect_timer(item, duration, remaining):
    close(run("ChopDuration", args=(item,)), duration)
    close(get(item, "currentChopTimeRemaining"), remaining)


run("InitDefaultSettings")
mine = harvest_template("Mine/MineIndicator")
overrides = get(mine, "oreChopTimes")
close(overrides["stone"], 21)
close(overrides["ironore"], 55)
settings["stoneMineSpeed"] = 21.0
settings["oreMineSpeed"] = 5.0
settings["treeChopSpeed"] = 2.0
for resource, original in list(overrides.items()) + [("tinore", get(mine, "baseChopTime"))]:
    mult = 21 if str(resource).lower() == "stone" else 5
    item = timed_target(mine, resource, original, True)
    for _ in range(2):
        run("ApplyOneChoppable", args=(item,))
        expect_timer(item, original / mult, original / mult)
    put(item, "currentChopTimeRemaining", original / (mult * 4))
    run("ApplyOneChoppable", args=(item,))
    expect_timer(item, original / mult, original / (mult * 4))
    key = "stoneMineSpeed" if mult == 21 else "oreMineSpeed"
    for speed in (0.5, 1.0):
        settings[key] = speed
        run("ApplyOneChoppable", args=(item,))
        expect_timer(item, original / speed, original / (4 * speed))
    settings[key] = mult

library.call_method("SetBoolPropertyByName", args=(mod, "LoadingChops", True))
for seconds, expected in ((21.0, 1.0), (10.5, 0.5), (0.32, 0.32), (0.0, 0.0), (-0.54, -0.54)):
    item = timed_target(mine, "stone", seconds, True)
    run("ApplyOneChoppable", args=(item,))
    expect_timer(item, 1, expected)
library.call_method("SetBoolPropertyByName", args=(mod, "LoadingChops", False))
for asset in ("tree", "berries", "flax"):
    template = harvest_template("decor/" + asset)
    resource = get(template, "ResourceType")
    original = get(template, "baseChopTime")
    item = timed_target(template, resource, original, False)
    for speed in (21.0, 0.5, 1.0):
        settings["treeChopSpeed"] = speed
        run("ApplyOneChoppable", args=(item,))
        expected = original / speed if asset == "tree" else original
        expect_timer(item, expected, expected)
u.log("WWTEST game mining and plant templates, first work cycle, partial work, load and reset passed")

# Compare the compiled calculations with the actual shipped data, including
# positive recipe times, free unlocks and every education duration row.
def data_column(asset, column):
    table = u.load_asset("/Game/Data/" + asset)
    names = u.DataTableFunctionLibrary.get_data_table_row_names(table)
    values = u.DataTableFunctionLibrary.get_data_table_column_as_string(table, column)
    assert names and len(names) == len(values), (asset, column)
    return {str(key): float(value) for key, value in zip(names, values)}


recipes = data_column("AssetLookups/IndustryRecipes", "recipeTime")
costs = data_column("AssetLookups/TechUnlocksV2", "scienceCost")
tunes = data_column("SystemTunes", "FloatValue")
education = [name for name in tunes if name.startswith("education") and name.endswith("Duration")]
assert len(education) == 7, education
research_rows = {"recipe.basicResearch", "recipe.advancedResearch"}
assert research_rows.issubset(recipes)
for crafting, science, study in ((2.0, 3.0, 19.5), (0.5, 21.0, 0.5), (1.0, 1.0, 1.0)):
    settings["industrySpeed"] = crafting
    settings["researchSpeed"] = science
    settings["educationSpeed"] = study
    for key, t in recipes.items():
        speed = science if key in research_rows else crafting
        expected = max(1, math.floor(t / speed + 0.5)) if t > 0 else t
        close(run("RecipeTime", args=(key, int(t))), expected)
    for cost in set(costs.values()):
        expected = max(1, math.floor(cost / science + 0.5)) if cost > 0 else cost
        close(run("ScienceCost", args=(int(cost),)), expected)
    for key in education:
        close(run("EducationDuration", args=(tunes[key],)), max(1, tunes[key] / study))
u.log(f"WWTEST mounted data: {len(recipes)} recipes, {len(costs)} unlocks, {len(education)} education rows passed")

# Pass actual block progress through the game's Blueprint event, then run
# the mod on a component owned by the same in-memory actor.
fill_path = "/Game/GridActors/TerraformCell.TerraformCell_C"
fill_actor = cdo(fill_path)
rock = fill_actor.get_component_by_class(u.StaticMeshComponent)
if rock is None:
    rock = u.new_object(u.StaticMeshComponent, outer=fill_actor)
fill_target = u.new_object(fill_kind, outer=fill_actor)
fill_template = u.find_object(None, fill_path + ":TerraformCell_GEN_VARIABLE")
close(get(fill_template, "nCyclesRequired"), 5)
close(get(fill_template, "workTimePerCycle"), 10)
assert fill_actor.get_component_by_class(u.StaticMeshComponent) == rock
library.call_method("SetObjectPropertyByName", args=(fill_actor, "rock", rock))
progress_event = ("BndEvt__TerraformCell_TerraformCell_K2Node_ComponentBoundEvent_0_"
                  "TerraformCellStateChange__DelegateSignature")
for completed in range(5):
    fill_actor.call_method(progress_event, args=(completed / 5,))
    assert get(rock, "bHiddenInGame") == (completed == 0)
    close(get(rock, "RelativeScale3D").z, completed / 5)
    for target in (1, 3, 2, 5):
        run("ApplyFillCost", args=(fill_target, target))
        current = get(fill_target, "nCyclesRequired")
        close(current, max(completed + 1, target))
        close(get(rock, "RelativeScale3D").z, completed / current)
u.log("WWTEST actual TerraformCell progress, partially filled blocks and repeated stone cost changes passed")

# A large live edit should take bounded steps and allow an immediate second
# change or reset. Cells removed between steps should never be touched.
library.call_method("SetBoolPropertyByName", args=(mod, "IsReady", True))
fill_cells.clear()
batch = [u.new_object(fill_kind) for _ in range(150)]
for item in batch:
    put(item, "nCyclesRequired", 5)
    fill_cells.add(item)
settings[cost_key] = 1.0
run("ApplyEarthworks")
pending_fills = get(mod, "PendingFillCells")
assert len(pending_fills) == 86
assert sum(get(item, "nCyclesRequired") == 1 for item in batch) == 64
settings[cost_key] = 3.0
run("ApplyEarthworks")
assert len(pending_fills) == 86
removed = pending_fills[0]
before = get(removed, "nCyclesRequired")
fill_cells.discard(removed)
run("ApplyPendingFillCells")
assert len(pending_fills) == 22
run("ApplyPendingFillCells")
assert get(removed, "nCyclesRequired") == before
assert all(get(item, "nCyclesRequired") == 3 for item in fill_cells)
settings[cost_key] = 5.0
run("ApplyEarthworks")
run("ApplyPendingFillCells")
run("ApplyPendingFillCells")
assert all(get(item, "nCyclesRequired") == 5 for item in fill_cells)
assert not len(pending_fills) and not len(get(mod, "KnownFillCells"))
assert not len(get(mod, "OrigFillCycles"))
u.log("WWTEST Earthworks live batching, superseded edits, removals and reset passed")
