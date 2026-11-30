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

## Quick start: one command each

> **Your shared repo must be private.** A handoff carries your conversation and your uncommitted
> code. baton refuses to push to a public repo, or to any host it can't confirm is private.

In Claude Code, each of you runs:

```
/plugin marketplace add leherbold-rgb/baton
/plugin install baton@baton
/baton:setup --partner <the other person>
```

Setup asks one question: when your teammate runs out of usage, should your Claude keep their work
going (on this computer, in the cloud, or not now)? The cloud option shares no token; see
[cloud agents](#cloud-agents-with-no-token-anywhere). After that, you use three things:

| | |
|---|---|
| `/handoff` | hand your work over. This also happens on its own when your usage runs out. |
| `/pickup` | take over your teammate's latest handoff: same code, same conversation |
| `baton chat <them>` | when you're out of credits, watch their Claude work on it and talk to it |

Everything else is automatic. `baton guide --all` lists every command.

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

## Living brief: every handoff carries the current state

Each session has a short, structured brief: objective, decisions and why, unresolved, current state,
next steps, and how to verify. It lives in `~/.baton/briefs/` and you can read it with `baton brief`.
Once the conversation passes 75% of its context, Claude is asked once to refresh it, so automatic
handoffs ship a current brief. Nobody has to read 500 messages to catch up. `/handoff` updates it
too.

```bash
baton brief                 # this session's brief
baton brief --set notes.md  # replace it (Claude does this itself; `baton brief --template` shows the headings)
```

## When you're away: your teammate's agent keeps going (no credits on your side)

When your 5-hour or weekly usage runs out, or you hand off with `--wake`, the handoff carries a
"please continue" flag. Your teammate's agent picks it up on **their** plan. There are two ways,
and they can use both:

| | their **cloud agent** (recommended) | **`baton watch`** on their computer |
|---|---|---|
| their computer | can be off | must be on and awake |
| setup | once: `baton cloud prompt` (or `/baton:cloud`), a routine with a GitHub label trigger: no token | once: `baton watch --install --from <you>` |
| limits | runs per day and a pause switch (`baton lend`); each run is time-boxed | the same, plus live caps on % of their 5-hour and weekly usage |
| resumes your exact conversation | no: gets a briefing (your brief plus the end of the conversation) | yes, `claude --resume` |

If both are set up, an idle, online computer takes the handoff, otherwise the cloud agent does.
Never both. Nobody gets it while the teammate has paused lending (`baton lend --pause`).

### The watcher on their computer

```bash
baton watch --install --from <your-name>     # on the teammate's machine; starts at login
```

- **Zero credits until there's work.** It checks the remote every 2 minutes with `git ls-remote`.
  No AI runs until a "please continue" handoff arrives.
- **Their checkout is never touched.** The run happens in a separate worktree, on a
  `baton/night-<you>-<time>` branch, resuming *your exact conversation* with
  `claude -p --resume --permission-mode auto`.
- **Safe by default.** The run never pushes to main, merges, deploys or touches data, and it
  stops to ask instead of guessing. When it's done it hands back as `<them>-night`, with a brief.
- **Doesn't fry the machine.** It waits while they're using Claude themselves, while the CPU is
  busy, or while memory is low, then runs once it's free. Only one run happens at a time.
- **Usage caps.** The teammate decides how much of their usage your runs may use. These caps
  are shared on the repo, so your baton also respects them before waking their cloud agent:

  ```bash
  baton lend <you> --weekly 50 --session 50 --runs-per-day 3
  baton lend --ceiling 85        # never run while their own usage is at 85% or more
  baton lend                     # what each teammate has used in the current windows
  baton lend --pause             # no teammate runs at all (local or cloud) until --resume
  ```

- **Policy.** What an unattended agent on their usage may do goes into both the night-shift prompt
  and the cloud routine prompt. By default it may fix tests, lint, bugs and docs. It stops and
  reports before dependencies, migrations, architecture changes or anything needing a secret. It
  never pushes to shared branches, merges, deploys or deletes data. Change it with
  `baton policy --add-stop "changing the public API"`.

  baton reads live usage from the run's own rate-limit events, stops the run the moment a cap is
  hit, and refuses new runs until the window resets.

Context-full and pre-compaction handoffs never ask anyone to continue, because you carry on
yourself after a compaction.

**Watching and talking to it while you're out of usage.** Everything here works from a plain
terminal (git only), so it costs you no Claude credits. Open it in a second window:

```bash
baton follow <them>                                  # watch their Claude work, live: what it says, the tools it runs
baton chat <them>                                    # the same, and type messages to it as you go
baton ask <them> "also add tests for the parser"   # one message, without the live view
baton export --from <them>-night                     # the full result: brief + end of the conversation
baton team                                           # whose watcher is online, busy or idle, their usage
baton pull --from <them>-night                       # take the work back when you're ready
```

A message runs as the agent's next turn, after any turn in progress. The live view is for the
watcher on their computer. A cloud agent runs in their own claude.ai account, so its result reaches
you when it hands back.

**Who takes it: machine or cloud.** The watcher publishes a small status beacon (no AI involved). A
"please continue" handoff goes to the teammate's machine if it's online and idle. It goes to their
cloud agent if the machine is busy or offline and you've registered one (below). It goes nowhere if
their usage is already near its limit. Never both at once.

## Cloud agents, with no token anywhere

Your teammate's cloud agent is a Claude routine in **their** account, started by a **GitHub
pull-request label**. No API token is created, shared or stored.

- **Your side, automatic.** baton keeps one draft PR per person, from your `baton/<you>` branch:
  "baton: leo's handoffs - draft, never merge". On a "please continue" handoff (your usage ran out,
  `--wake`, or `baton ask`), baton re-applies the `baton-continue` label to it.
- **Their side, once.** A routine with a GitHub trigger: *pull requests labeled* on the shared repo,
  where the label contains `baton-continue` and the **author is you**. `baton cloud prompt` prints
  the exact steps; `/baton:cloud` in Claude Code does them with them, using `/schedule` (needs the
  [Claude GitHub App](https://github.com/apps/claude) on the repo). Then `baton cloud announce`
  tells your baton it exists. That announcement is public policy and holds no secrets.
- **Their limits, checked twice.** Your baton checks before labeling, and the cloud run's first step
  is `baton gate`, which reads their rules (pause, runs per day) from the repo and stops itself if
  they say so.
- **Only your own PRs can start it,** because the trigger filters on PR author. To stop it, they
  delete the trigger or run `baton cloud unannounce`. To stop sharing, you close the PR.

The run starts from your PR's head commit, gets your brief and the end of your conversation, works
within their policy, and pushes the result to `claude/baton/<them>-cloud`. Then
`baton pull --from <them>-cloud`.

baton 0.7 offered sharing a routine token through the repo. That's gone: `baton cloud announce`
deletes any token baton 0.7 shared and tells you to regenerate it. If you prefer an API-trigger
routine, the token can still go privately to one teammate (`baton cloud add`). It then lives only
on their machine.

## Inbox

```bash
baton inbox            # everything waiting for you, running, done or sent, across all your repos
baton inbox pick 2     # pull that one (or follow it live if it's still running)
```

| status | meaning |
|---|---|
| your step | a relay step that's yours (below) |
| waiting for you | a teammate handed you something you haven't pulled |
| needs you | a teammate's agent finished but left something for a human |
| done | a teammate's agent finished your work |
| running | a night run is working on it right now (`baton follow`) |
| blocked / sent | your own handoffs: not routed anywhere / waiting for pickup |

## Relay: people and agents in stages

```bash
baton push --relay "agent:eli:write and run the tests" --relay "human:eli:review"
baton relay            # where each relay is
```

The handoff goes to the first step. Agent steps run on the person's night shift or cloud agent,
with the step's task in their prompt. When a step hands back, baton forwards it to the next step,
and human steps show up in that person's inbox as "your step". When the last step is done, it comes
back to you.

## Other agents (Codex, Cursor, anything)

baton's handoff package is a documented, provider-neutral format ([FORMAT.md](FORMAT.md)):

```bash
baton export --from eli --package ./handoff      # handoff.json + brief + conversation + changes.patch
baton pull --from eli --into codex               # restore the code and start Codex with the briefing
baton pull --from eli --into cursor              # ... or cursor-agent; `--into any` prints what to paste
baton push --agent codex --brief notes.md        # hand back work you did in another tool
```

## Share a pickup link

`baton push --share` prints your handoff PR's link: a private pickup page on GitHub (who, the brief,
how to pick up), permissioned by repo access and revoked by closing the PR. To bring someone new
in: `baton invite --github <their-username>`.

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
| `baton cloud prompt\|announce\|unannounce` | your cloud agent for teammates' handoffs (no token) |
| `baton inbox [pick N]` | everything waiting for you, running, done or sent |
| `baton relay` / `push --relay` | hand work through people and agents in stages |
| `baton export --package` / `pull --into codex` | hand work to and from other agents |
| `baton push --share` / `baton invite --github U` | a private pickup link / bring someone in |
| `baton wake [name] [--note]` | start a teammate's cloud agent on your last handoff |
| `baton push --wake` | hand off and start it in one go |
| `baton watch [--install]` | run teammates' "please continue" handoffs with your own Claude |
| `baton lend [who] --weekly N --session N` | cap how much of your usage teammates' runs may use |
| `baton ask <who> "..."` | send an instruction to a teammate's agent (no credits on your side) |
| `baton team` | who's on this repo: watchers online, busy or idle, usage |
| `baton follow <who>` / `baton chat <who>` | watch a teammate's night run live / and keep prompting it |
| `baton brief [--set FILE]` | this session's living brief |
| `baton policy [--add-stop TEXT ...]` | what an unattended agent on your usage may do |
| `baton pull --preview` / `baton undo` | see exactly what a pull would change / put it all back |
| `baton pull --mine` | your own latest handoff, from your other machine |
| `baton export [--from X] [-o FILE]` | a handoff as Markdown for any tool (Cursor, Codex, a PR) |
| `baton repo create [--invite USER] [--handoff]` | no repo for this project yet? make a private one |
| `baton init --repo PATH` | hand off sessions that aren't inside a repo through this one |
| `baton init --webhook URL` | tell Slack, Discord or any webhook about handoffs |
| `baton guide` (or `/baton:help`) | a tour of every command, with your names filled in |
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

## What happens when...

| situation | what baton does |
|---|---|
| your teammate has uncommitted work when they pull | it's stashed (`git stash list`), and `--preview` shows collisions first |
| a git-ignored file of theirs would be overwritten | it's backed up to `~/.baton/backups/.../ignored-files-*` first |
| their branch has commits you don't have | pull stops; `--force` takes yours and keeps theirs on `baton-backup/*` |
| you keep typing after handing off, then they hand back | your extra turns are backed up and reported; push refuses to clobber their newer copy (`--force` forks) |
| two of your sessions auto-hand-off at once (shared 5h limit) | one writer per repo store at a time; pushes are atomic |
| a cloud agent and a human both push | cloud runs use `claude/baton/*` refs, which can never shadow a person's handoff |
| the remote refuses `refs/baton/*` | baton switches to `baton/<you>-session` branches and remembers it |
| the repo is in iCloud and git is stuck | the conversation is still backed up locally; `baton doctor --fix` moves the work out |
| a handoff's metadata has been tampered with | unsafe session ids, paths and SHAs are refused before anything is written |
| you regret a pull | `baton undo` |

## Threat model

Anyone who can push to the shared repo can create handoffs, just as they can push code. baton
treats every handoff as untrusted input:

- metadata is validated before anything is written;
- text from a teammate is stripped of terminal control characters, and framed as teammate text
  when it's shown to Claude;
- files that can run code (`.claude/`, `.github/`, `package.json`, hooks and so on) are listed on
  every pull for you to review.

Secrets are redacted before anything leaves your machine, and transcripts only go to repos baton
can confirm are private. Redaction is pattern-based, so only use private repos with people you
trust.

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
tests/e2e.sh                     # fake machines, a fake cloud routine, a fake Claude, bare remotes: 268 checks
claude plugin validate --strict .   # plugin + marketplace manifests
```

MIT licensed.
