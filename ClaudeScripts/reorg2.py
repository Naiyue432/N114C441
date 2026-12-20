import sys, os, unreal, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, bp_paths; importlib.reload(bp_paths)
EAL = unreal.EditorAssetLibrary
LOG = 'C:/D/GAME/gameN114c441/Saved/claude_log.txt'
def w(s):
    open(LOG, 'a', encoding='utf-8').write(s + '\n')
open(LOG, 'w').write('start\n')
try:
    for f, bps in bp_paths.FOLDERS.items():
        for bp in bps:
            src = '/Game/Side/' + bp
            w(f'{bp} old={EAL.does_asset_exist(src)} new={EAL.does_asset_exist(bp_paths.path(bp))}')
    for bp in ('BP_SideGM', 'BP_GI'):
        src = '/Game/Side/' + bp
        d = unreal.EditorAssetLibrary.find_asset_data(src)
        w(f'{bp} class={d.asset_class_path.asset_name}')
        if str(d.asset_class_path.asset_name) != 'ObjectRedirector':
            w(f'rename {bp} {EAL.rename_asset(src, bp_paths.path(bp))}')
    w('PasteTest ' + str(EAL.does_asset_exist('/Game/Side/BP_PasteTest')))
    if EAL.does_asset_exist('/Game/Side/BP_PasteTest'):
        w('del ' + str(EAL.delete_asset('/Game/Side/BP_PasteTest')))
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for d in ar.get_assets_by_path('/Game/Side', recursive=False):
        w(f'root: {d.asset_name} {d.asset_class_path.asset_name}')
except Exception:
    w(traceback.format_exc())
w('end')
