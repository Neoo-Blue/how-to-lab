"""Claude Code on a Windows that has never seen it: open PowerShell, one line, and the first screens up to the sign-in. Every film is a file of its own."""
import pathlib, sys
STEPS = sys.argv[1:] or ["openps", "wrong", "inst", "first", "folder"]; sys.argv[1:] = ["nothing"]
nothing = lambda: None
exec(pathlib.Path("ollama.py").read_text(encoding="utf-8").split("\ntidy()\n")[0])
LINE = "irm https://claude.ai/install.ps1 | iex"
run(r'reg add HKCU\Console /v FontSize /t REG_DWORD /d 0x00280000 /f & reg add HKCU\Console /v FaceName /t REG_SZ /d Consolas /f & reg add HKCU\Console /v WindowSize /t REG_DWORD /d 0x00160054 /f & reg add HKCU\Console /v ScreenBufferSize /t REG_DWORD /d 0x01000054 /f')
run(r'reg add "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\wsl.exe" /v Debugger /d rundll32.exe /f & taskkill /f /im wsl.exe & taskkill /f /im WindowsTerminal.exe')
def text(w): return "\n".join(c.Name or "" for c, _ in A.WalkControl(w, maxDepth=12)) if w else ""
FIX = '[Environment]::SetEnvironmentVariable("Path", [Environment]::GetEnvironmentVariable("Path","User") + ";$env:USERPROFILE\\.local\\bin", "User")'
def clean(): run("taskkill /f /im WindowsTerminal.exe & taskkill /f /im powershell_ise.exe"); sleep(1.5)
def big(n=7):
    """the whole screen, large letters"""
    key("f11"); sleep(1)
    for _ in range(n): key("ctrl", "plus"); sleep(.15)
    sleep(.8)
def shell(kind="powershell", title="PowerShell"):
    clean(); a = ["powershell", "-NoLogo", "-NoExit", "-Command", f"$host.UI.RawUI.WindowTitle='{title}'; function prompt {{'PS C:\\> '}}; cls"] if kind == "powershell" else ["cmd", "/k", f"title {title}& prompt C:\\$G & cls"]
    subprocess.Popen(a, creationflags=16, cwd="C:\\"); sleep(5); w = win(title); w.SetActive(); sleep(1); big(); type("cls"); key("enter"); sleep(.8); return w
def menu():
    key("win"); sleep(2.5); type("powershell", .12); sleep(2.5)
def openps():
    clean(); f = Film("openps"); f.mark("desk"); sleep(1.2); key("win"); f.mark("start"); sleep(2.5); type("powershell", .12); f.mark("typed"); sleep(2.5); key("enter"); f.mark("enter"); sleep(6); shot("p2"); f.mark("window"); sleep(1.5); f.end()
def wrong():
    w = shell("cmd", "Command Prompt"); f = Film("wrong"); f.mark("open", w); sleep(.8); type(LINE); f.mark("typed"); sleep(.5); key("enter"); f.mark("enter"); sleep(3); shot("w1"); f.mark("no"); sleep(2); f.end()
def inst():
    w = shell(); f = Film("inst"); f.mark("open", w); sleep(.8); type(LINE); f.mark("typed"); sleep(.6); key("enter"); f.mark("enter"); t = time.time(); exe = os.path.expanduser(r"~\.local\bin\claude.exe")
    while time.time() - t < 240 and not os.path.exists(exe): sleep(.5)
    sleep(6); print("installed after", round(time.time() - t)); shot("i1"); f.mark("done"); sleep(3); type("claude"); f.mark("claude"); sleep(.5); key("enter"); f.mark("run"); sleep(3); shot("i2"); f.mark("no"); sleep(2)
    type(FIX, .02); f.mark("fix"); sleep(.8); key("enter"); f.mark("fixed"); sleep(2); shot("i3"); f.end()
def first():
    clean(); menu(); key("enter"); sleep(6); big(); f = Film("first"); f.mark("open"); sleep(.8); type("claude"); f.mark("claude"); sleep(.4); key("enter"); f.mark("run"); sleep(9); shot("f1"); f.mark("theme"); sleep(2); f.end()
def folder():
    """the program started in the folder of somebody: right-click on it, Open in Terminal"""
    clean(); d = os.path.expanduser(r"~\Downloads"); os.makedirs(d + r"\Receipts", exist_ok=True); subprocess.Popen(["explorer", d]); sleep(5); w = find("Downloads", kind="Window"); w.SetActive(); key("win", "up"); sleep(1.5); key("ctrl", "shift", "2"); sleep(1.5); e = find("Receipts", w, exact=True); shot("d0")
    f = Film("folder"); f.mark("open", e); sleep(1); f.to(e, .9); sleep(.3); f.L["click"].append([f.now(), round(f.x), round(f.y)]); u.mouse_event(8, 0, 0, 0, 0); sleep(.07); u.mouse_event(16, 0, 0, 0, 0); f.mark("right"); sleep(2.2); shot("d1"); t = find("^Open in Terminal", wait=12); f.mark("menu", t); sleep(1.2); f.click(t, .9, dx=.3); f.mark("click"); sleep(7); shot("d2"); f.mark("window"); sleep(1); big(5); f.mark("large"); sleep(2.5); shot("d3"); f.end()
tidy()
for step in [globals()[x] for x in STEPS]:
    try: step()
    except BaseException as x: print("FAILED", step.__name__, repr(x)[:300]); shot("failed-" + step.__name__)
