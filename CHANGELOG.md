# Changelog

## 0.2.0

- **`baton doctor [--fix]`** finds repos that iCloud "Optimize Mac Storage" has offloaded. git
  times out in those (`unable to map index file: Operation timed out`). `--fix` moves your work
  to a clone outside iCloud. It reuses an existing clone or makes a new one on the same branch,
  rescues uncommitted changes, unpushed branches and stashes, and copies your Claude Code
  conversations and project memory with paths rewritten, so `claude --resume` works from the new
  folder. The iCloud copy is never modified. It still works when iCloud won't return
  `.git/index`: baton rebuilds the snapshot from the files on disk.
- **`baton setup`** does all of setup in one command with no required questions. It detects your
  name from `gh`, wires up Claude Code, finds iCloud repos you use Claude in and offers to fix
  them, then prints the one-line invite for your partner.
- **One-line install:** `curl -fsSL https://raw.githubusercontent.com/leherbold-rgb/baton/main/install.sh | bash`.
- **Never hangs:** every git call has a timeout. The conversation is backed up locally *before*
  any git work, so a broken repo still gets its 95% backup. Failures show in the statusline and
  as a desktop notification instead of failing silently.
- If a remote refuses `refs/baton/*`, baton falls back to a `baton/<name>-session` branch and
  remembers that choice.
- Auto-handoffs skip the push when nothing changed since the last one.
- `baton invite` and `baton update`.
- CI on macOS and Linux: unit tests plus an 85-check end-to-end suite.

## 0.1.0

- `push` / `pull` / `list` / `status` / `snapshot`: hand a Claude Code conversation and the exact
  code state (branch plus uncommitted and untracked changes) through the project's git remote.
- Statusline auto-handoff at 95% of context, 5-hour or weekly usage. PreCompact and SessionStart
  hooks. `/handoff` and `/pickup` skills.
- Secret redaction, untracked secret files left at home, refusal to push to public repos.
