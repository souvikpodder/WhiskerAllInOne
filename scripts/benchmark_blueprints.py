"""Run with the Unreal PythonScript commandlet on an already compiled build.

Approximate the cost of scheduled Blueprint work, excluding rendering, pathfinding
and native ladder exits. Population slots reuse one CDO as the editor has no colony.
Timings are diagnostics, never pass/fail thresholds.
"""
import statistics
import time
import unreal as u


def cls(name):
    return u.load_class(None, "/Script/ProjectArco." + name)


def get(obj, prop):
    return obj.get_editor_property(prop)


def setref(obj, prop, value):
    library.call_method("SetObjectPropertyByName", args=(obj, prop, value))


def bench(name, action, count=13, repeat=1, prepare=None):
    if prepare:
        prepare()
    action()
    readings = []
    for _ in range(count):
        if prepare:
            prepare()
        t0 = time.perf_counter_ns()
        for _ in range(repeat):
            action()
        readings.append((time.perf_counter_ns() - t0) / (1e6 * repeat))
    u.log(f"WWPERF {name} median {statistics.median(readings):.4f} ms "
          f"min {min(readings):.4f} max {max(readings):.4f} n={count}")


# Snapshot-sized synthetic workload. No player files or game process needed.
cfg = dict(whiskers=96, choppables=2876, ladders=440, active=8, stairs=111, industries=9, fills=4134)
cfg["settings"] = dict(moveSpeed=21, workSpeed=21, carryCap=21, treeChopSpeed=21,
                       stoneMineSpeed=21, oreMineSpeed=21, woodYield=1.5, oreYield=1.5, stoneYield=1.5,
                       rockClearSpeed=3, cropGrowth=3, industrySpeed=3, researchSpeed=3,
                       earthworksStorage=231, earthworksSpeed=21)
mod = u.get_default_object(u.load_class(None, "/Game/Mods/WhiskerAllInOne/BP_MapLoad.BP_MapLoad_C"))
sys = u.get_default_object(cls("ArcoSystems"))
library = u.get_default_object(u.SystemLibrary)
setref(mod, "Sys", sys)
clock = u.get_default_object(cls("WorldTime"))
setref(sys, "m_worldTime", clock)
library.call_method("SetBoolPropertyByName", args=(clock, "m_paused", False))
assert not get(clock, "m_paused")
world = get(sys, "m_worldMeta")
run = mod.call_method
run("InitDefaultSettings")
settings = get(mod, "Settings")
for key, val in cfg["settings"].items():
    settings[key] = float(val)
settings["transportSpeed"] = 1.0
agent = u.get_default_object(cls("Prototype_Agent"))
population = get(get(world, "Population"), "agents")
for i in range(cfg["whiskers"]):
    population[i+1] = agent
state = get(agent, "m_state")
get(state, "modifierState").import_text('(activeModifiers_all=(("test.a",(speedMod=-20)),("test.b",(carryMod=1)),("test.c",(productivityMod=10))))')
refs = []
for field, name, size in [("mineHarvestables", "Choppable", cfg["choppables"]),
                          ("m_terraformCells", "TerraformCell", cfg["fills"]),
                          ("stairs_components", "Stairs", cfg["stairs"]),
                          ("ladders_components", "Ladder", cfg["ladders"]),
                          ("industries_components", "Industry", cfg["industries"])]:
    items = get(world, field)
    kind = cls(name)
    for _ in range(size):
        obj = u.new_object(kind)
        refs.append(obj)
        items.add(obj)
    assert len(items) == size
chops = get(world, "mineHarvestables")
for obj in get(world, "m_terraformCells"):
    obj.set_editor_property("workTimePerCycle", 10.0)
for obj in chops:
    obj.set_editor_property("bMineable", True)
    obj.set_editor_property("ResourceType", "stone")
ladders = list(get(world, "ladders_components"))
active = get(world, "ladders_components_ticking")
for lad in ladders[:cfg["active"]]:
    active.add(lad)
get(ladders[0], "m_data").import_text(
    f'(groundPos=(Z=100),m_climbingAgents=((Agent="{agent.get_path_name()}",'
    'destination=(Z=150),wantGoDown=False)))')
state.set_editor_property("position", u.Vector(0, 0, 101))
terrain = get(sys, "m_terrain")
terrain.import_text("(FarmCells=(" + ",".join("(CellIndex=0,FieldIndex=0)" for _ in range(404)) + "),FarmFields=((RemovingRocksActive=0)),Cells=((Rocks=10)))")
u.log(f"WWPERF {len(chops)} targets, {len(ladders)} ladders, {len(active)} active, {len(population)} population")
run("ApplyChoppables")
run("ApplyEarthworks")
assert len(get(mod, "KnownFillCells")) == cfg["fills"]
run("ApplyTransport")
run("ApplyAgentModifiers")
library.call_method("SetBoolPropertyByName", args=(mod, "IsReady", True))
assert get(mod, "IsReady")


def frame():
    run("ReceiveTick", args=(1.0 / 60,))


def sync():
    # Force the one-second check without simulating a full second in one frame.
    library.call_method("SetDoublePropertyByName", args=(mod, "SyncAccum", 1.0))


def traffic():
    if ladders[-1] in active:
        active.discard(ladders[-1])
    else:
        active.add(ladders[-1])
    sync()


targets = iter(list(chops))


def mined():
    chops.discard(next(targets))
    sync()


sync()
frame()
bench("ladder check 1x", lambda: run("UpdateLadderClimbs"), repeat=200)
bench("normal frames 1x", frame, count=180)
bench("steady sync 1x", frame, prepare=sync)
bench("ladder traffic sync 1x", frame, prepare=traffic)
bench("mining removal sync 1x", frame, prepare=mined)
bench("fill slider commit", lambda: run("ApplyEarthworks"), count=5)
bench("unchanged fill set", lambda: run("RefreshFillCells"))
settings["transportSpeed"] = 21.0
run("ApplyTransport")
bench("one climber 21x", lambda: run("UpdateLadderClimbs"), repeat=25)
assert len(get(mod, "ClimbOffsets")) == 1
bench("ladder traffic sync 21x", frame, prepare=traffic)

# Isolate the opt-out cost with all the other colony tweaks still running.
settings["transportSpeed"] = 1.0
run("ApplyTransport")
for key in ("treeChopSpeed", "stoneMineSpeed", "oreMineSpeed", "woodYield", "oreYield", "stoneYield", "toolWear"):
    settings[key] = 1.0
run("ApplyChoppables")
bench("harvesting disabled sync 1x", frame, prepare=sync)
