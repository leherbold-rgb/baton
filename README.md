# baton

Hand a live Claude Code session to a teammate, conversation and code, and take it back where they left off.

```
your laptop                          your git remote                       their laptop
───────────                          ───────────────                       ────────────
claude session  ──┐                                                    ┌──▶ claude --resume <same id>
                  ├─ baton push ─▶  refs/baton/you/session  ─ baton pull ─┤    (full history, paths fixed)
working tree    ──┘                 branch baton/you                      └──▶ same branch, same uncommitted
(+ untracked)                       (WIP snapshot)                              changes, ready to keep going
```

It works for any two people (or more) who share a git repo. When you run out of context or plan
usage, or just have to leave, your teammate picks up the *same conversation* with the *same
uncommitted work* on their own machine and account. When they're done, they hand it back the same
way. If they're asleep, baton can start *their Claude cloud agent* to keep going until morning.

- **One conversation.** The transcript, including subagents, is moved into the other person's
  `~/.claude/projects` with every absolute path rewritten for their clone. `claude --resume` and
  the VS Code extension's past-conversations list both pick it up. Resuming appends to the same
  session, so a round trip stays one thread.
- **Exact code state.** Same branch, same HEAD, plus modified, deleted and untracked files,
  restored as uncommitted changes. The snapshot is built from a throwaway index, so your own
  working tree is never touched.
- **Auto-handoff at 95%.** The statusline watches context-window use and your 5-hour and weekly
  plan limits. When one crosses the threshold, baton hands off in the background. It also runs
  right before auto-compaction.
- **Cloud agents.** Your teammate can let your handoffs start a Claude cloud routine in their
  account, so work continues while they sleep and is waiting on a branch in the morning.
- **No server.** Everything goes through the project's existing git remote.
- **iCloud-proof.** `baton doctor --fix` moves a repo that iCloud has offloaded into a healthy
  clone, along with its conversations and uncommitted work.
- **Careful with secrets.** API keys and tokens are scrubbed from transcripts before they leave
  your machine. Untracked `.env`, `*.pem` and `*.key` files are never sent. baton refuses to push
  to a GitHub repo unless it can confirm the repo is private.

## Install

**From inside Claude Code** (terminal or VS Code), as a plugin:

```
/plugin marketplace add leherbold-rgb/baton
/plugin install baton@baton
/baton:setup
```

Add `--partner <their-name>` if you like. It's optional: `baton pull` takes the newest handoff
from anyone else on the repo.

**Or from any terminal**, in one line (in Claude Code, type `!` first to run it as a shell command):

```bash
curl -fsSL https://raw.githubusercontent.com/leherbold-rgb/baton/main/install.sh | bash
```

Either way, that's the whole setup. It installs `baton` to `~/.baton/app`, links it into `~/.local/bin`, and
runs `baton setup`, which:

- takes your name from your GitHub login (or `--name`),
- wires up Claude Code: the statusline, a `PreCompact` and a `SessionStart` hook, and the
  `/handoff` and `/pickup` skills (your `settings.json` is backed up first, and an existing
  statusline is kept),
- checks every repo you've used Claude Code in and offers to move any that live in iCloud,
- prints the one line to send your teammate (`baton invite` prints it again).

