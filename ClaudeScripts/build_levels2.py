import unreal, traceback
PROJ = 'C:/D/GAME/gameN114c441'
LOG = []
def log(s): LOG.append(str(s)); unreal.log_warning('CLAUDE ' + str(s))
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
L = unreal.load_asset
A = lambda n: L('/Game/Art/V2/' + n)
cube = L('/Engine/BasicShapes/Cube.Cube')
MI = lambda n: L('/Game/Side/Materials/MI_' + n)
BPC = lambda n: L('/Game/Side/' + n).generated_class()
GM = BPC('BP_SideGM')
V = unreal.Vector
def R(yaw=0.0): return unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)
def spawn(cls, loc, rot=None): return EAS.spawn_actor_from_class(cls, loc, rot or R())

def sprite_actor(spr, loc, scale, label, collide=False, color=None):
    a = spawn(unreal.PaperSpriteActor, loc)
    rc = a.render_component
    rc.set_editor_property('source_sprite', spr)
    if color: rc.set_editor_property('sprite_color', unreal.LinearColor(*color))
    rc.set_mobility(unreal.ComponentMobility.STATIC)
    if collide:
        rc.set_collision_profile_name('BlockAll')
    else:
        rc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    a.set_actor_scale3d(V(*scale))
    a.set_actor_label(label)
    return a

def ground(x0, x1, top=0.0):
    # front.png cloud strip with a sprite collision box: the player walks on top of it
    sprite_actor(A('SPR_Ground'), V((x0 + x1) / 2, 0, top - 469 / 2), ((x1 - x0) / 2172.0, 1, 1), f'Ground_{int(x0)}', True, (0.92, 0.72, 0.9, 1))

def platform(x, w, top):
    sprite_actor(A('SPR_Platform'), V(x, 0, top - 89 * 0.8 / 2), (w / 600.0, 1, 0.8), f'Platform_{int(x)}', True, (0.85, 0.6, 0.95, 1))

def wall(x):
    a = spawn(unreal.StaticMeshActor, V(x, 0, 1000))
    a.static_mesh_component.set_static_mesh(cube)
    a.set_actor_scale3d(V(1, 3, 30)); a.set_actor_hidden_in_game(True); a.set_actor_label('Wall')

def backgrounds(x_from, x_to):
    # solid backdrop so the camera never sees black
    a = spawn(unreal.StaticMeshActor, V((x_from + x_to) / 2, -4000, 0))
    a.static_mesh_component.set_static_mesh(cube); a.static_mesh_component.set_material(0, MI('Ground'))
    a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    a.set_actor_scale3d(V((x_to - x_from + 30000) / 100, 1, 300)); a.set_actor_label('Backdrop')
    x = x_from
    while x < x_to + 7000:
        sprite_actor(L('/Game/Art/Misc/SPR_BG_Far'), V(x, -2500, 300), (3.5, 3.5, 3.5), 'BG_Far')
        x += 2008 * 2 * 3.5 - 50
    x = x_from
    while x < x_to + 2600:
        sprite_actor(L('/Game/Art/Misc/SPR_BG_Mid'), V(x, -700, 230), (1.2, 1.2, 1.2), 'BG_Mid')
        x += 2172 * 1.2 - 10

def coin(x, z): spawn(BPC('BP_Coin'), V(x, 0, z))

def npc(x, typ, portrait, label):
    a = spawn(BPC('BP_NPC'), V(x, 0, 80))
    a.set_editor_property('NPCType', typ)
    for c in a.get_components_by_class(unreal.PaperSpriteComponent):
        if c.get_name() == 'Portrait': c.set_editor_property('source_sprite', A(portrait))
        if c.get_name() == 'LabelArt': c.set_editor_property('source_sprite', A(label))
    return a

def cannon(x, iv):
    c = spawn(BPC('BP_Cannon'), V(x, 0, 60), R(180)); c.set_editor_property('Interval', iv)

def enemy(x, rng=170.0):
    e = spawn(BPC('BP_Enemy'), V(x, 0, 45)); e.set_editor_property('Range', rng)

def new_level(path):
    if EAL.does_asset_exist(path): EAL.delete_asset(path)
    LES.new_level(path)
    unreal.EditorLevelLibrary.get_editor_world().get_world_settings().set_editor_property('default_game_mode', GM)

try:
    # ================= TITLE =================
    new_level('/Game/Side/Maps/L_Menu')
    ground(-2500, 2500)
    spawn(unreal.PlayerStart, V(0, 0, 120))
    backgrounds(-3000, 3000)
    LES.save_current_level(); log('menu ok')

    # ================= LEVEL 1 (long) =================
    new_level('/Game/Side/Maps/L_Level1')
    spawn(unreal.PlayerStart, V(0, 0, 120))
    for x0, x1 in [(-400, 1400), (1650, 3000), (3250, 4600), (4900, 6300), (6550, 8000), (8250, 9800), (10050, 11600)]:
        ground(x0, x1)
    plats = [(700, 300, 245), (1525, 200, 130), (2200, 300, 245), (2550, 250, 490), (3800, 300, 245), (4200, 250, 490),
             (4750, 200, 130), (5600, 300, 245), (6000, 300, 245), (6425, 200, 130), (7200, 300, 245), (7600, 250, 490),
             (8125, 200, 130), (9000, 300, 245), (9400, 250, 490), (10600, 300, 245)]
    for x, w, z in plats:
        platform(x, w, z)
        coin(x - 60, z + 75); coin(x + 60, z + 75)
    for x in [300, 450, 1100, 1900, 2750, 3500, 4400, 5200, 5400, 6800, 7000, 8600, 8800, 9600, 10300, 10900, 11050]:
        coin(x, 70)
    for x, iv in [(2900, 3.0), (4500, 2.6), (6200, 2.4), (7900, 2.2), (9700, 2.0)]:
        cannon(x, iv)
    wall(-450); wall(11650)
    npc(11300, 1, 'SPR_WiseMan', 'SPR_LabelWiseMan')
    backgrounds(-1500, 12500)
    LES.save_current_level(); log('level1 ok')

    # ================= LEVEL 2 =================
    new_level('/Game/Side/Maps/L_Level2')
    spawn(unreal.PlayerStart, V(-100, 0, 120))
    for x0, x1 in [(-400, 1800), (2050, 4200), (4450, 6400)]:
        ground(x0, x1)
    for x, w, z in [(1100, 300, 245), (1925, 200, 130), (2900, 300, 245), (3500, 250, 490), (4325, 200, 130), (5000, 300, 245), (5600, 250, 490)]:
        platform(x, w, z)
        coin(x, z + 75)
    for x in [-300, 850, 2600, 3300, 4700, 5300]:
        coin(x, 70)
    wall(-450); wall(6450)
    npc(250, 7, 'SPR_Guide', 'SPR_LabelGuide')
    npc(650, 2, 'SPR_Merchant', 'SPR_LabelMerchant')
    for x in [1000, 1500, 2400, 3000, 3700, 4800, 5500]:
        enemy(x)
    ex = spawn(BPC('BP_Exit'), V(6150, 0, 70)); ex.set_editor_property('Required', 7)
    backgrounds(-1500, 7000)
    LES.save_current_level(); log('level2 ok')

    LES.load_level('/Game/Side/Maps/L_Menu')
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log('LEVELS2_DONE')
except Exception:
    log('ERROR ' + traceback.format_exc())
open(PROJ + '/Saved/claude_log.txt', 'w', encoding='utf-8').write('\n'.join(LOG))
