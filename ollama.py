"""Ollama on a Windows that has never seen it: from the web page to an answer without the internet."""
from hand import *
tidy(); shot("0-desk")
subprocess.Popen('start msedge --no-first-run --start-maximized --force-renderer-accessibility about:blank', shell=True); sleep(6)
f = Film("get"); f.mark("start"); f.click(find("Address and search bar", kind="Edit")); type("ollama.com", .09); sleep(.4); key("enter"); d = find("^Download$", kind="Hyperlink"); f.mark("home"); sleep(1.5); f.mark("download", d); f.click(d)
d = find("Download for Windows"); sleep(1); f.mark("page", d); shot("1-page"); tree(find("Ollama", kind="Document"), most=60); f.click(d); f.mark("clicked"); sleep(3); shot("2-loading")
o = find("Open file", wait=240); f.mark("here", o); shot("3-here"); f.click(o); f.mark("opened"); w = find("Install", kind="Button", wait=60); sleep(1); f.mark("setup", w); shot("4-setup"); tree(w.GetTopLevelControl()); f.click(w); f.mark("install")
t = time.time()
while time.time() - t < 240 and subprocess.run('tasklist /fi "imagename eq ollama app.exe"', shell=True, capture_output=True, text=True).stdout.count("ollama app") == 0: sleep(1)
f.mark("running"); sleep(8); f.mark("app"); shot("5-app"); f.end()
for w in A.GetRootControl().GetChildren(): print(w.ControlTypeName, repr(w.Name), w.ClassName, w.BoundingRectangle)
w = next((w for w in A.GetRootControl().GetChildren() if (w.Name or "").strip().lower() == "ollama"), None); print("window", w); tree(w, depth=30) if w else None
print(subprocess.run("where ollama & ollama --version & ollama ls", shell=True, capture_output=True, text=True))
