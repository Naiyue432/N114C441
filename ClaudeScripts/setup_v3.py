import unreal, traceback
PROJ = 'C:/D/GAME/gameN114c441'
LOG = []
def log(s): LOG.append(str(s)); unreal.log_warning('CLAUDE ' + str(s))
tools = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
SDL = unreal.SubobjectDataBlueprintFunctionLibrary
L = unreal.load_asset
DEST = '/Game/Art/V2'

def imp(path, name, ui=True):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', path); t.set_editor_property('destination_path', DEST)
    t.set_editor_property('destination_name', name)
    t.set_editor_property('automated', True); t.set_editor_property('replace_existing', True); t.set_editor_property('save', False)
    tools.import_asset_tasks([t])
    tex = L(DEST + '/' + name)
    if ui:
        tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    else:
        tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
        tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_WORLD)
        tex.set_editor_property('address_x', unreal.TextureAddress.TA_CLAMP)
        tex.set_editor_property('address_y', unreal.TextureAddress.TA_CLAMP)
    tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    tex.set_editor_property('never_stream', True)
    return tex

def sprite(tex, name, ppu):
    full = DEST + '/' + name
    if EAL.does_asset_exist(full): EAL.delete_asset(full)
    sp = tools.create_asset(name, DEST, unreal.PaperSprite, unreal.PaperSpriteFactory())
    sp.set_editor_property('source_texture', tex)
    sp.set_editor_property('pixels_per_unreal_unit', ppu)
    sp.set_editor_property('sprite_collision_domain', unreal.SpriteCollisionMode.NONE)
    return sp

def comps(bp):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = SDL.get_data(h); out[str(SDL.get_variable_name(d))] = SDL.get_object(d)
    return out

def offset_y(bpname, names, y):
    bp = L('/Game/Side/' + bpname); c = comps(bp)
    for n in names:
        if n in c:
            loc = c[n].get_editor_property('relative_location')
            c[n].set_editor_property('relative_location', unreal.Vector(loc.x, y, loc.z))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp); EAL.save_loaded_asset(bp)

try:
    # ---------- crisp fonts (Roboto + CJK fallback at real pixel sizes) ----------
    if not EAL.does_directory_exist('/Game/UI'): EAL.make_directory('/Game/UI')
    for size in (30, 36, 44, 56, 72):
        p = f'/Game/UI/F_{size}'
        if EAL.does_asset_exist(p): EAL.delete_asset(p)
        f = EAL.duplicate_asset('/Engine/EngineFonts/Roboto', p)
        f.set_editor_property('legacy_font_size', size)
        EAL.save_loaded_asset(f)
    log('fonts ok')

    # ---------- art ----------
    PIC = PROJ + '/pic'
    sprite(imp(PIC + '/back.png', 'T_Back', ui=False), 'SPR_Back', 1.0)
    sprite(imp(PIC + '/mid.png', 'T_Mid', ui=False), 'SPR_Mid', 1.0)
    sprite(imp(PIC + '/art3/cloud_platform.png', 'T_CloudPlat', ui=False), 'SPR_CloudPlat', 1.0)
    for f, n in [('btn_controls', 'T_BtnControls'), ('btn_end', 'T_BtnEnd'), ('btn_title', 'T_BtnTitle'), ('btn_back', 'T_BtnBack'),
                 ('btn_retry', 'T_BtnRetry'), ('btn_close', 'T_BtnClose'), ('help_panel', 'T_HelpPanel'), ('pause_panel', 'T_PausePanel'),
                 ('result_panel', 'T_ResultPanel'), ('gameover_panel', 'T_GameOverPanel'), ('coin_ui', 'T_CoinUI')]:
        imp(PIC + '/art3/' + f + '.png', n)
    log('art ok')

    # ---------- player camera: closer, no motion blur, brighter, clean colours ----------
    pl = L('/Game/Side/BP_Player'); c = comps(pl)
    arm = c['CameraArm']
    arm.set_editor_property('target_arm_length', 1150.0)
    arm.set_editor_property('absolute_location', True)
    arm.set_editor_property('camera_lag_speed', 8.0)
    cam = c['Camera']
    pps = cam.get_editor_property('post_process_settings')
    for k, v in [('motion_blur_amount', 0.0), ('motion_blur_max', 0.0), ('vignette_intensity', 0.0),
                 ('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL),
                 ('auto_exposure_apply_physical_camera_exposure', False), ('auto_exposure_bias', 0.4),
                 ('tone_curve_amount', 0.0), ('bloom_intensity', 0.2)]:
        try:
            pps.set_editor_property('override_' + k, True); pps.set_editor_property(k, v)
        except Exception as e: log('pp ' + k + ' ' + str(e))
    cam.set_editor_property('post_process_settings', pps)
    cam.set_editor_property('post_process_blend_weight', 1.0)
    unreal.BlueprintEditorLibrary.compile_blueprint(pl); EAL.save_loaded_asset(pl)
    log('player ok')

    # ---------- push other sprites behind the player so they never flicker ----------
    offset_y('BP_NPC', ['Portrait', 'LabelArt'], -45.0)
    offset_y('BP_Enemy', ['Art'], -25.0)
    offset_y('BP_Cannon', ['Art'], -35.0)
    offset_y('BP_Exit', ['GateClosed', 'GateOpen'], -60.0)
    log('offsets ok')
    EAL.save_directory(DEST, only_if_is_dirty=True, recursive=True)
    log('V3_DONE')
except Exception:
    log('ERROR ' + traceback.format_exc())
open(PROJ + '/Saved/claude_log.txt', 'w', encoding='utf-8').write('\n'.join(LOG))
