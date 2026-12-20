import unreal, traceback, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, claude_util as cu; importlib.reload(cu)
PROJ = 'C:/D/GAME/gameN114c441'; LOG = []
def log(s): LOG.append(str(s))
tools = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SDL = unreal.SubobjectDataBlueprintFunctionLibrary
L = unreal.load_asset; DEST = '/Game/Art/V2'
TRANS = L('/Paper2D/TranslucentUnlitSpriteMaterial')
def imp(path, name):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', path); t.set_editor_property('destination_path', DEST); t.set_editor_property('destination_name', name)
    t.set_editor_property('automated', True); t.set_editor_property('replace_existing', True); t.set_editor_property('save', False)
    tools.import_asset_tasks([t]); tex = L(DEST + '/' + name)
    tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    tex.set_editor_property('never_stream', True)
    EAL.save_loaded_asset(tex); return tex
def sprite(tex, name, ppu):
    full = DEST + '/' + name
    if EAL.does_asset_exist(full): EAL.delete_asset(full)
    sp = tools.create_asset(name, DEST, unreal.PaperSprite, unreal.PaperSpriteFactory())
    sp.set_editor_property('source_texture', tex); sp.set_editor_property('pixels_per_unreal_unit', ppu)
    sp.set_editor_property('sprite_collision_domain', unreal.SpriteCollisionMode.NONE)
    EAL.save_loaded_asset(sp); return sp
def handles(bp):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = SDL.get_data(h); out[str(SDL.get_variable_name(d))] = (h, SDL.get_object(d))
    return out
def add_bubbles(bp, prefix, sprites, loc):
    hs = handles(bp)
    root = [h for n, (h, o) in hs.items() if isinstance(o, unreal.SceneComponent)][0]
    for i, sp in enumerate(sprites):
        n = f'Bubble{i}'
        if n not in hs:
            params = unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.PaperSpriteComponent, blueprint_context=bp)
            h, fail = sds.add_new_subobject(params)
            sds.rename_subobject(h, n)
            hs = handles(bp)
        c = hs[n][1]
        c.set_editor_property('source_sprite', sp)
        c.set_editor_property('relative_location', loc)
        c.set_material(0, TRANS)
        c.set_editor_property('visible', False)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp); EAL.save_loaded_asset(bp)
try:
    P = PROJ + '/pic/art4/'
    imp(P + 'label_wiseman.png', 'T_LabelWiseMan')
    imp(PROJ + '/pic/art3/help_panel.png', 'T_HelpPanel')
    es = [sprite(imp(P + f'bubble_e{i}.png', f'T_BubbleE{i}'), f'SPR_BubbleE{i}', 2.6) for i in range(7)]
    ds = [sprite(imp(P + f'bubble_d{i}.png', f'T_BubbleD{i}'), f'SPR_BubbleD{i}', 2.6) for i in range(9)]
    log('art ok')
    add_bubbles(L('/Game/Side/BP_Enemy'), 'Bubble', es, unreal.Vector(0, 60, 125))
    log('enemy bubbles ok')
    db = cu.make_bp('/Game/Side', 'BP_DefeatBubble', unreal.Actor)
    hs = handles(db)
    if 'Root' not in hs:
        params = unreal.AddNewSubobjectParams(parent_handle=list(hs.values())[0][0], new_class=unreal.SceneComponent, blueprint_context=db)
    add_bubbles(db, 'Bubble', ds, unreal.Vector(0, 60, 0))
    cdo = unreal.get_default_object(db.generated_class())
    cdo.set_editor_property('initial_life_span', 1.5)
    unreal.BlueprintEditorLibrary.compile_blueprint(db); EAL.save_loaded_asset(db)
    log('defeat bubble ok')
    # nicer jump: short tap = small hop, hold = higher (max ~290), snappier fall
    pl = L('/Game/Side/BP_Player'); hs = handles(pl)
    mv = hs['CharacterMovement'][1]
    mv.set_editor_property('jump_z_velocity', 850.0); mv.set_editor_property('gravity_scale', 2.4)
    mv.set_editor_property('air_control', 0.9)
    pc = unreal.get_default_object(pl.generated_class()); pc.set_editor_property('jump_max_hold_time', 0.16)
    unreal.BlueprintEditorLibrary.compile_blueprint(pl); EAL.save_loaded_asset(pl)
    log('jump ok ' + str(mv.get_editor_property('jump_z_velocity')) + ' ' + str(pc.get_editor_property('jump_max_hold_time')))
    log('V4_DONE')
except Exception:
    log('ERROR ' + traceback.format_exc())
open(PROJ + '/Saved/claude_log.txt', 'w', encoding='utf-8').write('\n'.join(LOG))
