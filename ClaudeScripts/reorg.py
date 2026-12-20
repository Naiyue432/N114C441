import sys, os, unreal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, bp_paths; importlib.reload(bp_paths)
EAL = unreal.EditorAssetLibrary
log = []
aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
for f, bps in bp_paths.FOLDERS.items():
    EAL.make_directory('/Game/Side/' + f)
    for bp in bps:
        src = '/Game/Side/' + bp
        if not EAL.does_asset_exist(src):
            log.append('skip ' + bp); continue
        a = unreal.load_asset(src)
        try: aes.close_all_editors_for_asset(a)
        except Exception as e: log.append('close ' + str(e))
        ok = EAL.rename_asset(src, f'/Game/Side/{f}/{bp}')
        log.append(f'{bp} -> {f} {ok}')
if EAL.does_asset_exist('/Game/Side/BP_PasteTest'):
    log.append('del PasteTest ' + str(EAL.delete_asset('/Game/Side/BP_PasteTest')))
# fix redirectors (keep GameMode / GameInstance ones: project settings still name the old path this session)
ar = unreal.AssetRegistryHelpers.get_asset_registry()
reds = []
for d in ar.get_assets_by_path('/Game/Side', recursive=False):
    if str(d.asset_class_path.asset_name) == 'ObjectRedirector' and str(d.asset_name) not in ('BP_SideGM', 'BP_GI'):
        reds.append(unreal.load_asset(str(d.package_name)))
log.append('redirectors %d' % len(reds))
if reds:
    unreal.AssetToolsHelpers.get_asset_tools().fixup_referencers(reds)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
open('C:/D/GAME/gameN114c441/Saved/claude_log.txt', 'w').write('\n'.join(log))
unreal.log_warning('CLAUDE_REORG_DONE')
