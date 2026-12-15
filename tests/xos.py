#!/usr/bin/env python3
"""Cross-OS handoffs, one real machine per CI job. The shared bare repo and each pretend person's home travel between
jobs as one tarball (an Actions artifact), so a Windows job and a Linux job really hand off to each other.

  xos.py STATE init    NAME PARTNER           # the receiver-to-be: make the shared repo, set up, publish its key
  xos.py STATE send    NAME PARTNER           # write a Claude Code conversation + uncommitted work, push to PARTNER
  xos.py STATE receive NAME PARTNER [--reply] # pull PARTNER's handoff and check it; --reply: continue and hand back

STATE is a folder holding state.tgz (read if there, always written). Stdlib only; runs on Windows, macOS and Linux.
"""
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

BATON = Path(__file__).resolve().parent.parent / "baton"
X = Path(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir()).resolve() / "baton-xos"
SID = "5e550000-aaaa-4bbb-8ccc-0000000000a1"
SEP = "\\" if os.name == "nt" else "/"
FAILS = []


def payload(name):
    """The uncommitted work NAME leaves behind: an edit to a tracked file and a new file, UTF-8 with LF line ends."""
    return {"src/app.py": ("print('hello from %s')\nprint('café ✓')\n" % name).encode("utf-8"),
            "docs/%s-notes.txt" % name: ("%s was here: naïve – 日本語 – ✓\nsecond line\n\nlast\n" % name).encode("utf-8")}


def check(what, ok):
    print("  %s  %s" % ("ok  " if ok else "FAIL", what), flush=True)
    if not ok:
        FAILS.append(what)


def rmtree(p):
    def retry(func, path, _):
        os.chmod(path, 0o700)
        func(path)
    shutil.rmtree(str(p), onerror=retry) if p.exists() else None


def run(cmd, cwd, env, ok=True):
    p = subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = p.stdout + p.stderr
    if ok and p.returncode:
        print(out)
        sys.exit("%s failed (%d)" % (" ".join(map(str, cmd[:3])), p.returncode))
    return out


