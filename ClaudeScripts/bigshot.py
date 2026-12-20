# usage: py bigshot.py <out.png> <window title> <width> <height>
# Temporarily makes the window very large, captures it, then puts it back.
import sys, os, ctypes, unreal, importlib
from ctypes import wintypes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grab; importlib.reload(grab)
out, title, BW, BH = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
u32 = ctypes.windll.user32
try: u32.SetThreadDpiAwarenessContext(ctypes.c_void_p(-4))
except Exception: pass
h = grab.find(title)[0][0]
r = wintypes.RECT(); u32.GetWindowRect(h, ctypes.byref(r))
was_max = u32.IsZoomed(h)
if was_max: u32.ShowWindow(h, 9)  # restore so it can be resized
u32.SetWindowPos(h, 0, r.left, r.top, BW, BH, 0x0014)
st = {'t': 0.0}
def tick(dt):
    st['t'] += dt
    if st['t'] >= 1.5:
        unreal.unregister_slate_post_tick_callback(st['h'])
        try:
            grab.capture(['x', out, title])
        finally:
            u32.SetWindowPos(h, 0, r.left, r.top, r.right - r.left, r.bottom - r.top, 0x0014)
            if was_max: u32.ShowWindow(h, 3)
st['h'] = unreal.register_slate_post_tick_callback(tick)
