import unreal, traceback
PROJ = 'C:/D/GAME/gameN114c441'
LOG = []
def log(s):
    LOG.append(str(s)); unreal.log_warning('CLAUDE ' + str(s))
EAL = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
MEL = unreal.MaterialEditingLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
SDL = unreal.SubobjectDataBlueprintFunctionLibrary
G = '/Game/Side'

def make_bp(name, parent, path=G):
    full = path + '/' + name
    if EAL.does_asset_exist(full):
        return unreal.load_asset(full)
    f = unreal.BlueprintFactory(); f.set_editor_property('parent_class', parent)
    return tools.create_asset(name, path, None, f)

def handles(bp):
    return sds.k2_gather_subobject_data_for_blueprint(bp)

def find(bp, name):
    for h in handles(bp):
        d = SDL.get_data(h)
        if str(SDL.get_variable_name(d)) == name:
            return h, SDL.get_object(d)
    return None, None

def root(bp):
    return handles(bp)[0]

def add_comp(bp, cls, name, parent=None):
    h, o = find(bp, name)
    if h is not None:
        return o
    p = unreal.AddNewSubobjectParams(parent_handle=parent or root(bp), new_class=cls, blueprint_context=bp)
    h, fail = sds.add_new_subobject(p)
    sds.rename_subobject(h, unreal.Text(name))
    return SDL.get_object(SDL.get_data(h))

def cdo(bp):
    return unreal.get_default_object(bp.generated_class())

def setp(o, **kw):
    for k, v in kw.items():
        try:
            o.set_editor_property(k, v)
        except Exception as e:
            log(f'set {k} failed on {o.get_name()}: {e}')

