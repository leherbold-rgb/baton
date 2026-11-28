#!/usr/bin/env bash
# End-to-end: two fake machines (separate HOMEs, different clone paths) sharing one bare remote.
# Leo hands off -> Eli picks up, commits, hands back -> Leo picks up. Also exercises the
# statusline auto-trigger, the SessionStart hook, install/uninstall and redaction.
set -euo pipefail

BATON="$(cd "$(dirname "$0")/.." && pwd)/baton"
T="$(mktemp -d "${TMPDIR:-/tmp}/baton-e2e.XXXXXX")"
trap 'rm -rf "$T"' EXIT
pass=0
ok()   { pass=$((pass+1)); printf '  \033[32m✓\033[0m %s\n' "$1"; }
fail() { printf '  \033[31m✗ %s\033[0m\n' "$1"; exit 1; }
check() { local msg="$1"; shift; if "$@"; then ok "$msg"; else fail "$msg"; fi; }

LEO="$T/Users/leo"; ELI="$T/Users/eli"
mkdir -p "$LEO/work" "$ELI/code"
asleo() { HOME="$LEO" GIT_CONFIG_GLOBAL=/dev/null CLAUDE_CODE_SESSION_ID= "$@"; }
aseli() { HOME="$ELI" GIT_CONFIG_GLOBAL=/dev/null CLAUDE_CODE_SESSION_ID= "$@"; }
gitc() { git -c user.name=t -c user.email=t@t -c init.defaultBranch=main "$@"; }

echo "setup"
gitc init -q --bare "$T/remote.git"
gitc clone -q "$T/remote.git" "$LEO/work/sunbreak app" 2>/dev/null
LR="$LEO/work/sunbreak app"
( cd "$LR" && printf '.env\nnode_modules/\n' > .gitignore && echo one > a.txt && echo bee > b.txt \
  && gitc add -A && gitc commit -qm init && gitc checkout -qb feature/schedule && echo two >> a.txt \
  && gitc commit -qam "wip feature" && gitc push -q -u origin feature/schedule 2>/dev/null )
gitc clone -q "$T/remote.git" "$ELI/code/sb" 2>/dev/null
ER="$ELI/code/sb"

# Leo's in-flight work: modified, deleted, new untracked, ignored secret, unignored secret
( cd "$LR" && echo three >> a.txt && rm b.txt && mkdir -p src && echo 'new' > src/new.ts \
  && echo SECRET=1 > .env && echo KEY > server.pem && mkdir -p node_modules && echo x > node_modules/junk )
LR_REAL="$(cd "$LR" && pwd -P)"; ER_REAL="$(cd "$ER" && pwd -P)"
LEO_REAL="$(cd "$LEO" && pwd -P)"; ELI_REAL="$(cd "$ELI" && pwd -P)"
before="$(cd "$LR" && git status --porcelain)"

# Fake Claude Code transcript for Leo's session
SID="11111111-2222-3333-4444-555555555555"
ENC() { python3 -c 'import re,sys;print(re.sub(r"[^A-Za-z0-9]","-",sys.argv[1]))' "$1"; }
PD="$LEO/.claude/projects/$(ENC "$LR_REAL")"
mkdir -p "$PD/$SID/subagents"
cat > "$PD/$SID.jsonl" <<EOF
{"type":"user","cwd":"$LR_REAL","sessionId":"$SID","uuid":"u1","parentUuid":null,"message":{"role":"user","content":"fix the scheduler in $LR_REAL/a.txt"}}
{"type":"assistant","cwd":"$LR_REAL","sessionId":"$SID","uuid":"a1","parentUuid":"u1","message":{"role":"assistant","content":[{"type":"text","text":"read $LEO_REAL/.zshrc and found sk-ant-api03-abcdefghijklmnopqrstuvwxyz0123456789 in env"}]}}
{"type":"ai-title","sessionId":"$SID","aiTitle":"Fix scheduler"}
EOF
echo '{"type":"assistant","cwd":"'"$LR_REAL"'","note":"subagent"}' > "$PD/$SID/subagents/agent-1.jsonl"
# a decoy session for a sibling folder with a prefix-matching name must not be picked
mkdir -p "$LEO/.claude/projects/$(ENC "$LR_REAL")-old"
echo '{"type":"user","cwd":"'"$LR_REAL"'-old","sessionId":"decoy"}' > "$LEO/.claude/projects/$(ENC "$LR_REAL")-old/decoy.jsonl"

