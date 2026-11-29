# Changelog

## 0.5.0

- **`baton watch [--install]`.** On the receiver's machine, polls the remote with
  `git ls-remote` (no AI usage). When a teammate's plan usage runs out, or they hand off with
  `--wake`, it resumes their session with your own Claude, headless, in a separate worktree,
  then hands the work back as `<you>-night`. `--install` keeps it running (launchd/systemd).
- Only usage-limit handoffs (5-hour or weekly) and `--wake` ask a teammate's agent to continue.
  Context-full and pre-compact handoffs never wake anyone.
- **Safer pulls:** `pull --preview`, `baton undo`, `pull --mine`, a collision heads-up, setup
  hints (lockfiles, missing `.env` keys, names only), and a review list of risky paths. Pull backs
  up git-ignored files it would overwrite, keeps detached-HEAD commits on a backup branch, and
  refuses before stashing when the branch is checked out in another worktree.
- Refuses to push a session someone else took further (`--force` forks it).
- `baton export` writes a handoff as Markdown for any tool. `baton init --webhook` posts
  handoffs to Slack, Discord or any JSON webhook. `baton init --repo` lets sessions started
  outside a repo hand off through a default one.
- **Security:** every field of a pulled handoff is validated (no path traversal through session
  ids or `rel_cwd`); a `claude/` branch can't pose as a real handoff; titles, prompts, briefs,
  notes, commit messages and wake payloads are redacted, with many more secret shapes; common
  credential files are never sent; the privacy check covers every host; no credentials in argv
  or error messages; a teammate's text is stripped of terminal control characters and framed as
  untrusted when given to Claude; `~/.baton` is private to you.
- Snapshots use millisecond stamps. CI runs on Python 3.8 and 3.12.

## 0.4.1

- **Fails closed on privacy.** baton now refuses to push to a GitHub repo when it can't confirm
  the repo is private (for example, `gh` isn't installed or logged in). Before, it only warned.
  Set `"allow_unverified": true` in `~/.baton/config.json` to push anyway. Claude cloud
  sessions, which usually have no `gh`, still only warn.
- Local snapshots made within the same second no longer slip past the 3-per-session limit.
- Tests: the owner-only permissions check works with Linux `stat`, and the end-to-end suite
  runs correctly from inside a Claude cloud session.

## 0.4.0

- **Cloud agents.** A teammate can let your handoffs start a Claude cloud routine in their
  account, so work continues while they're asleep:
  - `baton cloud prompt` prints the routine prompt and setup steps.
  - `baton cloud add <name> --url <fire url> --token-stdin` registers it. The token goes in
    `~/.baton/secrets.json` with owner-only permissions.
  - `baton push --wake` and `baton wake <name> --note "..."` start it, and automatic 95%
    handoffs do too.
- `baton pull --cloud` gives a cloud session a briefing (brief plus the end of the
  conversation) instead of importing a transcript it can't resume.
- `baton setup --cloud` sets up a cloud run, which pushes to `claude/baton/<name>` branches.
- Handoffs without a conversation (code plus brief only) are supported, as cloud runs need them.
- Automatic handoffs reuse the last brief written for the session.
- While a cloud agent is registered, handoffs are also published on a `baton/<name>-session`
  branch. Pulls fall back to branches when hidden refs can't be fetched. Cloud mode turns on
  automatically when `CLAUDE_CODE_REMOTE=true`.
- `/baton:cloud` plugin command for both sides; it never asks for the token in chat.
- Docs and prompts use generic names: baton is for any two people sharing a repo.

## 0.3.0

- **Install from inside Claude Code.** The repo is now a plugin marketplace:
  `/plugin marketplace add leherbold-rgb/baton`, `/plugin install baton@baton`, then
  `/baton:setup`.
- **Daily handoffs stay small.** Bundles are chained per session, so each push uploads only the
  new part of the conversation. In a test, a 200 KB addition went from 712 KB to 38 KB on the
  wire.
- Conversations live in a self-repacking side store (`~/.baton/stores/`) and never touch the
  project's `.git`. Before, every push left a full copy there.
- Transcripts are stored uncompressed in git, so deltas work; git compresses them anyway.
  Subagent files are stored individually, so unchanged ones are never re-sent.
- Local backups keep the newest 3 per session and 10 per repo, under a 200 MB cap (was 30 full
  copies per repo).
- `baton setup` run non-interactively (for example by Claude) only reports iCloud repos, and never
  moves them unasked.
- Reads handoffs made by 0.2.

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
