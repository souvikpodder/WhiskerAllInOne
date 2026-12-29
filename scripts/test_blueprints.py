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


mod = cdo("/Game/Mods/WhiskerAllInOne/BP_MapLoad.BP_MapLoad_C")
systems = cdo("ArcoSystems")
agent = cdo("Prototype_Agent")
library = u.get_default_object(u.SystemLibrary)
library.call_method("SetObjectPropertyByName", args=(mod, "Sys", systems))
world = get(systems, "m_worldMeta")
population = get(world, "Population")
agents = get(population, "agents")
agents[1] = agent
state = get(agent, "m_state")
run = mod.call_method
run("InitDefaultSettings")
settings = get(mod, "Settings")
assert len(settings) == 20
assert settings["earthworksStorage"] == 21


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
u.log("WWTEST earthworks passed")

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
u.log("WWTEST industry passed")

chop = cdo("Choppable")
get(world, "harvestableComponents").add(chop)
settings["treeChopSpeed"] = 5.0
settings["woodYield"] = 4.0
settings["oreYield"] = 3.0
settings["stoneMineSpeed"] = 2.0
settings["oreMineSpeed"] = 2.5
run("ApplyChoppables")
close(get(chop, "baseChopTime"), 1.0)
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
u.log("WWTEST harvesting passed")

ladder = cdo("Ladder")
stairs = cdo("Stairs")
slide = cdo("Slide")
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
run("InitDefaultSettings")
for method in ("ApplyChoppables", "ApplyIndustryComponents", "ApplyTransport", "ApplyEarthworks"):
    run(method)
close(get(chop, "baseChopTime"), 5.0)
close(get(chop, "nReturnedOnChop"), 2)
close(get(cell, "workTimePerCycle"), 14)
close(get(ladder, "ladderSpeedMult"), 1.0)
close(get(recipe, "baseRecipeTime"), 144)
close(get(industry, "m_baseToolWear"), 0.02)
u.log("WWTEST transport and reset passed")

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