echo "leo: push"
asleo "$BATON" init --name leo --partner eli >/dev/null
out="$(cd "$LR" && asleo "$BATON" push --note "check the cron edge case")"
echo "$out" | sed 's/^/    /'
check "push reports handoff to eli" grep -q "handed off to eli" <<<"$out"
check "leo's working tree is untouched" [ "$(cd "$LR" && git status --porcelain)" = "$before" ]
check "leo's branch didn't move" [ "$(cd "$LR" && git symbolic-ref --short HEAD)" = "feature/schedule" ]
check "unignored secret file was skipped" grep -q "server.pem" <<<"$out"
check "secret was redacted" grep -q "1 secret" <<<"$out"
check "remote has refs/baton/leo/session" git --git-dir="$T/remote.git" show-ref --verify --quiet refs/baton/leo/session
check "remote has branch baton/leo" git --git-dir="$T/remote.git" show-ref --verify --quiet refs/heads/baton/leo

echo "eli: pull"
aseli "$BATON" init --name eli --partner leo >/dev/null
info="$(cd "$ER" && aseli "$BATON" pull --info)"
check "pull --info shows brief" grep -q "cron edge case" <<<"$info"
out="$(cd "$ER" && aseli "$BATON" pull)"
echo "$out" | sed 's/^/    /'
check "eli is on leo's branch" [ "$(cd "$ER" && git symbolic-ref --short HEAD)" = "feature/schedule" ]
check "eli's HEAD == leo's HEAD" [ "$(cd "$ER" && git rev-parse HEAD)" = "$(cd "$LR" && git rev-parse HEAD)" ]
check "modified file came over" [ "$(cat "$ER/a.txt")" = "$(printf 'one\ntwo\nthree')" ]
check "deleted file is deleted" [ ! -e "$ER/b.txt" ]
check "untracked file came over" [ -f "$ER/src/new.ts" ]
check "gitignored .env stayed home" [ ! -e "$ER/.env" ]
check "unignored server.pem stayed home" [ ! -e "$ER/server.pem" ]
check "changes are uncommitted on eli's side" [ -n "$(cd "$ER" && git status --porcelain)" ]
EPD="$ELI/.claude/projects/$(ENC "$ER_REAL")"
check "transcript landed in eli's project dir" [ -f "$EPD/$SID.jsonl" ]
check "subagent transcript came along" [ -f "$EPD/$SID/subagents/agent-1.jsonl" ]
check "cwd rewritten to eli's clone" grep -q "\"cwd\":\"$ER_REAL\"" "$EPD/$SID.jsonl"
check "no leo repo paths left" bash -c "! grep -q '$LR_REAL' '$EPD/$SID.jsonl'"
check "home path rewritten" grep -q "$ELI_REAL/.zshrc" "$EPD/$SID.jsonl"
check "secret not present on eli's machine" bash -c "! grep -q 'sk-ant-api03' '$EPD/$SID.jsonl'"
check "subagent cwd rewritten" grep -q "$ER_REAL" "$EPD/$SID/subagents/agent-1.jsonl"
check "resume command printed" grep -q "claude --resume $SID" <<<"$out"

echo "eli: session-start hook injects context once"
ctx="$(aseli "$BATON" hook session-start <<<"{\"session_id\":\"$SID\",\"cwd\":\"$ER_REAL\",\"source\":\"resume\"}")"
check "hook emits additionalContext" python3 -c 'import json,sys;d=json.loads(sys.argv[1]);assert "handed over" in d["hookSpecificOutput"]["additionalContext"]' "$ctx"
again="$(aseli "$BATON" hook session-start <<<"{\"session_id\":\"$SID\",\"cwd\":\"$ER_REAL\"}")"
check "hook is one-shot" test -z "$again"