try:
    # ---------- unlit color material + instances ----------
    mpath = '/Game/Side/Materials'
    if not EAL.does_asset_exist(mpath + '/M_Color'):
        m = tools.create_asset('M_Color', mpath, unreal.Material, unreal.MaterialFactoryNew())
        m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
        e = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -300, 0)
        e.set_editor_property('parameter_name', 'Color')
        e.set_editor_property('default_value', unreal.LinearColor(1, 0.5, 0.8, 1))
        MEL.connect_material_property(e, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        MEL.recompile_material(m)
    base = unreal.load_asset(mpath + '/M_Color')
    colors = {
        'Ground': (0.98, 0.72, 0.85), 'Platform': (0.75, 0.6, 0.95), 'Enemy': (0.9, 0.15, 0.25),
        'Cannon': (0.25, 0.22, 0.3), 'Ball': (0.1, 0.1, 0.1), 'Exit': (0.4, 0.95, 0.6),
        'Guide': (0.4, 0.7, 1.0), 'Merchant': (1.0, 0.8, 0.3), 'Wall': (0.55, 0.45, 0.6),
    }
    for n, c in colors.items():
        full = mpath + '/MI_' + n
        if not EAL.does_asset_exist(full):
            f = unreal.MaterialInstanceConstantFactoryNew()
            mi = tools.create_asset('MI_' + n, mpath, unreal.MaterialInstanceConstant, f)
            mi.set_editor_property('parent', base)
        mi = unreal.load_asset(full)
        MEL.set_material_instance_vector_parameter_value(mi, 'Color', unreal.LinearColor(c[0], c[1], c[2], 1))
    if not EAL.does_asset_exist(mpath + '/M_Shield'):
        m = tools.create_asset('M_Shield', mpath, unreal.Material, unreal.MaterialFactoryNew())
        m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
        m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
        e = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 0)
        e.set_editor_property('constant', unreal.LinearColor(0.45, 0.8, 1.0, 1))
        MEL.connect_material_property(e, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        o = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 200)
        o.set_editor_property('r', 0.3)
        MEL.connect_material_property(o, '', unreal.MaterialProperty.MP_OPACITY)
        MEL.recompile_material(m)
    log('materials ok')

    cube = unreal.load_asset('/Engine/BasicShapes/Cube.Cube')
    sphere = unreal.load_asset('/Engine/BasicShapes/Sphere.Sphere')
    cyl = unreal.load_asset('/Engine/BasicShapes/Cylinder.Cylinder')
    MI = lambda n: unreal.load_asset(mpath + '/MI_' + n)

    # ---------- game instance ----------
    gi = make_bp('BP_GI', unreal.GameInstance)

    # ---------- player ----------
    pl = make_bp('BP_Player', unreal.PaperCharacter)
    h, cap = find(pl, 'CollisionCylinder')
    if cap: setp(cap, capsule_half_height=70.0, capsule_radius=30.0)
    h, spr = find(pl, 'Sprite')
    if spr:
        setp(spr, source_flipbook=unreal.load_asset('/Game/Art/Player/FB_Idle'))
        spr.set_editor_property('relative_location', unreal.Vector(0, 0, 5))
    h, mv = find(pl, 'CharMoveComp')
    if mv:
        setp(mv, gravity_scale=2.5, jump_z_velocity=1050.0, air_control=0.85, max_walk_speed=550.0,
             braking_deceleration_walking=2500.0, orient_rotation_to_movement=False,
             constrain_to_plane=True, plane_constraint_normal=unreal.Vector(0, 1, 0), snap_to_plane_at_start=True)
    arm = add_comp(pl, unreal.SpringArmComponent, 'CameraArm', h if False else None)
    setp(arm, target_arm_length=1500.0, do_collision_test=False, enable_camera_lag=True, camera_lag_speed=6.0,
         absolute_rotation=True, socket_offset=unreal.Vector(0, 0, 150))
    arm.set_editor_property('relative_rotation', unreal.Rotator(0, -10, -90) if False else unreal.Rotator(roll=0, pitch=-8, yaw=-90))
    ah, _ = find(pl, 'CameraArm')
    camc = add_comp(pl, unreal.CameraComponent, 'Camera', ah)
    setp(camc, field_of_view=60.0)
    sh = add_comp(pl, unreal.StaticMeshComponent, 'Shield')
    setp(sh, static_mesh=unreal.load_asset('/Engine/BasicShapes/Sphere.Sphere'), collision_profile_name='NoCollision', cast_shadow=False, visible=False)
    sh.set_editor_property('relative_scale3d', unreal.Vector(1.9, 0.2, 1.9))
    sh.set_material(0, unreal.load_asset(mpath + '/M_Shield'))
    pc = cdo(pl)
    setp(pc, use_controller_rotation_yaw=False, use_controller_rotation_pitch=False, use_controller_rotation_roll=False, jump_max_hold_time=0.2)
    log('player ok')

    # ---------- simple actors ----------
    def mesh_actor(name, mesh, mi, scale, coll_cls=None, coll_name='Trigger', extent=None, radius=None):
        bp = make_bp(name, unreal.Actor)
        if coll_cls:
            c = add_comp(bp, coll_cls, coll_name)
            if extent: setp(c, box_extent=extent)
            if radius: setp(c, sphere_radius=radius)
            setp(c, collision_profile_name='OverlapAllDynamic', generate_overlap_events=True)
        m = add_comp(bp, unreal.StaticMeshComponent, 'Mesh')
        setp(m, static_mesh=mesh)
        m.set_editor_property('relative_scale3d', scale)
        m.set_material(0, MI(mi))
        setp(m, collision_profile_name='NoCollision', cast_shadow=False)
        return bp

    en = mesh_actor('BP_Enemy', cube, 'Enemy', unreal.Vector(0.7, 0.7, 0.9), unreal.BoxComponent, extent=unreal.Vector(38, 38, 48))
    cn = mesh_actor('BP_Cannon', cyl, 'Cannon', unreal.Vector(0.9, 0.9, 1.4))
    h, m = find(cn, 'Mesh'); m.set_editor_property('relative_rotation', unreal.Rotator(roll=0, pitch=90, yaw=0))
    ball = mesh_actor('BP_Cannonball', sphere, 'Ball', unreal.Vector(0.45, 0.45, 0.45), unreal.SphereComponent, radius=24.0)
    pm = add_comp(ball, unreal.ProjectileMovementComponent, 'Projectile')
    setp(pm, initial_speed=500.0, max_speed=500.0, projectile_gravity_scale=0.0)
    setp(cdo(ball), initial_life_span=8.0)
    ex = mesh_actor('BP_Exit', cube, 'Exit', unreal.Vector(0.6, 0.6, 2.2), unreal.BoxComponent, extent=unreal.Vector(40, 60, 110))
    h, m = find(ex, 'Mesh'); m.set_editor_property('relative_location', unreal.Vector(0, 0, 40))

    coin = make_bp('BP_Coin', unreal.Actor)
    c = add_comp(coin, unreal.SphereComponent, 'Trigger'); setp(c, sphere_radius=35.0, collision_profile_name='OverlapAllDynamic', generate_overlap_events=True)
    s = add_comp(coin, unreal.PaperSpriteComponent, 'Sprite'); setp(s, source_sprite=unreal.load_asset('/Game/Art/Misc/SPR_Coin'), collision_profile_name='NoCollision')
    rot = add_comp(coin, unreal.RotatingMovementComponent, 'Spin'); setp(rot, rotation_rate=unreal.Rotator(roll=0, pitch=0, yaw=180))

    npc = make_bp('BP_NPC', unreal.Actor)
    c = add_comp(npc, unreal.BoxComponent, 'Trigger'); setp(c, box_extent=unreal.Vector(160, 100, 120), collision_profile_name='OverlapAllDynamic', generate_overlap_events=True)
    f = add_comp(npc, unreal.PaperFlipbookComponent, 'Body'); setp(f, source_flipbook=unreal.load_asset('/Game/Art/Player/FB_Idle'), collision_profile_name='NoCollision')
    f.set_editor_property('relative_scale3d', unreal.Vector(-1, 1, 1))
    t = add_comp(npc, unreal.TextRenderComponent, 'Label')
    setp(t, text=unreal.Text('按 E 對話'), horizontal_alignment=unreal.HorizTextAligment.EHTA_CENTER, world_size=36.0, text_render_color=unreal.Color(255, 80, 160, 255))
    t.set_editor_property('relative_location', unreal.Vector(0, 10, 110))
    t.set_editor_property('relative_rotation', unreal.Rotator(roll=0, pitch=0, yaw=90))

    hud = make_bp('BP_GameHUD', unreal.HUD)
    gm = make_bp('BP_SideGM', unreal.GameModeBase)
    for bp in [gi, pl, en, cn, ball, ex, coin, npc, hud, gm]:
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    setp(cdo(gm), default_pawn_class=pl.generated_class(), hud_class=hud.generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(gm)

    # project settings: game instance + default game mode
    gms = unreal.get_default_object(unreal.GameMapsSettings)
    setp(gms, game_instance_class=unreal.SoftClassPath(gi.generated_class().get_path_name()))
    try:
        gms.save_config()
    except Exception as e:
        log('save_config fail ' + str(e))
    EAL.save_directory(G, only_if_is_dirty=False, recursive=True)
    log('SETUP_DONE')
except Exception:
    log('ERROR ' + traceback.format_exc())
with open(PROJ + '/Saved/claude_log.txt', 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LOG))