Restart Claude Code or reload the VS Code window afterwards. Both of you need push access to the
project repo. Requires git and Python 3.8+ (both ship with macOS's command line tools), plus the GitHub CLI
(`gh`, logged in) for GitHub remotes: baton uses it to confirm a repo is private before pushing,
and won't push if it can't. To push without that check, set `"allow_unverified": true` in
`~/.baton/config.json`.

## Use

**Handing off.** In Claude Code (terminal or VS Code):

```
/handoff                          # Claude writes a brief (goal, done, in flight, next steps, gotchas) and pushes
/handoff tell him the cron test is flaky
```

or from a terminal inside the repo: `baton push --note "migrations done, UI next"`.

**Picking up.** In your clone of the same repo:

```bash
baton pull --info        # what's waiting, and the brief
baton pull               # restore their branch and changes, import the conversation
baton pull --resume      # ...and drop straight into `claude --resume`
```

In VS Code, run `baton pull` (or `/pickup`), then open the conversation from Claude's
past-conversations list. The resumed Claude is told it was handed over, by whom, and gets the brief.

**Handing back.** Same as handing off.

## Cloud agents: keep going while your teammate sleeps

A Claude cloud routine can be started over HTTP. If your teammate creates one and gives you its
**Fire URL** and **token**, your handoffs start it. The run happens in *their* account, on their
plan usage. It picks up your branch, your uncommitted changes and your brief, works on the next
steps, and pushes the result to `claude/baton/<their-name>-cloud`. In the morning, either of you
runs `baton pull --from <their-name>-cloud`.

**The teammate who receives** (once, about 2 minutes). In Claude Code, run `/baton:cloud receive`,
or in a terminal:

```bash
baton cloud prompt     # prints the steps and the prompt to paste into the routine
```

Then create a routine at [claude.ai/code/routines](https://claude.ai/code/routines) on the shared
repo, paste the prompt, add an **API** trigger, copy the Fire URL, generate a token, and send both
to the other person privately.

**The teammate who sends** (once). Copy the token to the clipboard, then run:

```bash
pbpaste | baton cloud add <their-name> --url <fire url> --token-stdin
```

Or use `/baton:cloud send` in Claude Code, which keeps the token out of the chat. The token is
stored in `~/.baton/secrets.json` (owner-only permissions), never in the repo or config.

**Then:**

```bash
baton push --wake                           # hand off and start their cloud agent
baton wake <their-name> --note "also write tests for the parser"
```

Automatic 95% handoffs wake it too; add with `--no-auto` to opt out. The cloud agent gets a
briefing rather than the raw transcript: your brief plus the readable end of your conversation,
with no tool output and secrets redacted. Automatic handoffs reuse your last brief, so it always
has your latest instructions. To revoke access, regenerate the token on the routine.

Cloud sessions' git access is limited to branches, so while you have a cloud agent registered,
baton also publishes each handoff on a `baton/<you>-session` branch. Inside a cloud session
(`CLAUDE_CODE_REMOTE=true`), baton switches to cloud mode on its own.

### All commands

| command | what it does |
|---|---|
| `baton setup` | one-shot setup (safe to re-run) |
| `baton push` / `baton pull` | hand off / take over |
| `baton list` | handoffs waiting on the remote |
| `baton doctor [--fix] [--all]` | health check for this repo (`--all`: every repo you use Claude in) |
| `baton snapshot` | local-only backup |
| `baton status` | config, hooks, recent backups |
| `baton invite` | the install line for your teammate |
| `baton cloud add\|remove\|list\|prompt` | connect teammates' cloud agents |
| `baton wake [name] [--note]` | start a teammate's cloud agent on your last handoff |
| `baton watch [--install]` | continue teammates' usage-limit handoffs with your own Claude while you're away |
| `baton pull --preview` | show exactly what a pull would change, without changing anything |
| `baton undo` | put things back the way they were before your last `baton pull` |
| `baton export [--from name]` | write a handoff as Markdown for any tool |
| `baton push --wake` | hand off and start it in one go |
| `baton update` | pull the latest baton |
| `baton init --threshold 90 --watch context,five_hour --auto push\|snapshot\|off` | tune the auto-handoff |
| `baton uninstall` | remove hooks, statusline and skills (config and backups stay) |

## If your repo is in iCloud

With "Desktop & Documents" sync and "Optimize Mac Storage" on, macOS offloads files you haven't
opened recently, including the ones inside `.git`. git then fails with
`unable to map index file: Operation timed out`. That breaks baton and your own commits.

```bash
cd ~/Documents/your-repo
baton doctor            # shows how many git files iCloud has offloaded
baton doctor --fix      # moves your work to a clone outside iCloud
```

`--fix`:

1. downloads just `.git` (usually a few MB),
2. picks an existing clone of the same remote (it looks in `~/code`, `~/dev`, `~/Projects` and
   similar), or clones to `~/code/<repo>` on the same branch,
3. carries over your uncommitted changes, exactly as they were if that clone is clean, otherwise
   on a `baton-rescue/<branch>-<time>` branch,
4. brings over anything that only exists in the iCloud copy: unpushed branches and stashes
   (stashes show up in the new clone's `git stash list`),
5. copies your Claude Code conversations and project memory with paths rewritten, so
   `claude --resume` works from the new folder.

If iCloud won't return `.git/index` (it happens), baton rebuilds the snapshot without it. It
compares the files on disk with the last commit, treats files that are still offloaded as
unchanged, and tells you it did so. Nothing in the iCloud copy's files or branches is changed.
It's safe to re-run, and you can delete the old folder when you're happy.

## What a handoff costs

The auto-handoff can fire every day, so it's built to stay small. Measured on a real
333-message session, about 3 MB of transcript:

| | first handoff of a session | every handoff after that |
|---|---|---|
| time | under 1 s | about 0.7 s |
| upload | ~0.7 MB (whole conversation, compressed) | only what's new since the last one (~40–60 KB per 200–300 KB of new conversation) |
| your project's `.git` | +0 (conversations never go there) | +0 |
| side store `~/.baton/stores/` | ~1 MB | stays ~1–2 MB (repacks itself in ~0.2 s) |
| local backups | one compressed copy | newest 3 per session, 10 per repo, 200 MB cap |

How it stays small: each push is chained onto the previous one for the same session, so git sends
a delta rather than the whole transcript. A chain restarts after 30 versions, or when you start a
new session, and old versions become garbage that git collects. Code snapshots contain only your
changed files.

## How it works

- **Push.** The conversation is redacted and saved to `~/.baton/backups/` *first*. That step
  needs no git, so you always get a backup. Then the working tree is committed into a dangling
  WIP commit through a temporary index, and pushed to `baton/<you>`. The session bundle
  (transcript, side files, brief, metadata) is built in a small side repo,
  `~/.baton/stores/<repo>.git`, chained onto your last bundle, and pushed to
  `refs/baton/<you>/session`. If the remote refuses custom refs, it uses the branch
  `baton/<you>-session` instead.
- **Pull.** Fetches the code into your repo and the session bundle into your side store. Stashes your dirty tree if there is one. Refuses to clobber local
  commits unless you pass `--force`, which keeps a `baton-backup/*` branch. Checks out their
  branch, lays their changes on top unstaged, and writes the conversation into your
  `~/.claude/projects/<your clone>/`.
- **Auto.** Claude Code passes the statusline `context_window.used_percentage` and, for Pro and
  Max plans, `rate_limits.five_hour` and `rate_limits.seven_day`. baton fires once per crossing.
  Context re-arms after a compaction; plan limits fire once per reset window. It runs detached,
  never blocks the statusline, skips the push when nothing changed, and every git call has a
  timeout.

## Caveats

- Redaction is pattern-based (Anthropic, OpenAI, GitHub, AWS, Slack and Stripe keys, JWTs,
  private keys). Treat transcripts as sensitive anyway, and only use private repos.
- Gitignored files (`node_modules`, `.env`, build output) don't travel.
- Handing off doesn't stop your own session. If you keep typing afterwards, the copies diverge.
  When you pull back, your local copy is backed up before it's replaced.
- macOS and Linux.

## Development

```bash
python3 tests/test_units.py      # helpers: redaction, path rewriting, iCloud detection
tests/e2e.sh                     # fake machines + a fake cloud routine + one bare remote, 112 checks
claude plugin validate --strict .   # plugin + marketplace manifests
```

MIT licensed.
