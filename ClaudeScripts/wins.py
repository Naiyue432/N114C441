import ctypes, unreal
from ctypes import wintypes
u32 = ctypes.windll.user32
out = []
@ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
def cb(h, l):
    if u32.IsWindowVisible(h):
        n = u32.GetWindowTextLengthW(h); b = ctypes.create_unicode_buffer(n + 1); u32.GetWindowTextW(h, b, n + 1)
        pid = wintypes.DWORD(); u32.GetWindowThreadProcessId(h, ctypes.byref(pid))
        import os
        if pid.value == os.getpid(): out.append(repr(b.value))
    return True
u32.EnumWindows(cb, 0)
open('C:/D/GAME/gameN114c441/Saved/claude_log.txt', 'w', encoding='utf-8').write('\n'.join(out))