echo "eli: works, commits, hands back"
( cd "$ER" && gitc add -A && gitc commit -qm "eli: finish scheduler" && echo "eli-wip" > notes.md )
echo '{"type":"user","cwd":"'"$ER_REAL"'","sessionId":"'"$SID"'","message":{"role":"user","content":"eli was here"}}' >> "$EPD/$SID.jsonl"
out="$(cd "$ER" && aseli "$BATON" push)"
check "eli push ok" grep -q "handed off to leo" <<<"$out"

echo "leo: pulls it back"
out="$(cd "$LR" && asleo "$BATON" pull)"
echo "$out" | sed 's/^/    /'
check "leo's dirty tree was stashed, not lost" grep -q "auto-stash" <<<"$(cd "$LR" && git stash list)"
check "leo fast-forwarded to eli's commit" [ "$(cd "$LR" && git log -1 --format=%s)" = "eli: finish scheduler" ]
check "eli's uncommitted file arrived" [ "$(cat "$LR/notes.md")" = "eli-wip" ]
check "leo has eli's continuation" grep -q "eli was here" "$PD/$SID.jsonl"
check "paths are leo's again" bash -c "! grep -q '$ER_REAL' '$PD/$SID.jsonl'"
check "leo's old transcript backed up" bash -c "ls '$LEO/.baton/backups/'*/replaced/*.jsonl >/dev/null"

echo "diverged branch is refused without --force"
( cd "$ER" && git stash -u -q 2>/dev/null || true; gitc commit -q --allow-empty -m "eli only" )
( cd "$LR" && gitc commit -q --allow-empty -m "leo only" && asleo "$BATON" push >/dev/null )
if (cd "$ER" && aseli "$BATON" pull 2>"$T/err" >/dev/null); then fail "diverged pull should fail"; else ok "diverged pull refused"; fi
check "error explains why" grep -q "has commits leo doesn't have" "$T/err"
(cd "$ER" && aseli "$BATON" pull --force >/dev/null)
check "--force keeps a backup branch" bash -c "cd '$ER' && git branch --list 'baton-backup/*' | grep -q feature"

echo "statusline auto-trigger at threshold"
SJ() { printf '{"session_id":"%s","transcript_path":"%s","cwd":"%s","context_window":{"used_percentage":%s},"rate_limits":{"five_hour":{"used_percentage":%s,"resets_at":1900000000}}}' "$SID" "$PD/$SID.jsonl" "$LR_REAL" "$1" "$2"; }
rm -f "$LEO/.baton/state/$SID.json"
line="$(cd "$LR" && SJ 40 50 | asleo "$BATON" statusline)"
check "statusline shows ctx and 5h" grep -q "ctx 40%" <<<"$line"
check "no trigger below threshold" bash -c "! grep -q -- '--auto' '$LEO/.baton/baton.log' 2>/dev/null"
line="$(cd "$LR" && SJ 96 50 | asleo "$BATON" statusline)"
check "statusline says handing off" grep -q "handing off" <<<"$line"
for _ in $(seq 1 50); do grep -q "handed off" "$LEO/.baton/baton.log" 2>/dev/null && break; sleep 0.2; done
check "background push ran" grep -q "handed off to eli" "$LEO/.baton/baton.log"
n1="$(grep -c -- '--auto' "$LEO/.baton/baton.log")"
(cd "$LR" && SJ 97 50 | asleo "$BATON" statusline >/dev/null)
check "doesn't re-fire while still above" [ "$(grep -c -- '--auto' "$LEO/.baton/baton.log")" = "$n1" ]
check "remote meta records usage" bash -c "git --git-dir='$T/remote.git' cat-file blob refs/baton/leo/session:meta.json | grep -q context-96"

echo "efficiency: deltas, no project-repo bloat, capped backups"
blob="$(git --git-dir="$T/remote.git" rev-parse refs/baton/leo/session:session.jsonl)"
check "conversation blob is not in leo's project .git" bash -c "! git -C '$LR' cat-file -e $blob 2>/dev/null"
check "it lives in the side store" bash -c "ls -d '$LEO/.baton/stores/'*.git >/dev/null"
check "repeat pushes are chained (delta upload)" git --git-dir="$T/remote.git" cat-file -e "refs/baton/leo/session^"
echo '{"type":"user","cwd":"'"$LR_REAL"'","sessionId":"'"$SID"'","message":{"role":"user","content":"one more line"}}' >> "$PD/$SID.jsonl"
out="$(cd "$LR" && asleo "$BATON" push 2>&1)"
check "push reports only the new part was sent" grep -q "only what's new" <<<"$out"
for i in $(seq 1 12); do (cd "$LR" && asleo "$BATON" snapshot --reason "cap$i" >/dev/null); done
check "only the newest 3 snapshots per session are kept" [ "$(ls -d "$LEO/.baton/backups/$(ls "$LEO/.baton/backups" | grep '^sunbreak' | head -1)/"[0-9]*-11111111 | wc -l)" -le 3 ]

