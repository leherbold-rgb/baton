#!/usr/bin/env bash
# Weekly in CI: do the newest Gemini CLI and Codex still accept the sessions baton writes for them?
# Their session formats are internal and change without notice; this is the early warning.
set -uo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d "${TMPDIR:-/tmp}/baton-compat.XXXXXX")"
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/home" "$T/proj" && (cd "$T/proj" && git init -q)
SID="33333333-cccc-4ddd-8eee-000000000003"
HOME="$T/home" python3 - "$HERE" "$T/proj" "$SID" <<'PY'
import sys
sys.path.insert(0, sys.argv[1])
import baton_cli as b
from pathlib import Path
root, sid = Path(sys.argv[2]).resolve(), sys.argv[3]
turns = b.prepare_turns([{"role": "user", "text": "add a retry to the uploader", "tools": [], "ts": None},
                         {"role": "assistant", "text": "Added it.", "tools": [{"name": "shell", "input": "pytest -q", "output": "2 passed"}], "ts": None}],
                        b.CONVERTED_NOTE % ("leo", "Claude Code"))
d = b.gemini_chats_dir(root)
d.mkdir(parents=True, exist_ok=True)
(d / ("session-2026-12-10T12-00-%s.jsonl" % sid[:8])).write_text(b.gemini_session_text(turns, sid, root))
p = b.codex_session_path(sid)
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text(b.codex_session_text(turns, sid, str(root)))
PY
rc=0
echo "gemini $(HOME="$T/home" gemini --version 2>/dev/null)"
out="$(cd "$T/proj" && HOME="$T/home" GEMINI_API_KEY=not-a-real-key gemini --list-sessions 2>&1)"
echo "$out" | tail -3
if grep -q "$SID" <<<"$out"; then echo "ok: gemini lists the session baton wrote"; else echo "FAIL: gemini doesn't list it"; rc=1; fi

if ! v="$(HOME="$T/home" codex --version 2>&1)"; then
  echo "WARN: codex didn't start, so its session format wasn't checked:"; echo "$v" | head -8; exit $rc
fi
echo "$v"
# No offline way to list Codex sessions, so this only reports: a resume that gets as far as the model (and fails on the
# fake key) loaded the file; "no session"/"not found" means the format moved.
out="$(cd "$T/proj" && HOME="$T/home" CODEX_API_KEY=not-a-real-key OPENAI_API_KEY=not-a-real-key perl -e 'alarm 120; exec @ARGV' codex exec --skip-git-repo-check resume "$SID" "reply OK" 2>&1)"
echo "$out" | grep -v '^\s*at ' | head -12
if grep -qiE "no (saved )?session|not found|failed to (load|parse|read)" <<<"$out"; then echo "WARN: codex may not have loaded the session"; fi
exit $rc
