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
    EAL.save_loaded_asset(tex); return tex
try:
    tex = imp(PROJ + '/pic/art4/label_wiseman.png', 'T_LabelWiseMan')
    imp(PROJ + '/pic/art3/help_panel.png', 'T_HelpPanel')
    # rebuild the sprite's shape from the new picture (the old shape was cutting the text)
    sp = unreal.load_asset('/Game/Art/V2/SPR_LabelWiseMan')
    sp.set_editor_property('source_texture', None)
    sp.set_editor_property('source_texture', tex)
    sp.set_editor_property('source_uv', unreal.Vector2D(0, 0))
    sp.set_editor_property('source_dimension', unreal.Vector2D(308, 208))
    EAL.save_loaded_asset(sp)
    LOG.append('sprite ' + str(sp.get_editor_property('source_dimension')))
    bp = unreal.load_asset('/Game/Side/BP_NPC')
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = SDL.get_data(h); n = str(SDL.get_variable_name(d))
        if n in ('LabelArt', 'Portrait'):
            c = SDL.get_object(d); l = c.get_editor_property('relative_location')
            c.set_editor_property('relative_location', unreal.Vector(l.x, -45.0, l.z - 25.0))  # same depth as the NPC, a bit lower
            LOG.append(n + ' ' + str(c.get_editor_property('relative_location')))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp); EAL.save_loaded_asset(bp)
    LOG.append('V6_DONE')
except Exception:
    LOG.append(traceback.format_exc())
open(PROJ + '/Saved/claude_log.txt', 'w').write('\n'.join(LOG))