echo "install / uninstall keep existing settings"
mkdir -p "$LEO/.claude"
echo '{"statusLine":{"type":"command","command":"echo mine"},"hooks":{"SessionStart":[{"hooks":[{"type":"command","command":"other-tool hook"}]}]}}' > "$LEO/.claude/settings.json"
asleo "$BATON" install >/dev/null
check "statusline replaced by baton" grep -q "statusline" "$LEO/.claude/settings.json"
check "other hooks preserved" grep -q "other-tool hook" "$LEO/.claude/settings.json"
check "skills written" [ -f "$LEO/.claude/skills/handoff/SKILL.md" ]
line="$(SJ 10 10 | asleo "$BATON" statusline)"
check "old statusline chained in front" grep -q "^mine" <<<"$line"
asleo "$BATON" install >/dev/null
check "install is idempotent" [ "$(grep -c 'hook session-start' "$LEO/.claude/settings.json")" = 1 ]
asleo "$BATON" uninstall >/dev/null
check "uninstall restores old statusline" grep -q '"echo mine"' "$LEO/.claude/settings.json"
check "uninstall keeps other hooks" grep -q "other-tool hook" "$LEO/.claude/settings.json"
check "uninstall removes baton hooks" bash -c "! grep -q 'baton' '$LEO/.claude/settings.json'"


# ---------------------------------------------------------------- v0.2: iCloud, timeouts, fallback, setup
mksession() {  # mksession <home> <cwd> <sid>
  local d="$1/.claude/projects/$(ENC "$2")"; mkdir -p "$d"
  printf '{"type":"user","cwd":"%s","sessionId":"%s","message":{"role":"user","content":"work in %s/a.txt"}}\n' "$2" "$3" "$2" > "$d/$3.jsonl"
}

echo "iCloud: doctor detects offloaded git files"
IC="$LEO/Documents/sb-icloud"; gitc clone -q -b feature/schedule "$T/remote.git" "$IC" 2>/dev/null
CLEAN="$LEO/code/sb-clean"; gitc clone -q -b feature/schedule "$T/remote.git" "$CLEAN" 2>/dev/null
( cd "$IC" && echo stashed > s.txt && git add s.txt && gitc stash -q -m "old experiment" \
  && gitc checkout -q -b unpushed && gitc commit -q --allow-empty -m "never pushed" && git checkout -q feature/schedule \
  && echo rescued > rescued.txt && echo changed >> a.txt )
IC_REAL="$(cd "$IC" && pwd -P)"; CLEAN_REAL="$(cd "$CLEAN" && pwd -P)"
ICSID="aaaaaaaa-0000-0000-0000-00000000000a"; mksession "$LEO" "$IC_REAL" "$ICSID"
mkdir -p "$LEO/.claude/projects/$(ENC "$IC_REAL")/memory"; echo "notes about $IC_REAL" > "$LEO/.claude/projects/$(ENC "$IC_REAL")/memory/MEMORY.md"
icloud() { BATON_FAKE_DATALESS="$IC_REAL/.git" BATON_FAKE_ICLOUD="$IC_REAL" "$@"; }
if out="$(icloud asleo "$BATON" doctor --path "$IC" 2>&1)"; then fail "doctor should exit 1 on an iCloud repo"; fi
check "doctor reports offloaded git files" grep -q "offloaded" <<<"$out"
check "doctor suggests --fix" grep -q "doctor --fix" <<<"$out"

