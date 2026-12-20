import unreal, ctypes, ctypes.wintypes as wt, os

ROOT = os.path.dirname(os.path.abspath(__file__))

def set_clipboard(text):
    CF_UNICODETEXT = 13
    k32 = ctypes.windll.kernel32; u32 = ctypes.windll.user32
    k32.GlobalAlloc.restype = wt.HGLOBAL; k32.GlobalAlloc.argtypes = [wt.UINT, ctypes.c_size_t]
    k32.GlobalLock.restype = wt.LPVOID; k32.GlobalLock.argtypes = [wt.HGLOBAL]
    k32.GlobalUnlock.argtypes = [wt.HGLOBAL]
    u32.SetClipboardData.argtypes = [wt.UINT, wt.HANDLE]
    data = text.encode('utf-16-le') + b'\x00\x00'
    h = k32.GlobalAlloc(0x0042, len(data))
    p = k32.GlobalLock(h); ctypes.memmove(p, data, len(data)); k32.GlobalUnlock(h)
    for _ in range(10):
        if u32.OpenClipboard(None): break
    u32.EmptyClipboard(); u32.SetClipboardData(CF_UNICODETEXT, h); u32.CloseClipboard()

def clip_file(name):
    with open(os.path.join(ROOT, name), 'r', encoding='utf-8') as f:
        set_clipboard(f.read())
    unreal.log_warning('CLAUDE_CLIPBOARD ' + name)

def make_bp(path, name, parent):
    full = path + '/' + name
    if unreal.EditorAssetLibrary.does_asset_exist(full):
        return unreal.load_asset(full)
    f = unreal.BlueprintFactory(); f.set_editor_property('parent_class', parent)
    bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, path, None, f)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    return bp

def open_bp(full):
    bp = unreal.load_asset(full)
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([bp])
    return bp

import uuid
def var_text(name, cat, default='', sub='', subobj='None', editable=True):
    flags = 5 if editable else 65541
    t = (f'BPVar(VarName="{name}",VarGuid={uuid.uuid4().hex.upper()},'
         f'VarType=(PinCategory="{cat}",PinSubCategory="{sub}",PinSubCategoryObject={subobj}),'
         f'FriendlyName="{name}",Category=NSLOCTEXT("KismetSchema", "Default", "Default"),'
         f'PropertyFlags={flags},DefaultValue="{default}")')
    return t

def clip_var(name, cat, default='', sub='', subobj='None', editable=True):
    set_clipboard(var_text(name, cat, default, sub, subobj, editable))
    unreal.log_warning('CLAUDE_VAR ' + name)

def get_clipboard():
    u32 = ctypes.windll.user32; k32 = ctypes.windll.kernel32
    u32.GetClipboardData.restype = wt.HANDLE
    k32.GlobalLock.restype = wt.LPVOID; k32.GlobalLock.argtypes = [wt.HGLOBAL]
    u32.OpenClipboard(None)
    h = u32.GetClipboardData(13); p = k32.GlobalLock(h)
    s = ctypes.wstring_at(p); k32.GlobalUnlock(h); u32.CloseClipboard()
    return s

def dump_clipboard():
    with open(os.path.join(ROOT, '..', 'Saved', 'claude_clip.txt'), 'w', encoding='utf-8') as f:
        f.write(get_clipboard())
    unreal.log_warning('CLAUDE_DUMPED')