def machine(name):
    h = X / name
    h.mkdir(parents=True, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE_CODE_", "BATON_", "GIT_"))}
    env.update(HOME=str(h), USERPROFILE=str(h), BATON_HOME=str(h / ".baton"), CLAUDE_CONFIG_DIR=str(h / ".claude"),
               CODEX_HOME=str(h / ".codex"), BATON_GEMINI_HOME=str(h / ".gemini"), APPDATA=str(h / "AppData"),
               BATON_NO_NOTIFY="1", BATON_NOT_BUSY="1", BATON_ENCRYPT="required", GIT_TERMINAL_PROMPT="0",
               GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL="%s@example.com" % name,
               GIT_COMMITTER_NAME=name, GIT_COMMITTER_EMAIL="%s@example.com" % name)
    return h, env


def baton(env, cwd, *args, ok=True):
    out = run([sys.executable, str(BATON)] + list(args), cwd, env, ok)
    print("    " + "\n    ".join(out.strip().splitlines()[-12:]))
    return out


def git(env, cwd, *args):
    return run(["git"] + list(args), cwd, env).strip()


def toplevel(env, repo):
    return Path(git(env, repo, "rev-parse", "--show-toplevel")).resolve()     # what baton calls the repo root


def encode_project(path):
    return re.sub(r"[^A-Za-z0-9]", "-", str(path))


def load_facts():
    f = X / "facts.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def save_facts(facts, name, env, repo):
    facts[name] = {"os": platform.system(), "root": str(toplevel(env, repo)), "home": str(X / name), "sep": SEP,
                   "init": (facts.get(name) or {}).get("init")}
    (X / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


def row(kind, root, text, tool=None, n=1):
    content = text if kind == "user" else [{"type": "text", "text": text}] + ([tool] if tool else [])
    return {"type": kind, "cwd": str(root), "sessionId": SID, "uuid": "%s-%d" % (kind, n), "parentUuid": None,
            "timestamp": "2026-12-14T10:00:%02dZ" % n, "message": {"role": kind, "content": content}}


def turns(name, root, home):
    """Rows NAME's Claude Code writes there, with that OS's paths, plus the text the receiver should find."""
    app = SEP.join([str(root), "src", "app.py"])
    rows = [row("user", root, "Fix the greeting in %s and leave %s%s.bashrc alone (secret word: otter-%s)"
                % (app, home, SEP, name), n=1),
            row("assistant", root, "Editing it.", {"type": "tool_use", "id": "t-%s" % name, "name": "Edit",
                                                   "input": {"file_path": app, "old_string": "a", "new_string": "b"}}, 2)]
    if SEP == "\\":     # Claude Code on Windows runs Bash in Git Bash, so commands carry C:/... paths too
        rows.append(row("assistant", root, "Running it.", {"type": "tool_use", "id": "b-%s" % name, "name": "Bash",
                    "input": {"command": "cd %s && python src/app.py" % str(root).replace("\\", "/")}}, 3))
    return rows


def transcript(env):
    hits = list((Path(env["CLAUDE_CONFIG_DIR"]) / "projects").glob("*/%s.jsonl" % SID))
    return hits


def push_checks(out, name, partner):
    check("the push is encrypted for %s" % partner, "only %s and %s can read" % (name, partner) in out
          or "only %s and %s can read" % (partner, name) in out)
    blobs = git(None, X, "--git-dir", str(X / "remote.git"), "ls-tree", "-r", "--name-only",
                "refs/baton/%s/session" % name).split()
    check("the shared repo holds only ciphertext of the conversation",
          any(b.endswith(".age") for b in blobs) and "session.jsonl" not in blobs)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # Windows' console default is cp1252
    state, mode, name, partner = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3], sys.argv[4]
    reply = "--reply" in sys.argv
    rmtree(X)
    X.mkdir(parents=True)
    if (state / "state.tgz").exists():
        with tarfile.open(str(state / "state.tgz")) as t:
            t.extractall(str(X), **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
    h, env = machine(name)
    print("%s on %s (%s), python %s, %s" % (name, platform.system(), X, platform.python_version(),
                                           run(["git", "--version"], X, env).strip()))
    print("core.autocrlf here: %r" % run(["git", "config", "--get", "core.autocrlf"], X, env, ok=False).strip())
    facts = load_facts()
    repo = h / ("src" if mode == "init" or (mode == "receive" and name in facts and facts[name].get("init")) else "code") / "app"

    if mode == "init":
        git(env, X, "init", "-q", "--bare", "-b", "main", str(X / "remote.git"))
        git(env, X, "clone", "-q", str(X / "remote.git"), str(repo))
        (repo / "src").mkdir()
        (repo / "src" / "app.py").write_bytes(b"print('hi')\n")
        git(env, repo, "add", "-A")
        git(env, repo, "commit", "-qm", "start")
        git(env, repo, "push", "-q", "origin", "HEAD:main")
        baton(env, repo, "setup", "--name", name, "--partner", partner, "--yes")
        baton(env, repo, "lend", partner, "--runs-per-day", "50")      # publishes this machine's key on the repo
        check("%s's key is on the shared repo" % name,
              bool(git(env, X, "--git-dir", str(X / "remote.git"), "for-each-ref", "refs/baton/%s/policy" % name)))
        save_facts(facts, name, env, repo)
        facts[name]["init"] = True

    elif mode == "send":
        git(env, X, "clone", "-q", str(X / "remote.git"), str(repo))
        baton(env, repo, "setup", "--name", name, "--partner", partner, "--yes")
        root = toplevel(env, repo)
        proj = Path(env["CLAUDE_CONFIG_DIR"]) / "projects" / encode_project(root)
        proj.mkdir(parents=True)
        rows = turns(name, root, X / name)
        (proj / ("%s.jsonl" % SID)).write_bytes("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode())
        for rel, data in payload(name).items():
            (repo / rel).parent.mkdir(parents=True, exist_ok=True)
            (repo / rel).write_bytes(data)
        push_checks(baton(env, repo, "push", "--to", partner, "--yes", "--note", "over to you"), name, partner)
        save_facts(facts, name, env, repo)

    elif mode == "receive":
        if not repo.exists():
            git(env, X, "clone", "-q", str(X / "remote.git"), str(repo))
        baton(env, repo, "pull", "--from", partner, "--no-launch", "--no-verify")
        root, home, them = toplevel(env, repo), X / name, facts[partner]
        print("  %s's checkout was %s; this one is %s" % (partner, them["root"], root))
        crlf = os.name == "nt" and run(["git", "config", "--get", "core.autocrlf"], repo, env, ok=False).strip() == "true"
        senders, seen = [partner] + ([name] if name in facts and not facts[name].get("init") else []), set()
        for who in senders:
            for rel, data in payload(who).items():
                if rel in seen:         # a later sender changed it again
                    continue
                seen.add(rel)
                want = data.replace(b"\n", b"\r\n") if crlf else data
                got = (repo / rel).read_bytes() if (repo / rel).exists() else None
                check("%s's %s arrived %s" % (who, rel, "with CRLF line ends, as core.autocrlf=true here asks (the "
                                               "default of Git for Windows; byte for byte otherwise)" if crlf else
                                               "byte for byte"), got == want)
        hits = transcript(env)
        check("the conversation is in this Claude Code's projects folder", len(hits) == 1)
        if not hits:
            sys.exit(1)
        f = hits[0]
        check("in the folder Claude Code uses for this checkout (%s)" % f.parent.name,
              f.parent.name == encode_project(root))
        raw = f.read_bytes()
        check("no CRLF in the JSONL", b"\r" not in raw)
        rows = [json.loads(x) for x in raw.decode("utf-8").splitlines() if x.strip()]
        text = json.dumps(rows, ensure_ascii=False)
        check("it decrypted: %s's words are readable" % partner, "otter-%s" % partner in text)
        check("every cwd is this checkout", all(r.get("cwd") == str(root) for r in rows if "cwd" in r))
        app = SEP.join([str(root), "src", "app.py"])
        said = [r["message"]["content"] for r in rows if r["type"] == "user"]
        tools = [c["input"] for r in rows if r["type"] == "assistant" for c in r["message"]["content"]
                 if c.get("type") == "tool_use"]
        print("    first prompt here: %s" % (said[0] if said else None))
        check("paths in the prompts point at %s, in this OS's form" % app, all(app in s for s in said) and said)
        check("so does the bashrc path (%s%s.bashrc)" % (home, SEP),
              all("%s%s.bashrc" % (home, SEP) in s for s in said))
        check("and the Edit tool's file_path", all(t.get("file_path") == app for t in tools if "file_path" in t))
        for t in tools:
            if "command" in t:
                check("a Git Bash command's C:/ path became %s" % root, "cd %s &&" % root in t["command"])
        for who, m in facts.items():
            if who != name:
                for form in {m["root"], m["root"].replace("\\", "/"), m["home"], m["home"].replace("\\", "/")}:
                    check("no %s path left (%s)" % (who, form), form not in text)
        if reply:
            more = turns(name, root, home)
            for r in more:
                r["uuid"] += "-" + name
            with open(str(f), "ab") as fh:
                fh.write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in more).encode())
            for rel, data in payload(name).items():
                (repo / rel).parent.mkdir(parents=True, exist_ok=True)
                (repo / rel).write_bytes(data)
            # the first sender's key came with their handoff, so the hand-back is encrypted to it
            push_checks(baton(env, repo, "push", "--to", partner, "--yes", "--note", "back to you"), name, partner)
        save_facts(facts, name, env, repo)

    (X / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    state.mkdir(parents=True, exist_ok=True)
    with tarfile.open(str(state / "state.tgz"), "w:gz") as t:
        for p in sorted(X.iterdir()):
            t.add(str(p), arcname=p.name)
    if FAILS:
        sys.exit("%d check(s) failed:\n  %s" % (len(FAILS), "\n  ".join(FAILS)))
    print("xos %s %s: all good" % (mode, name))


if __name__ == "__main__":
    main()
