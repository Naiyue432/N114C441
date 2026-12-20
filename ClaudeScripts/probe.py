import unreal
out = []
bel = unreal.BlueprintEditorLibrary
out.append("BEL: " + ",".join([n for n in dir(bel) if not n.startswith('_')]))
out.append("SDS: " + str(hasattr(unreal, 'SubobjectDataSubsystem')))
if hasattr(unreal, 'SubobjectDataBlueprintFunctionLibrary'):
    out.append("SDBFL: " + ",".join([n for n in dir(unreal.SubobjectDataBlueprintFunctionLibrary) if not n.startswith('_')]))
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
out.append("SDS methods: " + ",".join([n for n in dir(sds) if not n.startswith('_') and not n.startswith('get_editor') ]))
# template assets
ar = unreal.AssetRegistryHelpers.get_asset_registry()
assets = ar.get_assets_by_path('/Game', recursive=True)
names = sorted(set(str(a.package_name) for a in assets))
out.append("ASSETS: " + " | ".join([n for n in names if 'ThirdPerson' in n or 'Input' in n or 'Character' in n][:60]))
try:
    import ctypes
    out.append("ctypes ok")
except Exception as e:
    out.append("ctypes fail " + str(e))
with open(unreal.Paths.project_saved_dir() + "claude_probe.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(out))
unreal.log_warning("CLAUDE_PROBE_DONE")
