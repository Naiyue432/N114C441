import unreal, traceback
PROJ = 'C:/D/GAME/gameN114c441'
LOG = []
def log(s): LOG.append(str(s)); unreal.log_warning('CLAUDE ' + str(s))
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
SDL = unreal.SubobjectDataBlueprintFunctionLibrary
L = unreal.load_asset
A = lambda n: L('/Game/Art/V2/' + n)
def comps(bp):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = SDL.get_data(h); out[str(SDL.get_variable_name(d))] = (h, SDL.get_object(d))
    return out
def add(bp, cls, name, parent_name=None):
    c = comps(bp)
    if name in c: return c[name][1]
    parent = c[parent_name][0] if parent_name else sds.k2_gather_subobject_data_for_blueprint(bp)[0]
    p = unreal.AddNewSubobjectParams(parent_handle=parent, new_class=cls, blueprint_context=bp)
    h, fail = sds.add_new_subobject(p); sds.rename_subobject(h, unreal.Text(name))
    return SDL.get_object(SDL.get_data(h))
def sprite_comp(bp, name, spr, loc=(0, 0, 0), parent=None, visible=True, rot=None, scale=None):
    s = add(bp, unreal.PaperSpriteComponent, name, parent)
    s.set_editor_property('source_sprite', spr)
    s.set_collision_profile_name('NoCollision')
    s.set_editor_property('relative_location', unreal.Vector(*loc))
    if rot: s.set_editor_property('relative_rotation', rot)
    if scale: s.set_editor_property('relative_scale3d', unreal.Vector(*scale))
    s.set_editor_property('visible', visible)
    return s
def hide(bp, name):
    c = comps(bp)
    if name in c: c[name][1].set_editor_property('visible', False)
def done(bp):
    unreal.BlueprintEditorLibrary.compile_blueprint(bp); unreal.EditorAssetLibrary.save_loaded_asset(bp)
try:
    en = L('/Game/Side/BP_Enemy'); hide(en, 'Mesh')
    sprite_comp(en, 'Art', A('SPR_Enemy'), (0, 0, 0))
    comps(en)['Trigger'][1].set_editor_property('box_extent', unreal.Vector(50, 40, 45)); done(en); log('enemy')

    cn = L('/Game/Side/BP_Cannon'); hide(cn, 'Mesh')
    sprite_comp(cn, 'Art', A('SPR_Cannon'), (0, 0, 8)); done(cn); log('cannon')

    npc = L('/Game/Side/BP_NPC'); hide(npc, 'Body'); hide(npc, 'Label')
    sprite_comp(npc, 'Portrait', A('SPR_WiseMan'), (0, 0, 10))
    sprite_comp(npc, 'LabelArt', A('SPR_LabelWiseMan'), (0, 0, 165)); done(npc); log('npc')

    ex = L('/Game/Side/BP_Exit'); hide(ex, 'Mesh')
    sprite_comp(ex, 'GateClosed', A('SPR_GateClose'), (0, 0, 88))
    sprite_comp(ex, 'GateOpen', A('SPR_GateOpen'), (0, 0, 88), visible=False); done(ex); log('exit')

    pl = L('/Game/Side/BP_Player')
    sprite_comp(pl, 'SwordFX', A('SPR_Sword'), (55, 0, 5), parent='Sprite', visible=False,
                rot=unreal.Rotator(roll=0, pitch=-65, yaw=0))
    mv = comps(pl)['CharacterMovement'][1]; mv.set_editor_property('jump_z_velocity', 1200.0)
    done(pl); log('player')
    log('V2_DONE')
except Exception:
    log('ERROR ' + traceback.format_exc())
open(PROJ + '/Saved/claude_log.txt', 'w', encoding='utf-8').write('\n'.join(LOG))
