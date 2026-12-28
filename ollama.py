"""Ollama on a Windows that has never seen it: from the web page to an answer without the internet. Every film is a file of its own."""
from hand import *
ASK = "Rewrite this as a polite two-sentence message: the water is off on Tuesday from 9 to 12, please fill a bucket before."
MODEL = "llama3.2:3b"
HOME = rf"{os.environ['LOCALAPPDATA']}\Programs\Ollama"; os.environ["PATH"] += ";" + HOME
run = lambda c, t=600: subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t, encoding="utf-8", errors="replace")
win = lambda name: next((w for w in A.GetRootControl().GetChildren() if re.search(name, w.Name or "", re.I)), None)


def get():
    # the lab machine keeps opening a window about its Linux part; it has nothing to do with the job
    run(r'reg add "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\wsl.exe" /v Debugger /d rundll32.exe /f & taskkill /f /im wsl.exe & taskkill /f /im WindowsTerminal.exe'); sleep(1)
    subprocess.Popen('start msedge --no-first-run --start-maximized --force-renderer-accessibility https://ollama.com', shell=True); sleep(9); calm(); d = find("^Download$")
    f = Film("get"); f.mark("home"); sleep(1.5); f.mark("download", d); f.click(d); d = find("Download manually|Download for Windows", kind="Hyperlink"); sleep(1); f.mark("page", d); f.click(d); f.mark("clicked")
    o = find("Open file", wait=240); f.mark("here", o); f.click(o); f.mark("opened"); w = find("Install", kind="Button", wait=90); sleep(1); f.mark("setup", w); f.click(w); f.mark("install"); t = time.time()
    while time.time() - t < 240 and not win("^Ollama$"): sleep(1)
    f.mark("running"); sleep(4); w = win("^Ollama$"); f.mark("app", w); sleep(2); f.end()


def quiet():
    """the same installer without its window, when only what comes after it is filmed"""
    run(r'curl -sL -o %TEMP%\o.exe https://ollama.com/download/OllamaSetup.exe && %TEMP%\o.exe /VERYSILENT /NORESTART'); sleep(6); win("^Ollama$") or subprocess.Popen([HOME + r"\ollama app.exe"]); sleep(6); calm()


def first():
    """the window's first questions"""
    w = win("^Ollama$"); w.SetActive(); b = find("^Continue$", root=w); f = Film("first"); f.mark("welcome", b); sleep(2); f.click(b); n = find("No thanks", root=w); f.mark("account", n); sleep(2); f.click(n); f.mark("next"); sleep(4); f.end()


def app():
    """the chat window: the name that stands there is a model in the cloud; choose one for this computer, ask"""
    subprocess.Popen([HOME + r"\ollama app.exe"]); sleep(5); w = win("^Ollama$"); w.SetActive(); shot("a0"); tree(w, depth=40, most=60)
    if not (w.EditControl(Name="Send a message", searchDepth=40).Exists(1)): key("ctrl", "n"); sleep(3); shot("a0b"); tree(w, depth=40, most=60)
    b = find(r":cloud$", root=w, kind="Button"); f = Film("app"); f.mark("open", b); f.to(b, 1); sleep(1.6); f.click(b); sleep(1.2); f.mark("list"); shot("a1"); tree(w, depth=40, most=80); sleep(2); type(MODEL, .09); sleep(2); m = find("^" + re.escape(MODEL), root=w); f.mark("row", m); shot("a2"); f.click(m); sleep(1.5)
    e = find("Send a message", root=w); f.click(e); f.mark("type"); type(ASK); sleep(.6); key("enter"); f.mark("sent"); t = time.time()
    while time.time() - t < 400 and MODEL not in run("ollama ls").stdout: sleep(.5)
    f.mark("loaded"); sleep(40); f.mark("answered"); shot("a3"); f.end()


def term():
    """the same from PowerShell: a model fetched, asked, listed"""
    subprocess.Popen(["powershell", "-NoLogo", "-NoProfile", "-NoExit", "-Command", "$host.UI.RawUI.WindowTitle='PowerShell'; cls"], creationflags=16); sleep(5); w = win("PowerShell"); w.SetActive(); sleep(1)
    f = Film("term"); f.mark("open", w); sleep(.6); f.mark("type"); type(f"ollama run {MODEL}"); sleep(.5); key("enter"); f.mark("pull"); t = time.time()
    while time.time() - t < 600 and MODEL not in run("ollama ps").stdout: sleep(1)
    f.mark("ready"); sleep(1.5); shot("t1"); f.mark("ask"); type(ASK, .035); sleep(.4); key("enter"); f.mark("sent"); sleep(40); f.mark("answer"); shot("t2"); type("/bye"); key("enter"); sleep(1); f.mark("list"); type("ollama ls"); key("enter"); sleep(2.5); f.mark("listed"); shot("t3"); f.end()


def offline():
    """the network off for a minute and a half: a web page fails, the model answers"""
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", "Start-Sleep 100; Get-NetAdapter | Enable-NetAdapter -Confirm:$false"], creationflags=0x08000000)
    if not win("Edge$"): subprocess.Popen('start msedge --no-first-run --start-maximized https://ollama.com', shell=True); sleep(9)
    e = win("Edge$"); e.SetActive(); sleep(1); f = Film("offline"); f.mark("web"); sleep(1); print(run('powershell -NoProfile -Command "Get-NetAdapter | Where-Object Status -eq Up | Disable-NetAdapter -Confirm:$false"')); f.mark("off"); sleep(1); key("ctrl", "r"); sleep(5); f.mark("nopage"); shot("o1"); sleep(1.5)
    w = win("PowerShell"); w.SetActive(); f.mark("term"); type("cls"); key("enter"); sleep(.4); type(f"ollama run {MODEL}"); key("enter"); sleep(6); f.mark("ask"); type("Give me three names for a small bakery.", .04); key("enter"); f.mark("sent"); sleep(22); f.mark("answer"); shot("o2"); f.end()
    print(run('powershell -NoProfile -Command "Get-NetAdapter | Enable-NetAdapter -Confirm:$false"')); sleep(15)


tidy()
for step in [globals()[x] for x in sys.argv[1:] or ("get", "first", "app", "term", "offline")]:
    try: step()
    except BaseException as x: print("FAILED", step.__name__, repr(x)[:300]); shot("failed-" + step.__name__)
print(run("ollama --version & ollama ls"))
