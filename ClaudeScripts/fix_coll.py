import unreal, traceback
PROJ='C:/D/GAME/gameN114c441'
LOG=[]
def log(s): LOG.append(str(s)); unreal.log_warning('CLAUDE '+str(s))
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
SDL = unreal.SubobjectDataBlueprintFunctionLibrary
def comps(bp):
    out={}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d=SDL.get_data(h); out[str(SDL.get_variable_name(d))]=SDL.get_object(d)
    return out
spec = {
 'BP_Player': {'Shield':'NoCollision'},
 'BP_Enemy': {'Trigger':'OverlapAllDynamic','Mesh':'NoCollision'},
 'BP_Cannon': {'Mesh':'BlockAll'},
 'BP_Cannonball': {'Trigger':'OverlapAllDynamic','Mesh':'NoCollision'},
 'BP_Exit': {'Trigger':'OverlapAllDynamic','Mesh':'NoCollision'},
 'BP_Coin': {'Trigger':'OverlapAllDynamic','Sprite':'NoCollision'},
 'BP_NPC': {'Trigger':'OverlapAllDynamic','Body':'NoCollision'},
}
try:
    for name, cs in spec.items():
        bp = unreal.load_asset('/Game/Side/'+name)
        c = comps(bp)
        for cn, prof in cs.items():
            o = c.get(cn)
            if o is None: log('missing '+name+'.'+cn); continue
            o.set_collision_profile_name(prof)
            if prof=='OverlapAllDynamic': o.set_editor_property('generate_overlap_events', True)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        log(name+' '+str(list(c.keys())))
    bp = unreal.load_asset('/Game/Side/BP_Player'); c = comps(bp)
    cap = c['CapsuleComponent']; cap.set_editor_property('capsule_half_height', 70.0); cap.set_editor_property('capsule_radius', 30.0)
    mv = c['CharacterMovement']
    for k, v in dict(gravity_scale=2.5, jump_z_velocity=1050.0, air_control=0.85, max_walk_speed=550.0,
             braking_deceleration_walking=2500.0, orient_rotation_to_movement=False,
             constrain_to_plane=True, plane_constraint_normal=unreal.Vector(0, 1, 0), snap_to_plane_at_start=True).items():
        try: mv.set_editor_property(k, v)
        except Exception as e: log('mv '+k+' '+str(e))
    arm = c['CameraArm']
    log('arm parent ' + str(arm.get_attach_parent().get_name() if arm.get_attach_parent() else None))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_directory('/Game/Side', only_if_is_dirty=False, recursive=True)
    log('FIX_DONE')
except Exception:
    log('ERROR '+traceback.format_exc())
open(PROJ+'/Saved/claude_log.txt','w',encoding='utf-8').write('\n'.join(LOG))
