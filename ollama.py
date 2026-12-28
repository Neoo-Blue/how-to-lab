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
    w = win("^Ollama$"); w.SetActive(); b = find("^Continue$", root=w); f = Film("first"); f.mark("welcome", b); sleep(2); f.click(b); f.mark("next"); sleep(4); shot("f1"); tree(w, depth=40, most=80); f.end()


def term():
    """the same from PowerShell: a model fetched, asked, listed"""
    os.environ["PATH"] += rf";{os.environ['LOCALAPPDATA']}\Programs\Ollama"; subprocess.Popen(["powershell", "-NoLogo", "-NoProfile"], creationflags=16); sleep(4); w = win("powershell"); print("window", w); w.SetActive(); sleep(1); shot("t0"); tree(w, depth=12, most=30)
    f = Film("term"); f.mark("open", w); sleep(.6); f.mark("type"); type(f"ollama run {MODEL}"); sleep(.5); key("enter"); f.mark("pull"); t = time.time()
    while time.time() - t < 600 and MODEL not in run("ollama ps").stdout: sleep(1)
    f.mark("ready"); sleep(1.5); shot("t1"); f.mark("ask"); type(ASK, .035); sleep(.4); key("enter"); f.mark("sent"); sleep(45); f.mark("answer"); shot("t2"); type("/bye"); key("enter"); sleep(1); f.mark("list"); type("ollama ls"); key("enter"); sleep(2.5); f.mark("listed"); shot("t3"); f.end()


tidy()
for step in (get, first, term):
    try: step()
    except BaseException as x: print("FAILED", step.__name__, repr(x)[:300]); shot("failed-" + step.__name__)
print(run("ollama --version & ollama ls"))
