#!/usr/bin/env python3
"""Record a real `baton try --fast` run into try.cast (asciicast v2), for render.py.

    python3 docs/demo/record.py          # writes docs/demo/try.cast
    python3 docs/demo/render.py          # writes docs/demo/try.svg from it

Stdlib only. baton runs from this checkout under a pty (so it sees a terminal, like a person would), with a
throwaway HOME, BATON_HOME and TMPDIR that are deleted afterwards: your own ~/.baton, keys and AI history are
never read or written. USER is set to "me", which `baton try` shows as "you". `baton` is kept off PATH so the
run ends the way it does for someone trying it with uvx.
"""
import json
import os
import pty
import select
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
COLS, ROWS = 100, 40


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "try.cast"
    tmp = Path(tempfile.mkdtemp(prefix="bd-", dir="/tmp")).resolve()      # short paths read better
    try:
        home, temp = tmp / "home", tmp / "t"
        home.mkdir()
        temp.mkdir()
        bindir = tmp / "bin"       # git and age only, so no installed baton is found
        bindir.mkdir()
        for tool in ("git", "age", "age-keygen"):
            if shutil.which(tool):
                os.symlink(shutil.which(tool), str(bindir / tool))
        env = {"HOME": str(home), "BATON_HOME": str(home / ".baton"), "TMPDIR": str(temp), "USER": "me",
               "PATH": "%s:/usr/bin:/bin" % bindir, "LANG": os.environ.get("LANG", "en_US.UTF-8"),
               "TERM": "xterm-256color", "COLUMNS": str(COLS), "LINES": str(ROWS)}
        argv = [sys.executable, str(REPO / "baton"), "try", "--fast"]
        master, slave = pty.openpty()
        t0 = time.monotonic()
        p = subprocess.Popen(argv, cwd=str(tmp), env=env, stdin=slave, stdout=slave, stderr=slave, close_fds=True)
        os.close(slave)
        events = [[0.0, "o", "$ baton try --fast\r\n"]]
        while True:
            r, _, _ = select.select([master], [], [], 0.1)
            if r:
                try:
                    data = os.read(master, 65536)
                except OSError:
                    data = b""
                if not data:
                    break
                events.append([round(time.monotonic() - t0, 4), "o", data.decode("utf-8", "replace")])
            elif p.poll() is not None:
                break
        code = p.wait()
        os.close(master)
        leftovers = sorted(str(x.relative_to(tmp)) for x in list(home.iterdir()) + list(temp.iterdir()))
        if code != 0 or leftovers:
            sys.exit("baton try failed (exit %d) or left files behind: %s" % (code, leftovers))
    finally:
        shutil.rmtree(str(tmp), ignore_errors=True)
    head = {"version": 2, "width": COLS, "height": ROWS, "timestamp": int(time.time()),
            "command": "baton try --fast", "env": {"TERM": "xterm-256color"}}
    with open(str(out), "w", encoding="utf-8") as f:
        f.write(json.dumps(head) + "\n")
        for e in events:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    print("wrote %s: %d events, %.1fs" % (out, len(events), events[-1][0]))


if __name__ == "__main__":
    main()
