"""Ollama on a Windows that has never seen it: from the web page to an answer without the internet. Every film is a file of its own."""
from hand import *
ASK = "Rewrite this as a polite two-sentence message: the water is off on Tuesday from 9 to 12, please fill a bucket before."
MODEL = "llama3.2:3b"
run = lambda c, t=600: subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t, encoding="utf-8", errors="replace")
win = lambda name: next((w for w in A.GetRootControl().GetChildren() if re.search(name, w.Name or "", re.I)), None)


def get():
    subprocess.Popen('start msedge --no-first-run --start-maximized --force-renderer-accessibility https://ollama.com', shell=True); sleep(9); d = find("^Download$")
    f = Film("get"); f.mark("home"); sleep(1.5); f.mark("download", d); f.click(d); d = find("Download manually|Download for Windows", kind="Hyperlink"); sleep(1); f.mark("page", d); f.click(d); f.mark("clicked")
    o = find("Open file", wait=240); f.mark("here", o); f.click(o); f.mark("opened"); w = find("Install", kind="Button", wait=90); sleep(1); f.mark("setup", w); f.click(w); f.mark("install"); t = time.time()
    while time.time() - t < 240 and not win("^Ollama$"): sleep(1)
    f.mark("running"); sleep(4); w = win("^Ollama$"); f.mark("app", w); sleep(2); f.end()


def first():
    """the window's first questions, and what stands behind them"""
    w = win("^Ollama$"); w.SetActive(); b = find("^Continue$", root=w); f = Film("first"); f.mark("welcome", b); sleep(2); f.click(b); n = find("No thanks", root=w); f.mark("account", n); sleep(2); f.click(n); f.mark("next"); sleep(4); f.end(); shot("f1"); tree(w, depth=40, most=100)


def app():
    """choose a model in the window, ask, get an answer"""
    w = win("^Ollama$"); w.SetActive(); f = Film("app"); b = find(r"^(gpt-oss|gemma|llama|qwen|deepseek|glm|kimi|minimax|select|find|choose)", root=w, kind="Button"); f.mark("model", b); f.click(b); sleep(3); shot("a1"); tree(w, depth=40, most=100); f.mark("list"); type(MODEL); sleep(3); shot("a2"); tree(w, depth=40, most=60); key("enter"); sleep(2); shot("a3"); f.end()


def term():
    """the same from PowerShell: a model fetched, asked, listed"""
    os.environ["PATH"] += rf";{os.environ['LOCALAPPDATA']}\Programs\Ollama"; subprocess.Popen(["powershell", "-NoLogo", "-NoProfile", "-NoExit", "-Command", "$host.UI.RawUI.WindowTitle='PowerShell'; cls"], creationflags=16); sleep(5); w = win("PowerShell"); w.SetActive(); sleep(1)
    f = Film("term"); f.mark("open", w); sleep(.6); f.mark("type"); type(f"ollama run {MODEL}"); sleep(.5); key("enter"); f.mark("pull"); t = time.time()
    while time.time() - t < 600 and MODEL not in run("ollama ps").stdout: sleep(1)
    f.mark("ready"); sleep(1.5); shot("t1"); f.mark("ask"); type(ASK, .035); sleep(.4); key("enter"); f.mark("sent"); sleep(40); f.mark("answer"); shot("t2"); type("/bye"); key("enter"); sleep(1); f.mark("list"); type("ollama ls"); key("enter"); sleep(2.5); f.mark("listed"); shot("t3"); f.end()


def offline():
    """the network off for a minute and a half: a web page fails, the model answers"""
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", "Start-Sleep 100; Get-NetAdapter | Enable-NetAdapter -Confirm:$false"], creationflags=0x08000000)
    e = win("Edge$"); e.SetActive(); sleep(1); f = Film("offline"); f.mark("web"); sleep(1); print(run('powershell -NoProfile -Command "Get-NetAdapter | Where-Object Status -eq Up | Disable-NetAdapter -Confirm:$false"')); f.mark("off"); sleep(1); key("ctrl", "r"); sleep(5); f.mark("nopage"); shot("o1"); sleep(1.5)
    w = win("PowerShell"); w.SetActive(); f.mark("term"); type("cls"); key("enter"); sleep(.4); type(f"ollama run {MODEL}"); key("enter"); sleep(6); f.mark("ask"); type("Give me three names for a small bakery.", .04); key("enter"); f.mark("sent"); sleep(22); f.mark("answer"); shot("o2"); f.end()
    print(run('powershell -NoProfile -Command "Get-NetAdapter | Enable-NetAdapter -Confirm:$false"')); sleep(15)


tidy()
for step in (get, first, app, term, offline):
    try: step()
    except BaseException as x: print("FAILED", step.__name__, repr(x)[:300]); shot("failed-" + step.__name__)
print(run("ollama --version & ollama ls"))
