"""Ollama, second part: the bigger model fetched in the window and given the meeting notes, the settings, a model deleted. Every film is a file of its own."""
import pathlib, sys
STEPS = sys.argv[1:] or ["quiet", "first", "sett", "bigger", "manage"]; sys.argv[1:] = ["quiet"]
exec(pathlib.Path("ollama.py").read_text(encoding="utf-8").split("\ntidy()\n")[0])
BIG = "gemma4:e2b"; NOTES = pathlib.Path("notes.txt").read_text(encoding="utf-8")


def sett():
    """where the settings are, and the switch for the cloud: the shortcut in a chat window first, then by the mouse"""
    if not win("^Ollama$"): subprocess.Popen([HOME + r"\ollama app.exe"]); sleep(5)
    w = win("^Ollama$"); w.SetActive(); key("ctrl", "n"); sleep(3); there = lambda: any("Expose Ollama" in (c.Name or "") for c, _ in A.WalkControl(win("^Ollama$") or w, maxDepth=45))
    key("ctrl", ","); sleep(3); print("ctrl+comma in a chat opens the settings:", bool(there())); shot("s0")
    if there(): key("ctrl", "n"); sleep(3)
    w = win("^Ollama$"); f = Film("sett"); f.mark("open"); sleep(1); b = find("Show sidebar", root=w); f.click(b); f.mark("bar", b); sleep(1.5); shot("s1"); tree(w, depth=40, most=60)
    b = find("^Settings$", root=w); f.click(b); f.mark("settings", b); sleep(2.5); shot("s2"); tree(w, depth=40, most=90)
    b = next((c for c, _ in A.WalkControl(w, maxDepth=45) if c.ControlTypeName in ("ButtonControl", "CheckBoxControl") and re.search("cloud", c.Name or "", re.I)), None); t = find("^Cloud$", root=w); r = (t or b).BoundingRectangle; print("cloud", b and b.BoundingRectangle, r)
    f.mark("cloud"); sleep(1)
    if b: f.click(b)
    else: f.click((w.BoundingRectangle.right - 90, (r.top + r.bottom) // 2 + 8))
    f.mark("off"); sleep(2.5); shot("s3"); key("ctrl", "n"); sleep(2); b = find(r"^[\w.\-]+:[\w.\-]+$", root=w, kind="Button"); f.mark("chat"); f.click(b); sleep(2.5); f.mark("list"); shot("s4"); f.end()


def bigger():
    if not win("^Ollama$"): subprocess.Popen([HOME + r"\ollama app.exe"]); sleep(5)
    w = win("^Ollama$"); w.SetActive(); key("ctrl", "n"); sleep(3); subprocess.run("clip", input=NOTES.encode("utf-16-le"), shell=True)
    b = find(r"^[\w.\-]+:[\w.\-]+$", root=w, kind="Button"); f = Film("bigger"); f.mark("open", b); sleep(.8); f.click(b); sleep(1.2); f.mark("list"); type(BIG, .09); sleep(2); m = find("^" + re.escape(BIG), root=w); f.mark("row", m); shot("b1"); f.click(m); sleep(1.5)
    e = find("Send a message", root=w); f.click(e); f.mark("type"); key("ctrl", "v"); sleep(2.5); shot("b2"); f.mark("notes"); key("enter"); f.mark("sent"); t = time.time()
    while time.time() - t < 600 and BIG not in run("ollama ls").stdout: sleep(1)
    print("fetched after", round(time.time() - t)); f.mark("loaded"); sleep(12); shot("b3")
    last = ""; t = time.time(); still = 0
    while time.time() - t < 420 and still < 4:  # it has ended when the window's text stays the same
        sleep(4); now = "".join(c.Name or "" for c, _ in A.WalkControl(w, maxDepth=45)); still = still + 1 if now == last and time.time() - t > 30 else 0; last = now
    print("answered after", round(time.time() - t)); f.mark("answered"); shot("b4"); (OUT / "bigger.txt").write_text(last, encoding="utf-8")
    f.to((960, 560), .8)
    for i in range(6): A.WheelUp(2); sleep(.9); shot(f"b5{i}")
    f.mark("top"); sleep(1)
    for i in range(6): A.WheelDown(2); sleep(1.4)
    f.mark("down"); f.end()


def manage():
    """two models on the disk, one deleted"""
    print(run("ollama pull " + MODEL).returncode)
    subprocess.Popen(["powershell", "-NoLogo", "-NoProfile", "-NoExit", "-Command", "$host.UI.RawUI.WindowTitle='PowerShell'; function prompt {'> '}; cls"], creationflags=16); sleep(5); w = win("PowerShell"); w.SetActive(); sleep(1)
    f = Film("manage"); f.mark("open", w); sleep(.6); type("ollama ls"); f.mark("ls"); key("enter"); sleep(2.5); f.mark("listed"); type("ollama rm " + MODEL); f.mark("rm"); sleep(.6); key("enter"); sleep(3); f.mark("deleted"); type("ollama ls"); key("enter"); sleep(2.5); f.mark("left"); shot("m1")
    type("ollama run " + BIG); f.mark("run"); key("enter"); t = time.time()
    while time.time() - t < 200 and BIG not in run("ollama ps").stdout: sleep(1)
    sleep(3); f.mark("ready"); type("Give me three names for a small bakery. Only the names.", .04); key("enter"); f.mark("sent"); sleep(45); f.mark("answer"); shot("m2"); type("/bye"); key("enter"); sleep(1.5); f.mark("bye"); f.end()


tidy()
for step in [globals()[x] for x in STEPS]:
    try: step()
    except BaseException as x: print("FAILED", step.__name__, repr(x)[:300]); shot("failed-" + step.__name__)
print(run("ollama --version & ollama ls"))
