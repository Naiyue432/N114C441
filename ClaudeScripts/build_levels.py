import unreal, traceback
PROJ = 'C:/D/GAME/gameN114c441'
LOG = []
def log(s): LOG.append(str(s)); unreal.log_warning('CLAUDE ' + str(s))
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
L = unreal.load_asset
cube = L('/Engine/BasicShapes/Cube.Cube')
MI = lambda n: L('/Game/Side/Materials/MI_' + n)
BPC = lambda n: L('/Game/Side/' + n).generated_class()
GM = BPC('BP_SideGM')
V = unreal.Vector
def R(yaw=0.0): return unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)

def spawn(cls, loc, rot=None):
    return EAS.spawn_actor_from_class(cls, loc, rot or R())

def block(x0, x1, ztop, thick=100.0, mat='Ground', depth=300.0):
    a = spawn(unreal.StaticMeshActor, V((x0 + x1) / 2, 0, ztop - thick / 2))
    c = a.static_mesh_component
    c.set_static_mesh(cube); c.set_material(0, MI(mat))
    a.set_actor_scale3d(V((x1 - x0) / 100.0, depth / 100.0, thick / 100.0))
    a.set_actor_label(f'{mat}_{int(x0)}')
    return a

def wall(x):
    a = block(x - 50, x + 50, 1500, 2200, 'Wall')
    a.set_actor_hidden_in_game(True)

def sprite(path, loc, scale, label):
    a = spawn(unreal.PaperSpriteActor, loc)
    a.render_component.set_editor_property('source_sprite', L(path))
    a.render_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    a.set_actor_scale3d(V(scale, scale, scale))
    a.set_actor_label(label)
    return a

def backgrounds(x_from, x_to):
    mid = (x_from + x_to) / 2
    sprite('/Game/Art/Misc/SPR_BG_Far', V(mid, -2500, 600), 2.6, 'BG_Far')
    x = x_from
    while x < x_to + 2000:
        sprite('/Game/Art/Misc/SPR_BG_Mid', V(x, -700, 260), 1.2, 'BG_Mid')
        sprite('/Game/Art/Misc/SPR_BG_Front', V(x, 250, -470), 1.0, 'BG_Front')
        x += 2172 * 1.0
    
def coin(x, z): spawn(BPC('BP_Coin'), V(x, 0, z))

def npc(x, typ, text, tint):
    a = spawn(BPC('BP_NPC'), V(x, 0, 80))
    a.set_editor_property('NPCType', typ)
    a.get_component_by_class(unreal.TextRenderComponent).set_text(unreal.Text(text))
    a.get_component_by_class(unreal.PaperFlipbookComponent).set_sprite_color(tint)
    return a

def new_level(path):
    if EAL.does_asset_exist(path):
        EAL.delete_asset(path)
    LES.new_level(path)
    ws = unreal.EditorLevelLibrary.get_editor_world().get_world_settings()
    ws.set_editor_property('default_game_mode', GM)

def save():
    LES.save_current_level()

try:
    try:
        eps = unreal.find_object(None, '/Script/UnrealEd.Default__EditorPerformanceSettings')
        eps.set_editor_property('throttle_cpu_when_not_foreground', False); log('throttle off')
    except Exception as e: log('eps ' + str(e))
    # ================= MENU =================
    new_level('/Game/Side/Maps/L_Menu')
    block(-1500, 1500, 0)
    spawn(unreal.PlayerStart, V(0, 0, 120))
    backgrounds(-2000, 2000)
    save(); log('menu ok')

    # ================= LEVEL 1 =================
    # platform top 240 / bottom 200: the player (140 tall) walks under it and can jump onto it.
    # upper platforms top 480 / bottom 440: reachable from a 240 platform.
    new_level('/Game/Side/Maps/L_Level1')
    spawn(unreal.PlayerStart, V(0, 0, 120))
    for x0, x1 in [(-400, 1200), (1450, 2600), (2850, 4000), (4300, 5700)]:
        block(x0, x1, 0)
    for x, w, z in [(600, 300, 240), (1900, 300, 240), (2250, 250, 480), (3300, 300, 240), (3650, 250, 480), (4150, 200, 110), (4800, 300, 240)]:
        block(x - w / 2, x + w / 2, z, 40, 'Platform')
    wall(-450); wall(5750)
    for x, iv in [(2520, 3.0), (3920, 2.6), (5150, 2.2)]:
        c = spawn(BPC('BP_Cannon'), V(x, 0, 60), R(180))
        c.set_editor_property('Interval', iv)
    for x, z in [(550, 310), (650, 310), (1325, 160), (1900, 310), (2250, 550), (3300, 310), (3650, 550), (4150, 180), (4750, 310), (4850, 310)]:
        coin(x, z)
    npc(5450, 1, '勇者導師\n按 E 對話', unreal.LinearColor(0.6, 0.8, 1.0, 1))
    backgrounds(-1500, 6500)
    save(); log('level1 ok')

    # ================= LEVEL 2 =================
    new_level('/Game/Side/Maps/L_Level2')
    spawn(unreal.PlayerStart, V(-100, 0, 120))
    for x0, x1 in [(-400, 1800), (2050, 4200), (4450, 6400)]:
        block(x0, x1, 0)
    for x, w, z in [(1100, 300, 240), (1925, 200, 120), (2900, 300, 240), (3500, 250, 480), (4325, 200, 120), (5000, 300, 240), (5600, 250, 480)]:
        block(x - w / 2, x + w / 2, z, 40, 'Platform')
    wall(-450); wall(6450)
    npc(250, 7, '引路人\n按 E 對話', unreal.LinearColor(0.6, 1.0, 0.75, 1))
    npc(650, 2, '商人\n按 E 購物', unreal.LinearColor(1.0, 0.85, 0.5, 1))
    for x in [1000, 1500, 2400, 3000, 3700, 4800, 5500]:
        e = spawn(BPC('BP_Enemy'), V(x, 0, 48))
        e.set_editor_property('Range', 170.0)
    for x, z in [(1100, 310), (1925, 190), (2900, 310), (3500, 550), (4325, 190), (5000, 310), (5600, 550), (5700, 550)]:
        coin(x, z)
    ex = spawn(BPC('BP_Exit'), V(6150, 0, 70))
    ex.set_editor_property('Required', 7)
    backgrounds(-1500, 7000)
    save(); log('level2 ok')

    # open level 1 for the user
    LES.load_level('/Game/Side/Maps/L_Menu')
    gms = unreal.get_default_object(unreal.GameMapsSettings)
    for k, v in dict(game_default_map=unreal.SoftObjectPath('/Game/Side/Maps/L_Menu.L_Menu'),
                     editor_startup_map=unreal.SoftObjectPath('/Game/Side/Maps/L_Menu.L_Menu')).items():
        try: gms.set_editor_property(k, v)
        except Exception as e: log('gms ' + k + ' ' + str(e))
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log('LEVELS_DONE')
except Exception:
    log('ERROR ' + traceback.format_exc())
open(PROJ + '/Saved/claude_log.txt', 'w', encoding='utf-8').write('\n'.join(LOG))
