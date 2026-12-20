import unreal, traceback
out = []
try:
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    names = ['S_Attack', 'S_Button', 'S_Buy', 'S_Cannon', 'S_Fail', 'S_Hurt', 'S_Jump', 'S_NextLevel', 'S_GateOpen', 'S_StartPlay', 'M_Playing', 'M_Title']
    for n in names:
        t = unreal.AssetImportTask()
        t.set_editor_property('filename', 'C:/D/GAME/gameN114c441/music/wav/' + n + '.wav')
        t.set_editor_property('destination_path', '/Game/Audio'); t.set_editor_property('destination_name', n)
        t.set_editor_property('automated', True); t.set_editor_property('replace_existing', True); t.set_editor_property('save', False)
        tools.import_asset_tasks([t])
        s = unreal.load_asset('/Game/Audio/' + n)
        if n.startswith('M_'): s.set_editor_property('looping', True)
        unreal.EditorAssetLibrary.save_loaded_asset(s)
        out.append(n + ' ' + str(s is not None))
except Exception:
    out.append(traceback.format_exc())
open('C:/D/GAME/gameN114c441/Saved/claude_log.txt', 'w').write('\n'.join(out))