echo "iCloud: --fix rescues work + sessions into the existing clone"
out="$(icloud asleo "$BATON" doctor --fix --path "$IC" 2>&1)" || { echo "$out"; fail "doctor --fix failed"; }; echo "$out" | sed 's/^/    /'
check "found the existing clone" grep -q "existing clone" <<<"$out"
check "uncommitted file rescued" [ "$(cat "$CLEAN/rescued.txt" 2>/dev/null)" = rescued ]
check "modified file rescued" grep -q changed "$CLEAN/a.txt"
check "rescued as uncommitted changes" [ -n "$(cd "$CLEAN" && git status --porcelain)" ]
check "no temp ref left behind" bash -c "! (cd '$CLEAN' && git show-ref | grep -q baton-rescue/wip)"
CPD="$LEO/.claude/projects/$(ENC "$CLEAN_REAL")"
check "session migrated" [ -f "$CPD/$ICSID.jsonl" ]
check "session cwd points at the clean clone" grep -q "\"cwd\":\"$CLEAN_REAL\"" "$CPD/$ICSID.jsonl"
check "project memory copied + rewritten" grep -q "$CLEAN_REAL" "$CPD/memory/MEMORY.md"
check "stash carried over" bash -c "cd '$CLEAN' && git stash list | grep -q 'old experiment'"
check "unpushed branch carried over" bash -c "cd '$CLEAN' && git show-ref --verify --quiet refs/heads/unpushed"
check "iCloud copy left untouched" [ -f "$IC/rescued.txt" ]
check "original session left in place" [ -f "$LEO/.claude/projects/$(ENC "$IC_REAL")/$ICSID.jsonl" ]

echo "iCloud: --fix into a busy clone saves work on a rescue branch instead"
( cd "$IC" && echo more > more.txt )
out="$(icloud asleo "$BATON" doctor --fix --path "$IC" 2>&1)" || { echo "$out"; fail "busy --fix failed"; }
check "busy clone gets a baton-rescue branch" grep -q "baton-rescue/" <<<"$out"
check "re-running doesn't duplicate the stash" [ "$(cd "$CLEAN" && git stash list | grep -c 'old experiment')" = 1 ]
check "rescue branch holds the work" bash -c "cd '$CLEAN' && git show \$(git branch --list 'baton-rescue/*' --format='%(refname:short)' | head -1):more.txt | grep -q more"

echo "iCloud: --fix --to clones fresh when there's no clone"
out="$(icloud asleo "$BATON" doctor --fix --path "$IC" --to "$LEO/fresh/sb" 2>&1)" || { echo "$out"; fail "--to failed"; }
check "fresh clone created with the work" [ -f "$LEO/fresh/sb/more.txt" ]

echo "stuck git index: snapshot rebuilt from the files on disk, offloaded files left alone"
NI="$LEO/Documents/noindex"; gitc clone -q -b feature/schedule "$T/remote.git" "$NI" 2>/dev/null
( cd "$NI" && mkdir old && echo keep > old/y && echo bye > gone.txt && gitc add -A && gitc commit -qm "local stuff" \
  && echo edit >> a.txt && echo new > fresh.txt && echo SECRET=1 > .env && rm gone.txt )
NI_REAL="$(cd "$NI" && pwd -P)"
out="$(BATON_FAKE_DATALESS="$NI_REAL/.git/index:$NI_REAL/old" BATON_FAKE_ICLOUD="$NI_REAL" asleo "$BATON" doctor --fix --path "$NI" --to "$LEO/rescued/ni" 2>&1)" || { echo "$out"; fail "no-index fix failed"; }
R="$LEO/rescued/ni"
check "says the index was stuck" grep -q "assumed unchanged" <<<"$out"
check "edited file rescued" grep -q edit "$R/a.txt"
check "new file rescued" [ -f "$R/fresh.txt" ]
check "deleted file stays deleted" [ ! -e "$R/gone.txt" ]
check "offloaded folder kept from HEAD" [ "$(cat "$R/old/y")" = keep ]
check "ignored .env not carried" [ ! -e "$R/.env" ]

