"""A hand on a Windows desktop, filmed. It moves the pointer like a person, clicks, types, and writes down where and when, so the video can point at things later.

film(name) starts the camera; out/NAME.mp4 and out/NAME.json {w,h,seconds,url,at,box,cur,click} are what comes of it. The pointer is not in the picture: it is drawn later from "cur"."""
import atexit, ctypes as C, json, math, os, random, re, struct, subprocess, sys, threading, time
from ctypes import wintypes as W
from pathlib import Path
u = C.windll.user32; C.windll.shcore.SetProcessDpiAwareness(2)
import uiautomation as A
A.SetGlobalSearchTimeout(1)
OUT = Path("out"); OUT.mkdir(exist_ok=True); sleep = time.sleep


def size(w, h):
    """the screen's size, at once"""
    class D(C.Structure):
        _fields_ = [("n", W.WCHAR * 32), ("a", W.WORD), ("b", W.WORD), ("size", W.WORD), ("d", W.WORD), ("fields", W.DWORD), ("pos", W.DWORD * 4), ("g", W.SHORT * 5), ("m", W.WCHAR * 32), ("l", W.WORD), ("bpp", W.DWORD), ("w", W.DWORD), ("h", W.DWORD), ("rest", W.DWORD * 10)]
    m = D(); m.size = C.sizeof(D); u.EnumDisplaySettingsW(None, -1, C.byref(m)); m.w, m.h, m.fields = w, h, 0x180000; print("size", w, h, "->", u.ChangeDisplaySettingsW(C.byref(m), 0))


def scale(step):
    """larger letters without signing out: step 0 is the size Windows recommends, 1 the next larger one, ..."""
    n, k = W.UINT(), W.UINT(); u.GetDisplayConfigBufferSizes(2, C.byref(n), C.byref(k)); p, q = (C.c_byte * (72 * n.value))(), (C.c_byte * (64 * k.value))(); u.QueryDisplayConfig(2, C.byref(n), p, C.byref(k), q, None)
    who = C.string_at(p, 12); got = C.create_string_buffer(struct.pack("<iI", -3, 32) + who + bytes(12), 32); a = u.DisplayConfigGetDeviceInfo(got); low, now, high = struct.unpack("<iii", got.raw[20:32])
    b = u.DisplayConfigSetDeviceInfo(C.create_string_buffer(struct.pack("<iI", -4, 24) + who + struct.pack("<i", step), 24)); print("scale", (low, now, high), "->", step, a, b)


class Film:
    def __init__(s, name, w=1920, h=1080):
        s.name, s.L = name, dict(w=w, h=h, seconds=0, desk=True, url=[[0, ""]], at={}, box={}, cur=[], click=[]); s.x, s.y = w * .6, h * .62
        s.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "gdigrab", "-framerate", "24", "-draw_mouse", "0", "-video_size", f"{w}x{h}", "-i", "desktop", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "14", "-pix_fmt", "yuv420p", "-progress", "pipe:1", str(OUT / f"{name}.raw.mp4")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        for l in s.p.stdout:
            if l.startswith("out_time_us=") and l[12:].strip().isdigit() and int(l[12:]) > 0: s.t0 = time.time() - int(l[12:]) / 1e6; break
        atexit.register(lambda: s.p.poll() is None and s.end())  # a step that fails still leaves its film
        threading.Thread(target=lambda: s.drain(), daemon=True).start(); u.SetCursorPos(int(s.x), int(s.y)); s.L["cur"].append([0, s.x, s.y]); print("film", name)
    def drain(s):
        try: [None for _ in s.p.stdout]
        except ValueError: pass  # the camera has stopped
    now = lambda s: round(time.time() - s.t0, 3)
    def mark(s, name, e=None):
        s.L["at"][name] = s.now()
        if e is not None: r = e if isinstance(e, (list, tuple)) else (lambda r: [r.left, r.top, r.right - r.left, r.bottom - r.top])(e.BoundingRectangle); s.L["box"][name] = r; print(" ", name, s.now(), r)
        else: print(" ", name, s.now())
    def to(s, q, d=.8, dx=.5, dy=.5):
        if isinstance(q, (list, tuple)): tx, ty = q
        else: r = q.BoundingRectangle; tx, ty = r.left + (r.right - r.left) * dx, r.top + (r.bottom - r.top) * dy
        ax, ay, a = s.x, s.y, time.time(); k = 0
        while k < 1:
            k = min(1, (time.time() - a) / d); e = 4 * k ** 3 if k < .5 else 1 - (-2 * k + 2) ** 3 / 2; s.x, s.y = ax + (tx - ax) * e, ay + (ty - ay) * e - math.sin(k * math.pi) * min(40, abs(tx - ax) * .06)
            u.SetCursorPos(int(s.x), int(s.y)); s.L["cur"].append([s.now(), round(s.x), round(s.y)]); sleep(.012)
    def click(s, q=None, d=.8, times=1, **k):
        if q is not None: s.to(q, d, **k)
        sleep(.14); s.L["click"].append([s.now(), round(s.x), round(s.y)])
        for _ in range(times): u.mouse_event(2, 0, 0, 0, 0); sleep(.06); u.mouse_event(4, 0, 0, 0, 0); sleep(.07)
    def end(s, keep=.6):
        sleep(keep); s.L["seconds"] = s.now(); s.p.stdin.write("q"); s.p.stdin.close(); s.p.wait(30); raw = OUT / f"{s.name}.raw.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-r", "30", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-g", "30", "-pix_fmt", "yuv420p", str(OUT / f"{s.name}.mp4")]); raw.unlink()
        (OUT / f"{s.name}.json").write_text(json.dumps(s.L)); print("end", s.name, s.L["seconds"])


