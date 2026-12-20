# usage: py grab.py <out.png> <window title part> [fx0 fy0 fx1 fy1] [delay=seconds]
# Captures one window (even if other windows cover it); crop given as fractions of the window.
import sys, ctypes, struct, zlib, unreal
from ctypes import wintypes
ARGS = list(sys.argv)
u32, g32 = ctypes.windll.user32, ctypes.windll.gdi32
def find(part):
    hits = []
    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(h, l):
        if u32.IsWindowVisible(h):
            n = u32.GetWindowTextLengthW(h)
            b = ctypes.create_unicode_buffer(n + 1); u32.GetWindowTextW(h, b, n + 1)
            if part.lower() in b.value.lower(): hits.append((h, b.value))
        return True
    u32.EnumWindows(cb, 0)
    return hits
def capture(A):
    try: u32.SetThreadDpiAwarenessContext(ctypes.c_void_p(-4))
    except Exception: pass
    out, part = A[1], A[2]
    hits = find(part)
    if not hits:
        unreal.log_warning('CLAUDE_GRAB no window ' + part); return
    h = hits[0][0]
    r = wintypes.RECT(); u32.GetClientRect(h, ctypes.byref(r))
    W, H = r.right, r.bottom
    hdc = u32.GetDC(h); mdc = g32.CreateCompatibleDC(hdc)
    bmp = g32.CreateCompatibleBitmap(hdc, W, H); g32.SelectObject(mdc, bmp)
    u32.PrintWindow(h, mdc, 3)  # client area + full content
    if len(A) >= 7:
        fx0, fy0, fx1, fy1 = [float(v) for v in A[3:7]]
    else:
        fx0, fy0, fx1, fy1 = 0, 0, 1, 1
    X, Y, CW, CH = int(fx0 * W), int(fy0 * H), int((fx1 - fx0) * W), int((fy1 - fy0) * H)
    class BIH(ctypes.Structure):
        _fields_ = [('biSize', wintypes.DWORD), ('biWidth', wintypes.LONG), ('biHeight', wintypes.LONG), ('biPlanes', wintypes.WORD),
                    ('biBitCount', wintypes.WORD), ('biCompression', wintypes.DWORD), ('biSizeImage', wintypes.DWORD),
                    ('biXPelsPerMeter', wintypes.LONG), ('biYPelsPerMeter', wintypes.LONG), ('biClrUsed', wintypes.DWORD), ('biClrImportant', wintypes.DWORD)]
    bi = BIH(); bi.biSize = ctypes.sizeof(BIH); bi.biWidth = W; bi.biHeight = -H; bi.biPlanes = 1; bi.biBitCount = 32
    buf = ctypes.create_string_buffer(W * H * 4)
    g32.GetDIBits(mdc, bmp, 0, H, buf, ctypes.byref(bi), 0)
    g32.DeleteObject(bmp); g32.DeleteDC(mdc); u32.ReleaseDC(h, hdc)
    raw = buf.raw; rows = []
    for y in range(Y, Y + CH):
        line = raw[(y * W + X) * 4:(y * W + X + CW) * 4]
        rgb = bytearray(CW * 3)
        rgb[0::3] = line[2::4]; rgb[1::3] = line[1::4]; rgb[2::3] = line[0::4]
        rows.append(b'\x00' + bytes(rgb))
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', CW, CH, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(b''.join(rows), 6)) + chunk(b'IEND', b'')
    open(out, 'wb').write(png)
    unreal.log_warning('CLAUDE_GRAB %s %dx%d from "%s" (all: %s)' % (out, CW, CH, hits[0][1], [t for _, t in hits]))
DELAY = 0.0
RUN = len(ARGS) > 1 and ARGS[0].endswith("grab.py")
if RUN and ARGS[-1].startswith('delay='):
    DELAY = float(ARGS.pop()[6:])
if not RUN:
    pass
elif DELAY <= 0:
    capture(ARGS)
else:
    st = {'t': 0.0}
    def tick(dt):
        st['t'] += dt
        if st['t'] >= DELAY:
            unreal.unregister_slate_post_tick_callback(st['h'])
            capture(ARGS)
    st['h'] = unreal.register_slate_post_tick_callback(tick)