echo "hung git: conversation still backed up, statusline shows the error"
mkdir -p "$T/fakebin"; REALGIT="$(command -v git)"
printf '#!/bin/bash\n[ "$1" = add ] && sleep 5\nexec "%s" "$@"\n' "$REALGIT" > "$T/fakebin/git"; chmod +x "$T/fakebin/git"
nb="$(ls -td "$LEO/.baton/backups/"*/[0-9]* | head -1)"; sleep 1
if (cd "$LR" && PATH="$T/fakebin:$PATH" BATON_GIT_TIMEOUT=1 asleo "$BATON" push >/dev/null 2>"$T/err"); then fail "hung git should fail"; fi
check "error points at doctor --fix" grep -q "doctor --fix" "$T/err"
check "a new local backup was still written" [ "$(ls -td "$LEO/.baton/backups/"*/[0-9]* | head -1)" != "$nb" ]
line="$(SJ 50 50 | asleo "$BATON" statusline)"
check "statusline flags the failure" grep -q "baton doctor" <<<"$line"

echo "remote that refuses refs/baton/* -> branch fallback"
gitc init -q --bare "$T/strict.git"
printf '#!/bin/bash\nwhile read o n r; do case "$r" in refs/baton/*) echo "deny updating a hidden ref" >&2; exit 1;; esac; done\n' > "$T/strict.git/hooks/pre-receive"
chmod +x "$T/strict.git/hooks/pre-receive"
SA="$LEO/code/strict-a"; SB="$ELI/code/strict-b"
gitc clone -q "$T/strict.git" "$SA" 2>/dev/null; ( cd "$SA" && echo x > x && gitc add -A && gitc commit -qm i && git push -q origin HEAD:main 2>/dev/null )
gitc clone -q "$T/strict.git" "$SB" 2>/dev/null
SA_REAL="$(cd "$SA" && pwd -P)"; mksession "$LEO" "$SA_REAL" "bbbbbbbb-0000-0000-0000-00000000000b"
BATON_HOME="$T/bh-a" asleo "$BATON" init --name leo >/dev/null; BATON_HOME="$T/bh-b" aseli "$BATON" init --name eli >/dev/null
BATON_HOME="$T/bh-a" asleo "$BATON" init --name leo >/dev/null; BATON_HOME="$T/bh-b" aseli "$BATON" init --name eli >/dev/null
out="$(cd "$SA" && BATON_HOME="$T/bh-a" asleo "$BATON" push --to eli 2>&1)" || { echo "$out"; fail "strict push failed"; }
echo "$out" | sed "s/^/    /"; check "fell back to a session branch" grep -q "using branch" <<<"$out"
check "remote has baton/leo-session" git --git-dir="$T/strict.git" show-ref --verify --quiet refs/heads/baton/leo-session
check "fallback mode remembered" grep -q '"branch"' "$T/bh-a/config.json"
info="$(cd "$SB" && BATON_HOME="$T/bh-b" aseli "$BATON" pull --info 2>&1)" || { echo "$info"; fail "strict pull failed"; }
check "eli reads the branch-mode handoff" grep -q "from     leo" <<<"$info"

echo "setup: one command, no questions, fixes iCloud repos, prints invite"
NB="$T/Users/newbie"; mkdir -p "$NB/Documents"
gitc clone -q -b feature/schedule "$T/remote.git" "$NB/Documents/proj" 2>/dev/null
NB_REAL="$(cd "$NB/Documents/proj" && pwd -P)"; mksession "$NB" "$NB_REAL" "cccccccc-0000-0000-0000-00000000000c"
out="$(HOME="$NB" GIT_CONFIG_GLOBAL=/dev/null BATON_FAKE_ICLOUD="$NB_REAL" "$BATON" setup --name newbie --yes </dev/null 2>&1)" || { echo "$out"; fail "setup failed"; }
echo "$out" | sed 's/^/    /'
check "setup installed hooks" grep -q "hook session-start" "$NB/.claude/settings.json"
check "setup found the iCloud repo" grep -q "live in iCloud" <<<"$out"
check "setup moved it to ~/code" [ -f "$NB/.claude/projects/$(ENC "$(cd "$NB" && pwd -P)/code/proj")/cccccccc-0000-0000-0000-00000000000c.jsonl" ]
check "setup prints the invite line" grep -q "bash -s -- --partner newbie" <<<"$out"

printf '\n\033[32mall %d checks passed\033[0m\n' "$pass"
