"""Films a terminal. For a long answer give the pictures more rows than the film had ("rows" in OUT.json): the scene moves down over them. In the machine: python3 term.py STEPS.json OUT.json [COLS ROWS]
STEPS: list of ["type", "command"] | ["enter"] | ["until", "text that must appear", seconds] | ["quiet", seconds] | ["sleep", seconds] | ["mark", "name"] | ["key", "\\u0004"].
Only the standard library, so it runs anywhere. At home: python3 term.py --screens OUT.json assets/NAME.json (needs pyte)."""
import json, os, pty, random, re, select, struct, sys, time, fcntl, termios


def film(steps, cols, rows):
    pid, fd = pty.fork()
    if not pid:
        os.environ.update(TERM="xterm-256color", PS1="$ ", COLUMNS=str(cols), LINES=str(rows), LANG="C.UTF-8", BASH_SILENCE_DEPRECATION_WARNING="1")
        if os.environ.get("TERM_SHELL") == "zsh": os.environ["PS1"] = "%1~ %% "; os.execvp("zsh", ["zsh", "-f", "-i"])  # what a Mac shows
        os.execvp("bash", ["bash", "--norc", "--noprofile", "-i"])
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
    out, at, t0, seen = [], {}, time.time(), [""]
    def pump(s):
        end = time.time() + s; got = False
        while (left := end - time.time()) > 0:
            if select.select([fd], [], [], min(left, .05))[0]:
                try: d = os.read(fd, 65536).decode("utf8", "replace")
                except OSError: return got
                out.append([round(time.time() - t0, 3), d]); seen[0] += d; got = True
        return got
    pump(.8); os.write(fd, b"clear\n"); pump(.5); out.clear(); t0 = time.time(); out.append([0, "\x1b[H\x1b[2J$ "]); seen[0] = ""
    for k, *a in steps:
        if k == "type":
            for ch in a[0]: os.write(fd, ch.encode()); pump(random.uniform(.03, .09))
        elif k == "enter": pump(.35); seen[0] = ""; os.write(fd, b"\n")
        elif k == "key": seen[0] = ""; os.write(fd, a[0].encode())
        elif k == "until":
            end = time.time() + a[1]
            there = lambda: re.search(a[0], seen[0]) or re.search(a[0], re.sub(r"\s+", " ", re.sub(r"\x1b\[[0-9;?<>=]*[A-Za-z]", " ", seen[0])))  # a program that draws its screen puts codes between the words
            while not there() and time.time() < end: pump(.1)
            ok = bool(there()); print("until", a[0], ok, round(time.time() - t0, 1), flush=True)
        elif k == "quiet":
            while pump(a[0]): pass
        elif k == "sleep": pump(a[0])
        elif k == "mark": at[a[0]] = round(time.time() - t0, 3)
    pump(.4)
    return {"cols": cols, "rows": rows, "seconds": round(time.time() - t0, 2), "at": at, "out": out}


def screens(r):
    import pyte
    s = pyte.Screen(r["cols"], r["rows"]); st = pyte.Stream(s); L = []
    for t, d in r["out"]:
        st.feed(d); lines = []
        for y in range(r["rows"]):
            row, runs = s.buffer[y], []
            for x in range(r["cols"]):
                c = row[x]
                if c.data == "": continue
                if runs and runs[-1][1:] == [c.fg, c.bold]: runs[-1][0] += c.data
                else: runs.append([c.data, c.fg, c.bold])
            while runs and not runs[-1][0].strip(): runs.pop()
            if runs: runs[-1][0] = runs[-1][0].rstrip()
            lines.append([[a, "" if f == "default" else f, b] for a, f, b in runs])
        while lines and not lines[-1]: lines.pop()
        cur = s.cursor.y if not s.cursor.hidden else -1
        while len(lines) <= cur: lines.append([])
        if cur >= 0 and (gap := s.cursor.x - sum(len(a) for a, *_ in lines[cur])) > 0: lines[cur].append([" " * gap, "", False])
        if not L or L[-1][1:] != [lines, cur]:
            if L and t - L[-1][0] < .03: L[-1] = [L[-1][0], lines, cur]
            else: L.append([t, lines, cur])
    return {"seconds": r["seconds"], "at": r["at"], "screens": L}


if __name__ == "__main__":
    if sys.argv[1] == "--screens":
        r = screens(json.load(open(sys.argv[2]))); json.dump(r, open(sys.argv[3], "w"), ensure_ascii=False, separators=(",", ":")); print(sys.argv[3], r["seconds"], "s", len(r["screens"]), "pictures", r["at"])
    else:
        c, w = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (76, 15)
        json.dump(film(json.load(open(sys.argv[1])), c, w), open(sys.argv[2], "w"), ensure_ascii=False)
