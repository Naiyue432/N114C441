import unreal, os, traceback
PROJ = 'C:/D/GAME/gameN114c441'
SRC = PROJ + '/pic/clean'
LOG = []
def log(s): LOG.append(str(s)); unreal.log_warning('CLAUDE ' + str(s))
tools = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
DEST = '/Game/Art/V2'

def imp(fname, name):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', SRC + '/' + fname); t.set_editor_property('destination_path', DEST)
    t.set_editor_property('destination_name', name)
    t.set_editor_property('automated', True); t.set_editor_property('replace_existing', True); t.set_editor_property('save', False)
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(DEST + '/' + name)
    tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    tex.set_editor_property('never_stream', True)
    return tex

def sprite(tex, name, ppu, collide=False):
    full = DEST + '/' + name
    if EAL.does_asset_exist(full): EAL.delete_asset(full)
    sp = tools.create_asset(name, DEST, unreal.PaperSprite, unreal.PaperSpriteFactory())
    sp.set_editor_property('source_texture', tex)
    sp.set_editor_property('pixels_per_unreal_unit', ppu)
    if collide:
        sp.set_editor_property('sprite_collision_domain', unreal.SpriteCollisionMode.USE3D_PHYSICS)
        try:
            geo = sp.get_editor_property('collision_geometry')
            geo.set_editor_property('geometry_type', unreal.SpritePolygonMode.TIGHT_BOUNDING_BOX)
            sp.set_editor_property('collision_geometry', geo)
        except Exception as e: log('geo ' + str(e))
        try: sp.set_editor_property('collision_thickness', 400.0)
        except Exception as e: log('thick ' + str(e))
    else:
        sp.set_editor_property('sprite_collision_domain', unreal.SpriteCollisionMode.NONE)
    return sp

try:
    items = [  # file, texture name, sprite ppu (None = texture only), collide
        ('ground_tile.png', 'T_Ground', 1.0, True), ('platform_tile.png', 'T_Platform', 1.0, True),
        ('enemy_clean.png', 'T_Enemy', 12.0, False), ('cannon_clean.png', 'T_Cannon', 9.0, False),
        ('wiseman_clean.png', 'T_WiseMan', 7.0, False), ('guide_clean.png', 'T_Guide', 7.0, False),
        ('merchant_clean.png', 'T_Merchant', 7.0, False), ('gate_close.png', 'T_GateClose', 2.8, False),
        ('gate_open.png', 'T_GateOpen', 2.8, False), ('sword_clean.png', 'T_Sword', 6.0, False),
        ('label_wiseman.png', 'T_LabelWiseMan', 3.0, False), ('label_guide.png', 'T_LabelGuide', 3.0, False),
        ('label_merchant.png', 'T_LabelMerchant', 3.0, False),
        ('shield_clean.png', 'T_Shield', None, False), ('shopui_clean.png', 'T_ShopUI', None, False),
        ('title_logo.png', 'T_TitleLogo', None, False),
        ('btn_start.png', 'T_BtnStart', None, False), ('btn_help.png', 'T_BtnHelp', None, False), ('btn_quit.png', 'T_BtnQuit', None, False),
        ('btn_back.png', 'T_BtnBack', None, False), ('btn_title.png', 'T_BtnTitle', None, False), ('btn_retry.png', 'T_BtnRetry', None, False),
        ('btn_close.png', 'T_BtnClose', None, False), ('btn_continue.png', 'T_BtnContinue', None, False),
    ]
    for f, n, ppu, col in items:
        tex = imp(f, n)
        if ppu is not None:
            sprite(tex, 'SPR_' + n[2:], ppu, col)
        log('ok ' + n)
    sp = unreal.load_asset(DEST + '/SPR_Ground')
    log('ground domain ' + str(sp.get_editor_property('sprite_collision_domain')))
    EAL.save_directory(DEST, only_if_is_dirty=False, recursive=True)
    log('ART2_DONE')
except Exception:
    log('ERROR ' + traceback.format_exc())
open(PROJ + '/Saved/claude_log.txt', 'w', encoding='utf-8').write('\n'.join(LOG))
