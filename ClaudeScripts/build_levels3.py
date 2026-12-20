import unreal, traceback
PROJ = 'C:/D/GAME/gameN114c441'
LOG = []
def log(s): LOG.append(str(s)); unreal.log_warning('CLAUDE ' + str(s))
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
L = unreal.load_asset
A = lambda n: L('/Game/Art/V2/' + n)
TRANS = L('/Paper2D/TranslucentUnlitSpriteMaterial')
cube = L('/Engine/BasicShapes/Cube.Cube')
MI = lambda n: L('/Game/Side/Materials/MI_' + n)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bp_paths
BPC = lambda n: L(bp_paths.path(n)).generated_class()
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

CAM_Z_REF = 0.0
def hidden_box(cx, cz, sx, sz, label):
    a = spawn(unreal.StaticMeshActor, V(cx, 0, cz))
    mc = a.static_mesh_component; mc.set_static_mesh(cube)
    mc.set_collision_profile_name('BlockAll'); mc.set_mobility(unreal.ComponentMobility.STATIC)
    a.set_actor_scale3d(V(sx / 100.0, 4, sz / 100.0)); a.set_actor_hidden_in_game(True); a.set_actor_label(label)
    return a

def tiled(spr, x0, x1, tile_w, y, zc, s, label, mat=None, overlap=4.0):
    # mirrored tiling: every second tile is flipped so the edges always match (no seams)
    n = max(1, int(round((x1 - x0) / (tile_w * s))))
    w = (x1 - x0) / n
    sx = w / tile_w
    for i in range(n):
        a = sprite_actor(spr, V(x0 + w * (i + 0.5), y, zc), (sx * (1 + overlap / w) * (-1 if i % 2 else 1), 1, s), label)
        if mat: a.render_component.set_material(0, mat)

def ground(x0, x1, top=0.0, ext_l=0.0, ext_r=0.0):
    # collision box (碰撞箱) the player walks on
    hidden_box((x0 + x1) / 2, top - 200, x1 - x0, 400, f'GroundBox_{int(x0)}')
    # front.png cloud strip drawn slightly in front of the player, a bit higher, so the clouds hug her feet
    tiled(A('SPR_Ground'), x0 - ext_l, x1 + ext_r, 2172.0, 40.0, top + 62 - 469 / 2, 1.0, f'Ground_{int(x0)}', overlap=0.0)

def platform(x, w, top):
    hidden_box(x, top - 20, w, 40, f'PlatBox_{int(x)}')
    vw = w * 1.2; s = vw / 707.0
    sprite_actor(A('SPR_CloudPlat'), V(x, 25.0, top + 22 - 177 * s / 2), (s, 1, s), f'Cloud_{int(x)}', color=(0.93, 0.74, 0.93, 1))

def wall(x):
    a = spawn(unreal.StaticMeshActor, V(x, 0, 1000))
    a.static_mesh_component.set_static_mesh(cube)
    a.set_actor_scale3d(V(1, 4, 40)); a.set_actor_hidden_in_game(True); a.set_actor_label('Wall')

def backgrounds(x_from, x_to):
    # sky colour far behind (never black)
    a = spawn(unreal.StaticMeshActor, V((x_from + x_to) / 2, -4500, 0))
    a.static_mesh_component.set_static_mesh(cube); a.static_mesh_component.set_material(0, MI('Ground'))
    a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    a.set_actor_scale3d(V((x_to - x_from + 30000) / 100, 1, 300)); a.set_actor_label('Backdrop')
    # back: farthest, moves slowest
    bs = 3.8; bw = 2008 * bs
    n = int((x_to - x_from + 6000) / bw) + 1
    tiled(A('SPR_Back'), x_from - 3000, x_from - 3000 + n * bw, 2008.0, -1800.0, -1150 + 783 * bs / 2, bs, 'BG_Back', overlap=0.0)
    # mid: candy trees, standing on the same ground line as the front clouds
    ms = 1.4; mw = 2172 * ms
    n = int((x_to - x_from + 4000) / mw) + 1
    tiled(A('SPR_Mid'), x_from - 2000, x_from - 2000 + n * mw, 2172.0, -600.0, -235 + 724 * ms / 2, ms, 'BG_Mid', mat=TRANS, overlap=0.0)

def coin(x, z): spawn(BPC('BP_Coin'), V(x, 0, z))

def npc(x, typ, portrait, label):
    a = spawn(BPC('BP_NPC'), V(x, 0, 80))
    a.set_editor_property('NPCType', typ)
    for c in a.get_components_by_class(unreal.PaperSpriteComponent):
        if c.get_name() == 'Portrait': c.set_sprite(A(portrait)); c.set_editor_property('source_sprite', A(portrait))
        if c.get_name() == 'LabelArt': c.set_sprite(A(label)); c.set_editor_property('source_sprite', A(label))
    return a

def cannon(x, iv):
    c = spawn(BPC('BP_Cannon'), V(x, 0, 60), R(180)); c.set_editor_property('Interval', iv)

def enemy(x, rng, speed, z=45.0):
    e = spawn(BPC('BP_Enemy'), V(x, 0, z)); e.set_editor_property('Range', rng); e.set_editor_property('Speed', speed)

def new_level(path):
    # never delete the map that is open: switch to another saved map first
    cur = unreal.EditorLevelLibrary.get_editor_world().get_path_name().split('.')[0]
    if cur == path:
        for other in ('/Game/Side/Maps/L_Level2', '/Game/Side/Maps/L_Level1', '/Game/Side/Maps/L_Menu'):
            if other != path and EAL.does_asset_exist(other):
                LES.load_level(other); break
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
    segs = [(-400, 1400), (1650, 3000), (3250, 4600), (4900, 6300), (6550, 8000), (8250, 9800), (10050, 11600)]
    for i, (x0, x1) in enumerate(segs):
        ground(x0, x1, ext_l=600 if i == 0 else 0, ext_r=600 if i == len(segs) - 1 else 0)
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
    segs = [(-400, 1800), (2050, 4200), (4450, 6400)]
    for i, (x0, x1) in enumerate(segs):
        ground(x0, x1, ext_l=600 if i == 0 else 0, ext_r=600 if i == len(segs) - 1 else 0)
    for x, w, z in [(1100, 300, 245), (1925, 200, 130), (2900, 300, 245), (3500, 250, 490), (4325, 200, 130), (5000, 300, 245), (5600, 250, 490)]:
        platform(x, w, z)
        coin(x, z + 75)
    for x in [-300, 850, 2600, 3300, 4700, 5300]:
        coin(x, 70)
    wall(-450); wall(6450)
    npc(250, 7, 'SPR_Guide', 'SPR_LabelGuide')
    npc(650, 2, 'SPR_Merchant', 'SPR_LabelMerchant')
    # 7 enemies: on the ground and on clouds, each with its own speed
    for x, rng, sp, z in [(1250, 220, 110, 45), (1100, 70, 70, 290), (2500, 250, 230, 45), (2900, 80, 90, 290),
                          (3500, 50, 60, 535), (3900, 200, 170, 45), (5300, 350, 280, 45)]:
        enemy(x, rng, sp, z)
    ex = spawn(BPC('BP_Exit'), V(6150, 0, 70)); ex.set_editor_property('Required', 7)
    backgrounds(-1500, 7000)
    LES.save_current_level(); log('level2 ok')

    LES.load_level('/Game/Side/Maps/L_Menu')
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log('LEVELS3_DONE')
except Exception:
    log('ERROR ' + traceback.format_exc())
open(PROJ + '/Saved/claude_log.txt', 'w', encoding='utf-8').write('\n'.join(LOG))
