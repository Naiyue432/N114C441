import unreal, traceback
PROJ = 'C:/D/GAME/gameN114c441'; LOG = []
tools = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SDL = unreal.SubobjectDataBlueprintFunctionLibrary
def imp(path, name):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', path); t.set_editor_property('destination_path', '/Game/Art/V2'); t.set_editor_property('destination_name', name)
    t.set_editor_property('automated', True); t.set_editor_property('replace_existing', True); t.set_editor_property('save', False)
    tools.import_asset_tasks([t]); tex = unreal.load_asset('/Game/Art/V2/' + name)
    tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    EAL.save_loaded_asset(tex)
try:
    imp(PROJ + '/pic/art4/label_wiseman.png', 'T_LabelWiseMan')
    imp(PROJ + '/pic/art4/coin_box.png', 'T_CoinBox')
    bp = unreal.load_asset('/Game/Side/BP_NPC')
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = SDL.get_data(h)
        if str(SDL.get_variable_name(d)) == 'LabelArt':
            c = SDL.get_object(d); l = c.get_editor_property('relative_location')
            c.set_editor_property('relative_location', unreal.Vector(l.x, 70.0, l.z))  # in front of everything so nothing covers it
            LOG.append('label moved ' + str(l))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp); EAL.save_loaded_asset(bp)
    LOG.append('V5_DONE')
except Exception:
    LOG.append(traceback.format_exc())
open(PROJ + '/Saved/claude_log.txt', 'w').write('\n'.join(LOG))
