import unreal
t = unreal.AssetImportTask()
t.set_editor_property('filename', 'C:/D/GAME/gameN114c441/music/coin_sound.wav')
t.set_editor_property('destination_path', '/Game/Audio'); t.set_editor_property('destination_name', 'S_Coin')
t.set_editor_property('automated', True); t.set_editor_property('replace_existing', True); t.set_editor_property('save', True)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
ok = unreal.EditorAssetLibrary.does_asset_exist('/Game/Audio/S_Coin')
open('C:/D/GAME/gameN114c441/Saved/claude_log.txt', 'w').write('sfx ' + str(ok))
