"""Prepare a private editor project for WhiskerAllInOne, leaving the modkit intact."""

import gzip
import json
import shutil
import subprocess
import sys
from pathlib import Path


PATCH_35 = "f194eff303084911bcc81bc0c9f78fb9823278cc"
SCHEMA = "Content/DynamicClasses/Whiskerwood-0.7.216.0.jmap.gz"
MOD = "WhiskerAllInOne"

# Suzie creates editor stubs from the jmap. Expose only the pins used by the
# mod without changing layout, serialization, or the game files.
PINS = {
    "AgentState": {
        "derived_speedPercent": "FloatProperty",
        "derived_productivity": "FloatProperty",
        "derived_carryCapacity": "IntProperty",
    },
    "ResourceStockpileSlot": {"capacity": "IntProperty"},
    "Industry": {"m_baseToolWear": "FloatProperty"},
    "IndustryRecipe": {"baseRecipeTime": "FloatProperty"},
    "ResearchState": {"activeResearchRequiredProgress": "IntProperty"},
}


def expose_pins(objects):
    for owner, fields in PINS.items():
        props = objects["/Script/ProjectArco." + owner]["properties"]
        for name, kind in fields.items():
            prop, = (p for p in props if p["name"] == name)
            flags = prop["flags"].split(" | ")
            if (prop["type"] != kind or prop["size"] != 4
                    or "CPF_BlueprintVisible" not in flags or "CPF_EditConst" in flags):
                raise ValueError(f"Unexpected modkit field {owner}.{name}")
            flags.remove("CPF_BlueprintReadOnly")
            prop["flags"] = " | ".join(flags)

    # Ladder ticking uses a private position. Keep that simulation intact and
    # use the game's own single-agent exit when the shorter climb is complete.
    interface = "/Script/ProjectArco.AgentTraversable"
    ladder = objects["/Script/ProjectArco.Ladder"]
    release = objects[interface + ":ForceReleaseAgent"]
    agent, result = release["properties"]
    if (not any(i["class"] == interface for i in ladder["interfaces"])
            or release["function_flags"] != "FUNC_Native | FUNC_Public"
            or agent.get("property_class") != "/Script/ProjectArco.Prototype_Agent"
            or result["type"] != "BoolProperty" or "CPF_ReturnParm" not in result["flags"]):
        raise ValueError("Unexpected ladder release interface")
    release["function_flags"] += " | FUNC_BlueprintCallable"

    # Let the tool handle the same selection as its own ore buttons. The
    # native handler updates the selected button and the terrain together.
    select = objects["/Script/ProjectArco.MineTool:HandleHudAction"]
    action, result = select["properties"]
    if (select["function_flags"] != "FUNC_Native | FUNC_Public"
            or action.get("struct") != "/Script/ProjectArco.HudAction"
            or result["type"] != "BoolProperty" or "CPF_ReturnParm" not in result["flags"]):
        raise ValueError("Unexpected mining tool HUD action")
    select["function_flags"] += " | FUNC_BlueprintCallable"

    # A normal climb ends on the tile center. Let the single-agent release use
    # those same XY coordinates without replacing the ladder's climber array.
    climber = objects["/Script/ProjectArco.AgentState_Climber"]
    dest, = (p for p in climber["properties"] if p["name"] == "destination")
    if (dest.get("struct") != "/Script/CoreUObject.Vector" or dest["size"] != 24
            or "CPF_EditConst" not in dest["flags"]):
        raise ValueError("Unexpected ladder destination")
    dest["flags"] = dest["flags"].replace(" | CPF_EditConst", "")

    # Creation has already filled this countdown before the mod sees a target.
    chop = objects["/Script/ProjectArco.Choppable"]
    timer, = (p for p in chop["properties"] if p["name"] == "currentChopTimeRemaining")
    if (timer["type"] != "FloatProperty" or timer["size"] != 4
            or "CPF_EditConst" not in timer["flags"]):
        raise ValueError("Unexpected chopping countdown")
    timer["flags"] = timer["flags"].replace(" | CPF_EditConst", "")

    state = objects["/Script/ProjectArco.AgentState"]
    offset, = (p for p in state["properties"] if p["name"] == "animationPositionOffset")
    if offset.get("struct") != "/Script/CoreUObject.Vector" or offset["size"] != 24:
        raise ValueError("Unexpected whisker animation offset")
    offset["flags"] = offset["flags"].replace(" | CPF_BlueprintReadOnly", "")


def patch35_file(project, name):
    if (project / SCHEMA).is_file():
        return (project / name).read_bytes()
    # Also support a 0.7.214 checkout with patch 35 already fetched.
    return subprocess.check_output(["git", "-C", str(project), "show", f"{PATCH_35}:{name}"])


def prepare(project):
    build = project / "Intermediate" / MOD
    source = Path(__file__).resolve().parents[1] / "mod"
    dest = build / "Content" / "Mods" / MOD
    dest.mkdir(parents=True, exist_ok=True)
    for folder in ("Binaries", "Build", "Config", "Plugins", "Source", "Content/Assets", "Content/Splash"):
        shutil.copytree(project / folder, build / folder, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("Intermediate", "Saved"))
    for name in ("Whiskerwood.uproject", "GameInstallDirectory.txt"):
        shutil.copy2(project / name, build / name)
    for path in [*source.glob("*.lm"), source / f"PAL_{MOD}.uasset", source / f"{MOD}.uplugin"]:
        shutil.copy2(path, dest / path.name)

    # WWModCook installs unconditionally. Keep that step in the build directory
    # so -StageOnly and failed builds leave the player's installed mod alone.
    (build / "Config/DefaultEditorPerProjectUserSettings.ini").write_text(
        "[/Script/WWModTools.WWModToolsSettings]\nLauncher=Custom\n"
        f'CustomModsFolder=(Path="{build.as_posix()}/Output")\n',
        encoding="utf-8",
    )
    (build / "AssetRegistry.bin").write_bytes(patch35_file(project, "AssetRegistry.bin"))
    data = json.loads(gzip.decompress(patch35_file(project, SCHEMA)))
    expose_pins(data["objects"])
    schema = build / SCHEMA
    schema.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(schema, "wt", encoding="utf-8", compresslevel=1) as output:
        json.dump(data, output, separators=(",", ":"))
    print(f"Prepared 0.7.216.0 editor project in {build}")


if __name__ == "__main__":
    prepare(Path(sys.argv[1]).resolve())
