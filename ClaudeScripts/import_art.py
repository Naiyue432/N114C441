import unreal, os, glob, re
PROJ = 'C:/D/GAME/gameN114c441'
PIC = PROJ + '/pic'
LOG = []
def log(s):
    LOG.append(str(s)); unreal.log_warning('CLAUDE ' + str(s))

tools = unreal.AssetToolsHelpers.get_asset_tools()
EAL = unreal.EditorAssetLibrary

def import_files(files, dest):
    tasks = []; out = []
    for f in files:
        nm = os.path.splitext(os.path.basename(f))[0]
        nm = re.sub(r'[^A-Za-z0-9_]', '_', nm)
        cand = [a for a in EAL.list_assets(dest, recursive=False) if a.split('/')[-1].split('.')[0] == nm] if EAL.does_directory_exist(dest) else []
        if cand:
            out.append(cand[0].split('.')[0] + '.' + nm); continue
        t = unreal.AssetImportTask()
        t.set_editor_property('filename', f)
        t.set_editor_property('destination_path', dest)
        t.set_editor_property('automated', True)
        t.set_editor_property('replace_existing', True)
        t.set_editor_property('save', False)
        tasks.append(t)
    if tasks: tools.import_asset_tasks(tasks)
    for t in tasks:
        paths = list(t.get_editor_property('imported_object_paths'))
        out += paths
    return out

def tex_2d(path):
    tex = unreal.load_asset(path)
    tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    tex.set_editor_property('never_stream', True)
    return tex

def safe(n):
    return re.sub(r'[^A-Za-z0-9_]', '', n.replace(' (', '_').replace(')', ''))

def make_sprite(tex, dest, name, ppu):
    full = dest + '/' + name
    if EAL.does_asset_exist(full):
        EAL.delete_asset(full)
    sp = tools.create_asset(name, dest, unreal.PaperSprite, unreal.PaperSpriteFactory())
    sp.set_editor_property('source_texture', tex)
    try:
        sp.set_editor_property('pixels_per_unreal_unit', ppu)
    except Exception as e:
        log('ppu fail ' + str(e))
    try:
        sp.set_editor_property('sprite_collision_domain', unreal.SpriteCollisionMode.NONE)
    except Exception as e:
        log('coll fail ' + str(e))
    return sp

def make_flipbook(dest, name, sprites, fps):
    full = dest + '/' + name
    if EAL.does_asset_exist(full):
        EAL.delete_asset(full)
    fb = tools.create_asset(name, dest, unreal.PaperFlipbook, unreal.PaperFlipbookFactory())
    frames = []
    for s in sprites:
        k = unreal.PaperFlipbookKeyFrame()
        k.set_editor_property('sprite', s); k.set_editor_property('frame_run', 1)
        frames.append(k)
    fb.set_editor_property('key_frames', frames)
    fb.set_editor_property('frames_per_second', fps)
    return fb

try:
    log('paper2d ' + str(hasattr(unreal, 'PaperSpriteFactory')) + ' ' + str(hasattr(unreal, 'PaperFlipbookFactory')))
    # ---------- player frames ----------
    anims = {'Idle': 15, 'Run': 20, 'Jump': 20, 'Dead': 20}
    for anim, fps in anims.items():
        files = glob.glob(PIC + '/cutegirlfiles/png/' + anim + ' (*).png')
        files.sort(key=lambda p: int(re.findall(r'\((\d+)\)', p)[0]))
        tdest = '/Game/Art/Player/Tex'; sdest = '/Game/Art/Player/Sprites'
        paths = import_files(files, tdest)
        sprites = []
        for p in sorted(paths, key=lambda p: int(re.findall(r'_(\d+)', p.split('/')[-1].split('.')[0])[-1]) if re.findall(r'_(\d+)', p.split('/')[-1].split('.')[0]) else 0):
            tex = tex_2d(p)
            sprites.append(make_sprite(tex, sdest, 'SPR_' + p.split('/')[-1].split('.')[0], 3.0))
        make_flipbook('/Game/Art/Player', 'FB_' + anim, sprites, fps)
        log(f'{anim}: {len(files)} files, {len(sprites)} sprites')
    # ---------- other art ----------
    others = {
        'BG_Far': PIC + '/file_00000000663c81f5a508070f1010ed8a.png',
        'BG_Mid': PIC + '/file_000000000e3c8211b55e7f3eb0da22b4.png',
        'BG_Front': PIC + '/file_0000000082108206bdadff146f1aa31b.png',
        'Coin': PIC + '/coin_clean.png',
        'Btn_Resume': PIC + '/79_20260628095105.png',
        'Btn_Restart': PIC + '/79_20260628095447.png',
        'Btn_Exit': PIC + '/79_20260628095606.png',
    }
    import shutil, tempfile
    tmp = PROJ + '/Saved/claude_import'
    os.makedirs(tmp, exist_ok=True)
    for name, src in others.items():
        dst = tmp + '/T_' + name + os.path.splitext(src)[1]
        shutil.copyfile(src, dst)
        paths = import_files([dst], '/Game/Art/Misc')
        tex = tex_2d(paths[0])
        ppu = {'BG_Far': 0.5, 'BG_Mid': 1.0, 'BG_Front': 1.0, 'Coin': 6.0}.get(name, 1.0)
        if not name.startswith('Btn'):
            make_sprite(tex, '/Game/Art/Misc', 'SPR_' + name, ppu)
        log('imported ' + name)
    EAL.save_directory('/Game/Art', only_if_is_dirty=False, recursive=True)
    log('IMPORT_DONE')
except Exception as e:
    import traceback
    log('ERROR ' + traceback.format_exc())
with open(PROJ + '/Saved/claude_log.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(LOG))