def key(*names):
    """key('ctrl', 'a')"""
    V = dict(ctrl=17, shift=16, alt=18, win=91, enter=13, esc=27, tab=9, down=40, up=38, back=8, delete=46, home=36, end=35, plus=0xBB, pgdn=34, f11=122); c = [V.get(n) or ord(n.upper()) for n in names]
    for v in c: u.keybd_event(v, 0, 0, 0); sleep(.02)
    for v in reversed(c): u.keybd_event(v, 0, 2, 0); sleep(.02)


def type(text, d=.055):
    """letter by letter, as somebody types"""
    class K(C.Structure): _fields_ = [("vk", W.WORD), ("scan", W.WORD), ("flags", W.DWORD), ("time", W.DWORD), ("extra", C.c_void_p), ("pad", C.c_byte * 8)]
    class I(C.Structure): _fields_ = [("type", W.DWORD), ("ki", K)]
    for ch in text:
        for f in (4, 6): i = I(1, K(0, ord(ch), f, 0, None)); u.SendInput(1, C.byref(i), C.sizeof(I))
        sleep(d * (.6 + random.random() * .8))


def find(name, root=None, kind=None, wait=20, depth=45, exact=False):
    """the first thing on the screen whose name matches, waited for"""
    t = time.time(); want = re.compile(name if not exact else "^" + re.escape(name) + "$", re.I)
    while time.time() - t < wait:
        for r in [root] if root else [A.GetForegroundControl(), *A.GetRootControl().GetChildren()][:1 if time.time() - t < wait / 2 else 99]:
            try:
                for e, _ in A.WalkControl(r, includeTop=True, maxDepth=depth):
                    if want.search(e.Name or "") and (not kind or e.ControlTypeName.startswith(kind)) and not e.IsOffscreen and e.BoundingRectangle.width() > 0: return e
            except Exception as x: print("   walking:", repr(x)[:120])
        sleep(.4)
    for w in A.GetRootControl().GetChildren(): print("  ", w.ControlTypeName, repr(w.Name), w.ClassName)
    tree(A.GetForegroundControl(), depth=45, most=400); shot("not-found"); raise SystemExit(f"not on the screen after {wait} s: {name}")


def tree(root=None, depth=12, most=120):
    """what is there, for finding out names"""
    for i, (e, d) in enumerate(A.WalkControl(root or A.GetRootControl(), includeTop=True, maxDepth=depth)):
        if i > most * 4: break
        if e.Name and not e.IsOffscreen: print("  " * d + e.ControlTypeName[:-7], repr(e.Name[:80]), tuple(e.BoundingRectangle.__iter__()) if hasattr(e.BoundingRectangle, "__iter__") else e.BoundingRectangle)


def shot(name): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "gdigrab", "-i", "desktop", "-frames:v", "1", str(OUT / f"{name}.png")])


def calm():
    """the Start menu sometimes stands open by itself after the desktop was started again"""
    for _ in range(3):
        if (A.GetForegroundControl().Name or "") not in ("Start", "Search"): return
        key("esc"); sleep(1)


def tidy():
    """a desktop as somebody has it at home: big letters, nothing left open, no date in the corner"""
    run = lambda c: subprocess.run(c, shell=True, capture_output=True)
    run(r'reg add HKLM\SOFTWARE\Policies\Microsoft\Windows\OOBE /v DisablePrivacyExperience /t REG_DWORD /d 1 /f'); run(r'reg add HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced /v ShowSystrayDateTimeValueName /t REG_DWORD /d 0 /f')
    for p in ("WWAHost", "UserOOBEBroker", "wsl", "SystemPropertiesComputerName", "SystemPropertiesAdvanced", "SystemPropertiesPerformance"): run(f"taskkill /f /im {p}.exe")
    run(r'reg add "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\wsl.exe" /v Debugger /t REG_SZ /d systray.exe /f')  # this machine's half-installed Linux asks to be updated whenever a program looks for it
    size(1920, 1080); sleep(2); scale(2); sleep(1); run("taskkill /f /im explorer.exe"); subprocess.Popen("explorer.exe"); sleep(6)
    for w in A.GetRootControl().GetChildren():
        if w.ClassName == "CabinetWClass" or "System Properties" in (w.Name or ""): w.GetWindowPattern().Close()
    run('powershell -NoProfile -Command "(New-Object -ComObject Shell.Application).MinimizeAll()"'); sleep(1.5); calm(); u.SetCursorPos(1150, 670)
