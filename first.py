"""What works here: the size of the screen, the size of the letters, the camera, the browser."""
from hand import *
import subprocess, time
size(1920, 1080); sleep(2); scale(2); sleep(3); shot("desk")
subprocess.Popen('start msedge --no-first-run --start-maximized https://ollama.com/download/windows', shell=True); sleep(12); shot("edge"); tree(depth=16, most=200)
f = Film("t"); d = find("Download for Windows"); f.mark("dl", d); f.to(d); f.sleep = sleep(1); f.end(); shot("after")
