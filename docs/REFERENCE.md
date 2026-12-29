# baton reference

Everything baton can do, in detail. New here? Start with the [README](../README.md).

## Install

**From inside Claude Code** (terminal or VS Code), as a plugin:

```
/plugin marketplace add leherbold-rgb/baton
/plugin install baton@baton
/baton:setup
```

Add `--partner <their-name>` if you like. It's optional: `baton pull` takes your partner's handoff if
there is one, and otherwise the newest from anyone else on the repo.

**Or from any terminal**, in one line (in Claude Code, type `!` first to run it as a shell command):

```bash
curl -fsSL https://raw.githubusercontent.com/leherbold-rgb/baton/main/install.sh | bash
```

Either way, that's the whole setup. It installs `baton` to `~/.baton/app`, links it into `~/.local/bin`, and
runs `baton setup`, which:

- uses `--name` or, on first setup, your GitHub login, first word of your git `user.name` or computer login,
- wires up Claude Code: the statusline, a `PreCompact` and a `SessionStart` hook, and the
  `/handoff` and `/pickup` skills (your `settings.json` is backed up first, and an existing
  statusline is kept). A `handoff` or `pickup` skill of your own stays: setup says so, and you use `baton push` or
  `baton pull` instead,
- publishes your encryption key to the repo you run it in, if that repo is private and age is installed, so
  teammates can encrypt handoffs to you,
- checks every repo you've used Claude Code in and offers to move any that live in iCloud,
- prints the one line to send your teammate (`baton invite` prints it again).

Restart Claude Code or reload the VS Code window afterwards. Both of you need push access to the
project repo. Requires git and Python 3.8+ (both ship with macOS's command line tools). The GitHub CLI
(`gh`, logged in) is optional: before pushing to GitHub, baton confirms the repo is private with `gh`, or
else with GitHub's public API, and won't push if it can't ([exceptions](#threat-model)). baton can't ask GitLab,
Bitbucket or other hosts, so for those run `baton init --private` inside the repo once to confirm its remote is
private (only that remote is trusted; `baton init --private off` takes it back). To push wherever baton can't
check, set `"allow_unverified": true` in `~/.baton/config.json`.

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

## When you're away: your teammate's agent keeps going

When your 5-hour or weekly usage runs out, you hand off with `--wake`, or a `--relay` reaches an
agent step, the handoff carries a "please continue" flag. Your teammate's agent picks it up on **their** plan. There are two ways,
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
- **Only what's meant for them.** A handoff addressed to someone else is skipped; one that names nobody runs.
- **Off again** with `baton watch --uninstall`, or `baton setup --continue off`, which also unannounces a cloud
  agent (below) they announced from that computer.
- **Their checkout is never touched.** The run happens in a separate worktree, on a
  `baton/night-<you>-<time>` branch, resuming *your exact conversation* with
  `claude -p --resume <session-id> --permission-mode auto "<task>"`.
- **Safe by default.** The run is told never to push to main, merge, deploy or delete data, and to stop and
  explain instead of guessing. Common commands for that (`git push`, `git merge`, `npm publish` and others)
  are also blocked. When it's done it hands back as `<them>-night`, with a brief.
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
  is told never to push to shared branches, merge, deploy or delete data. Change it with
  `baton policy --add-stop "changing the public API"`.

  baton reads live usage from the run's own rate-limit events, stops the run the moment a cap is
  hit, and refuses new runs until the window resets.

Context-full and pre-compaction handoffs never ask anyone to continue, because you carry on
yourself after a compaction.

**Watching and talking to it while you're out of usage.** Everything here works from a plain
terminal and only uses git. Open it in a second window:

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
  is `baton gate --owner <their-name>`, which reads their rules (pause, unannounce, zero lending, runs per day) from the repo and stops
  itself if they say so. It takes only handoffs addressed to them, or to nobody.
- **Only your own PRs can start it,** because the trigger filters on PR author. To stop it, they
  delete the trigger or run `baton cloud unannounce` (this also stops runs started with a token, below).
  To stop sharing, you close the PR.

The run starts from your PR's head commit, gets your brief (and the end of your conversation if that isn't
encrypted: a cloud agent can't open one that is), works
within their policy, and pushes the result to `claude/baton/<them>-cloud`. Then
`baton pull --from <them>-cloud`.

baton 0.7 offered sharing a routine token through the repo. That's gone: `baton cloud announce`
deletes any token baton 0.7 shared and tells you to regenerate it. If you prefer an API-trigger
routine, the token can still go privately to one teammate (`baton cloud add <name> --url <fire-url>`). It then lives only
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

After you pick up a step that's yours, your next `baton push` or `/handoff` in that repo finishes it and goes to the
next person, not to your partner; the preview and the receipt say so. To send someone else something first, name them:
`--to <name>` leaves your step open, and so does `baton ask`. A step is done once its handoff has gone out: a preview,
a "no" at "Send it?" or a push that failed leaves it open.

## Why is this line here? (the record of agent work)

```
baton why src/net.py:42          # the handoff that brought this line, its brief, the turn that wrote it
baton why src/net.py             # the handoffs that changed this file
baton log                        # past handoffs in this repo, one per line;  --json for tools
```

`baton why` blames the line, then ties it to a handoff through the code baton already stores with every
handoff: the line is in that handoff's uncommitted work but not in the commit it started from (it *arrived*
with it); or a commit in the line's history (`git log -L`) was made right on top of that handoff and the
line has changed since (it shows the version the handoff brought); or the line was committed before a
handoff whose conversation shows the tool call that wrote it. For the match it prints who handed off to
whom, when, which AI, the brief, and the prompt and tool call that wrote the line (Claude Code, Codex and
Gemini CLI conversations alike), re-redacted and stripped of terminal escapes. A conversation encrypted for
other people stays closed: it says who it's for, and the brief (never encrypted) still shows.

It reads only what's on your machine, so it's instant and works offline. If no handoff is known here yet it
fetches once (and says so); `--fetch` always does, `--no-fetch` never. Pushes and pulls now keep each
handoff they see (`refs/baton-log/<who>/<sha>` in baton's side store, at most 500), so the record outlives
the sender's next handoff. Handoffs from before this version are only known while they're someone's latest,
or an earlier handoff of the same session. Lines too short to be distinctive (`}`, `return`) are matched by
code only; the conversation then shows the last turn that edited the file.

## Any AI tool (Claude Code optional)

baton isn't tied to Claude. Work moves between people *and* between tools:

| tool | hand off from it | pick up into it |
|---|---|---|
| Claude Code | the conversation, code, brief | the conversation (`claude --resume`) |
| Codex | the conversation, code, brief | the conversation (`codex resume`) |
| Gemini CLI | the conversation, code, brief | the conversation (`gemini --resume`) |
| Cursor, Copilot, Windsurf, OpenCode, Cline, anything with MCP | code and brief | code and a briefing |

A conversation from one tool is converted for the other: Leo's Codex session resumes as a Claude
Code conversation on Eli's machine, and Eli's Gemini session comes back to Leo the same way. Tool
calls and their results come across as text, with a note at the top saying where it came from.

```bash
baton connect                                    # connect supported tools found here
baton push --agent codex                         # hand off your Codex session (newest for this repo)
baton push --agent cursor --note "..."           # tools baton can't read: code + brief
baton pull --into gemini                         # continue in Gemini CLI, conversation included
baton view                                       # read a handoff in the browser, no AI needed
baton export --from eli --package ./handoff      # the neutral package (FORMAT.md)
baton export --check ./handoff                   # check hashes and compare with the repo where possible
```

**`baton connect`** finds Codex, Gemini CLI, Cursor, Copilot and Windsurf and connects them to
baton's **MCP server** (`baton mcp`), with the tools `baton_handoff`, `baton_pickup`,
`baton_inbox`, `baton_view` and `baton_why`, and installs a **baton skill** for Codex, Gemini and Cursor
(`~/.agents/skills`, Gemini's and Cursor's skill folders). Then you ask the tool in plain words: "hand
this off to Eli", "pick up Leo's work". Existing settings are kept, a backup is written first, and
`baton connect --remove` takes it all out. On a computer with no Claude Code, `baton setup` does this
instead of installing Claude hooks, and pickups open in your tool by default.

**No AI needed.** A handoff from a tool that can't write a brief gets an **automatic brief** written
from the conversation itself (labelled as such); `baton push --auto-brief` does the same for Claude
when you're out of usage. If the conversation is encrypted, that brief leaves out what was said. **`baton view`** turns any handoff into one readable page (the brief, the
diff and the whole conversation) for a reviewer, a manager or a cofounder who doesn't use an AI.

**Formats change.** Codex and Gemini CLI store sessions in internal formats that change without
notice, so CI installs the newest of each every week and checks that they still open what baton writes
(`tests/compat.sh`). If one ever fails, pickups fall back to the briefing, which works in any tool.

## Share a pickup link

`baton push --share` prints your handoff PR's link: a private pickup page on GitHub (who, the brief,
how to pick up), available to anyone with repo access. To bring someone new
in: `baton invite --github <their-username>`.

**One line, from nothing to working.** The pickup page, `baton invite`, webhook messages, and the
receipt when you hand off to someone who has never used baton all give the same line:

```bash
curl -fsSL https://raw.githubusercontent.com/leherbold-rgb/baton/main/install.sh | bash -s -- --partner leo --pickup https://github.com/team/app/tree/baton/leo
```

It installs baton, finds their clone of the repo (in `~/code`, `~/dev`, `~/Projects` and similar) or
clones it into `~/code/<repo>` (with `gh` for GitHub, so private repos just work), and picks up the
work. With baton already installed, `baton pull <link>` does the same from any folder. A link can be
the handoff PR, a `tree/baton/<name>` branch link, a repo page, a git URL or a local path; anything
else is refused before git runs. A pickup also sets the sender as your partner if you don't have one,
so `/handoff` goes straight back to them.

### All commands

| command | what it does |
|---|---|
| `baton try [--fast] [--agent claude\|codex\|gemini]` | the whole loop alone: push, inbox, pickup, hand-back with a pretend teammate, in a throwaway sandbox (no network, nothing of yours touched) |
| `baton setup` | one-shot setup (safe to re-run) |
| `baton push` / `baton pull` | hand off / take over |
| `baton pull <link>` / `setup --pickup <link>` | pick up from a link, from any folder; clones the repo if needed |
| `baton list` | handoffs waiting on the remote |
| `baton doctor [--fix] [--all]` | health check for this repo (`--all`: every repo you use Claude in) |
| `baton snapshot` | local-only backup |
| `baton status` | config, hooks, recent backups |
| `baton invite` | the one line for your teammate: installs baton, clones the repo, picks up your work |
| `baton cloud prompt\|announce\|unannounce` | your cloud agent for teammates' handoffs (no token) |
| `baton inbox [pick N]` | everything waiting for you, running, done or sent |
| `baton relay` / `push --relay` | hand work through people and agents in stages |
| `baton connect [tool ...] [--remove]` | wire baton into Codex, Gemini CLI, Cursor, Copilot, Windsurf (MCP, plus a skill for the first three) |
| `baton push --agent codex\|gemini\|cursor\|...` | hand off from another tool (Codex and Gemini send the conversation) |
| `baton pull --into claude\|codex\|gemini\|cursor\|cline\|copilot\|opencode\|windsurf\|any` | continue in that tool, converting the conversation |
| `baton view [--from X]` | a handoff as one readable page: brief, diff, conversation |
| `baton why FILE:LINE [--all] [--json] [--fetch]` | the handoff that brought this line: who, when, which AI, the brief, and the turn that wrote it (if your key can read it) |
| `baton log [FILE] [-n N] [--json]` | past handoffs in this repo, one per line (only those that changed FILE) |
| `baton log --forget` | delete this computer's record of past handoffs (each person's latest stays on the shared repo) |
| `baton mcp` | baton as an MCP server (what `connect` registers) |
| `baton export --package DIR` | the provider-neutral handoff package |
| `baton export --check DIR` | check a package: nothing edited, missing or added, and compare with the handoff commit where possible |
| `baton push --share` / `baton invite --github U` | a private pickup link / bring someone in |
| `baton wake [name] [--note TEXT]` | start a token-based cloud agent on your last handoff |
| `baton push --wake` | hand off and ask their watcher or cloud agent to continue |
| `baton watch [--install] --from <who>` | run a teammate's "please continue" handoffs with your own Claude |
| `baton lend <who> --weekly N --session N` | cap how much of your usage teammates' runs may use |
| `baton ask <who> "..."` | send an instruction to a teammate's agent |
| `baton team` | who's on this repo: watchers online, busy or idle, usage |
| `baton follow <who>` / `baton chat <who>` | watch a teammate's night run live / and keep prompting it |
| `baton brief [--set FILE]` | this session's living brief |
| `baton policy [--add-stop TEXT]` | what an unattended agent on your usage may do |
| `baton pull --preview` / `baton undo` | see exactly what a pull would change / put it all back |
| `baton verify` | re-run the sender's last test command and report the result |
| `baton pull --mine` | your own latest handoff, from your other machine |
| `baton keys [trust <who>\|upgrade]` | your encryption key and the ones you trust / switch to a post-quantum key |
| `baton init --encrypt auto\|required\|pq-only\|off` | how conversations are encrypted (`pq-only`: never a classic copy) |
| `baton export [--from X] [-o FILE]` | a handoff as Markdown for any tool (Cursor, Codex, a PR) |
| `baton repo create [--invite USER] [--handoff]` | no repo for this project yet? make a private one |
| `baton init --repo PATH` | hand off sessions that aren't inside a repo through this one |
| `baton init --private [off]` | confirm this repo's remote is private, for hosts baton can't check (GitLab, Bitbucket) |
| `baton init --webhook URL` | tell Slack, Discord or any webhook about handoffs |
| `baton guide [--all]` (or `/baton:help`) | the few commands you'll use most, with your names filled in (`--all`: longer guide) |
| `baton update` | pull the latest baton in a git install |
| `baton init --threshold 90 --watch context,five_hour --auto push\|snapshot\|off` | tune the auto-handoff |
| `baton uninstall` | remove baton's hooks, statusline and skills (config, backups and your own skills stay) |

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
| you regret a pull | `baton undo`; if you pulled more than once, each `baton undo` reverses one pull, newest first. If you changed files since, it stops and says how to keep them |

## Two machines, one person

Use the same name on both: run `baton setup --name leo` inside the shared repo on each. `baton pull --mine`
on the other machine then picks up your latest handoff, conversation included. If that machine can't open the
conversation, you get the code and brief, and `baton pull` says what to run on which computer to get the rest.

**Approve your other machine once, and handoffs between them are encrypted.** With age installed, setup on each
machine makes its own encryption key and publishes it next to the others; nothing secret is copied between machines.
Then, on each machine, run `baton keys trust leo`. It shows the end of the other machine's key and asks if it matches
what `baton keys` shows over there. baton never approves a key by itself, because anyone who can push to the repo could
add one under your name. Without a terminal, give the ending yourself: `baton keys trust leo <last 12 characters>`.

- **Until you approve it, a push that names nobody goes unencrypted,** unless a teammate on the repo has a key. The
  preview and the receipt say so, and how to change it. `baton init --encrypt required` makes baton refuse instead.
  If it's encrypted to a teammate, a machine of yours you haven't approved gets only the code and brief.
  Anyone who can push can publish a key, so a new one is only used when nobody else has handed off here and the
  conversation would otherwise go unencrypted. baton names everyone it's encrypting to, and doesn't remember their key
  until you name them (`--to eli`), run `baton keys trust eli`, or push after they've handed off here.
- **Once you have, a push that names nobody is never sent unencrypted.** If nobody else uses baton on the repo, it's
  encrypted to your machines. If others do, but none of them has a key yet or one is new to you, baton asks you to say
  who it's for: `baton push --to leo` for yourself, `baton push --to eli` for Eli. An automatic handoff isn't sent then,
  only saved on your computer, and you get a notification. A `--partner` set at setup counts as naming someone.
- **If an approved machine's key changes or disappears from the repo, handoffs for just you stop** until you run
  `baton keys trust leo` again. Otherwise someone who can push could turn your encryption off.
- **A conversation you pulled encrypted isn't sent on unencrypted,** back to you or to anyone else. Approve
  the machine it came from, or have the teammate run `baton setup` with age installed; until then it's only saved on your
  computer. Turning encryption off yourself (`baton init --encrypt off`) still sends it. baton remembers this on the
  machine that pulled, for the session the pull imported (with `--cloud` or `--briefing`, also the Claude session that
  ran it). Not covered: a fork of that session, or a Codex or Gemini session already open that only read the briefing.
- A handoff to a teammate is encrypted to them and to the machines of yours you've approved.
- Teammates see your new machine as new, not as a changed key. Their baton keeps using the keys
  they already trust and tells them to run `baton keys trust leo` to add it.
- A key that changes on a machine someone already knows still blocks sending until they confirm it.
- Update baton on all your machines: baton 0.10 and older publish one key per person, which
  replaces the others.

**Lost a computer? Remove its access to your git host first.** baton has no command yet to take one computer off your
handoffs, so this is what stops it. On GitHub, delete the SSH key or token that computer uses, its `gh` login included. If
your other computers use the same one, they need a new one. Sign out its browser from your git host too. If the repo
is public, removing access doesn't stop it from reading: anyone can fetch from a public repo.

- **Until you do,** whoever can use that computer can fetch new handoffs, open the ones encrypted to its key (yours
  if you approved it, and your teammates' to you if they trust it), and hand off under your name.
- **After that,** its baton can't fetch or push any more. New handoffs are still encrypted to its key: your computers
  and your teammates' keep trusting it, and new teammates will too. So don't give that computer access again unless you
  have it back.
- **What you can't undo:** it keeps what it already had, such as your clone, your conversations, baton's backups and the
  handoffs it fetched. Its encryption key has no password, so it also opens any handoff encrypted to it that someone gets
  another way, from another clone for instance.
- **Tokens saved there work without the repo.** If you ran `baton cloud add <name> --url <fire-url>` on it, ask that teammate to replace the
  token: it can still start their cloud agent. If you set a `--webhook`, replace that URL too.

## Post-quantum encryption

Conversations are encrypted with [age](https://age-encryption.org). baton makes new keys
post-quantum (ML-KEM-768 + X25519 hybrid, `age1pq1…`) when age 1.3 or newer is installed; older
age makes classic X25519 keys.

- **The receipt says which you got.** `only leo and eli can read the conversation (post-quantum)`
  when every recipient key is post-quantum; otherwise `(classic, not post-quantum: eli's key is
  older ...)`. age won't put both kinds in one file, so a mixed team gets two copies, and the
  classic copy is only as strong as X25519.
- **`baton keys upgrade`** swaps your classic key for a post-quantum one. The old key is kept
  (`~/.baton/age-key-retired-*.txt`), so handoffs already sent to you still open. Inside a repo it
  publishes the new key straight away; run it again inside each other shared repo to publish it there. Your teammates' baton then sees your key as CHANGED and
  won't send to it until each of them runs `baton keys trust <you>`. Tell them yourself, out of
  band: that's what stops someone with repo access from faking an "upgrade".
- **`baton init --encrypt pq-only`** (or `BATON_ENCRYPT=pq-only`) never makes a classic copy.
  Recipients with only classic keys are left out and told why; if you name one with `--to`, or
  your own key is classic, the push stops and says what to run. The conversation stays backed up
  locally.
- `baton keys` shows whether your key and each trusted key is post-quantum.

## What is and isn't encrypted

When the receipt says `only … can read the conversation`, this is **encrypted**: the conversation, with its title,
your prompts, the replies, tool calls and their output, and its side files (subagents, big tool results).

Everything else travels like a pushed branch, protected by your git host's TLS and access control. **Anyone who
can read the repo can read:**

- your code, uncommitted changes included;
- the brief, `--note`, the tasks of a `--relay`, and messages sent with `baton ask`;
- **the last test command** run in the conversation (up to 120 characters) and whether it passed, because your
  teammate's baton offers to re-run it. The preview shows it. If they do re-run it, their result is there too;
- the handoff's details: who, to whom, when and why; the names of changed files and of files kept back because
  they look like secrets; the branch; the folder paths of your repo, your home folder and the session; the variable
  names (never values) in your `.env` files; which AI, the session's id, size and number of messages; how many
  secrets were redacted; your plan usage in percent, your GitHub login and your public key;
- what a teammate's watcher shows live (`baton follow`, `baton chat`): what their Claude says and the tools it runs;
- what you publish once: your public key with your computer's name, your lending rules, and your watcher's status.

A brief your AI writes, or you do, is sent as written, so keep out of it what only your teammate should read. An
**automatic brief** next to an encrypted conversation repeats nothing from it. Someone who can't open the
conversation, a cloud agent for instance, then has only your `--note` to go on. (When a push starts a cloud
agent with a token, that agent still gets the longer automatic brief, sent to it directly and not
through the repo. Started later with `baton wake`, it gets the short one, so add `--note` there too.)

baton 0.12.1 and older also left the conversation's title and the start of your last prompt readable, and copied
requests and replies into automatic briefs. Handoffs already sent stay as they were, and a new handoff of the same
session can keep earlier encrypted ones in its history.

**A conversation you sent unencrypted before can't be taken back.** An encrypted handoff doesn't carry the earlier
readable ones along in its history (baton 0.12.1 and older did). But copies can remain: on the git host, which may keep
replaced commits, in a teammate's own handoff of it, and on every computer that fetched it. When baton knows of an
earlier one, the preview and the receipt say `earlier copy`. It goes by the handoffs this computer has seen, so no such
line isn't proof that there was none.

## Threat model

Anyone who can push to the shared repo can create handoffs, just as they can push code. baton
treats every handoff as untrusted input:

- metadata is validated before anything is written;
- text from a teammate is stripped of terminal control characters, and framed as teammate text
  when it's shown to Claude;
- changed files that can run code (`.claude/`, `.github/`, `package.json`, hooks and so on) are listed when
  you pick up into Claude Code. A pickup into another tool or a cloud agent doesn't list them, so check the
  changes yourself.

Secrets are redacted from the conversation and from what you write for a handoff (brief, notes, relay
steps) before they leave your machine, unless you set `"redact": false` in `~/.baton/config.json`.
Your code is not redacted: it's sent as it is, except git-ignored files and new files whose names look
like secrets (`.env`, `*.pem` and similar), which stay behind.
Redaction is pattern-based, so only use private repos with people you trust.

A handoff only goes to a repo baton can confirm is private, with these exceptions:

- `baton init --private` vouches for one remote on a host baton can't ask (GitLab, Bitbucket).
- `"allow_unverified": true` in `~/.baton/config.json` sends when baton can't check. A GitHub repo it knows
  is public is still refused.
- `"allow_public": true` there turns the check off, for public repos too.
- A Claude cloud session that can't check a GitHub repo warns and sends.
- A remote that's a folder on disk (a local path or `file://`) is never checked, wherever that folder is.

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
a delta rather than the whole transcript. A chain restarts after 30 versions, when you start a
new session, or when an encrypted handoff follows an unencrypted one, and old versions become garbage
that git collects. Code snapshots contain only your changed files.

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
  Context re-arms after a compaction; plan limits fire once per reset window. The `PreCompact` hook
  does the same just before Claude Code compacts a conversation on its own, whatever `--threshold` and
  `--watch` say. Both follow `baton init --auto MODE`: `push` hands off, `snapshot` only keeps a local
  backup, `off` does nothing. An automatic handoff runs in the background, never blocks the statusline,
  skips the push when nothing changed, and every git call has a timeout. If it isn't sent because
  encryption is required and your teammate has no key yet, macOS and Linux show a notification. If it was sent
  but the conversation isn't encrypted, the notification says that and why.

## Caveats

- Personal “always allow” approvals and MCP server settings stay on your machine. Project settings such as `.mcp.json` can travel with the code.
- Redaction is pattern-based (Anthropic, OpenAI, GitHub, AWS, Slack and Stripe keys, JWTs,
  private keys). Treat transcripts as sensitive anyway, and only use private repos.
- Gitignored files (`node_modules`, `.env`, build output) don't travel.
- Handing off doesn't stop your own session. If you keep typing afterwards, the copies diverge.
  When you pull back, your local copy is backed up before it's replaced.
- macOS, Linux and native Windows. On Windows the background watcher (`baton watch`) isn't available (use WSL
  for it), and installs go through pipx rather than `install.sh`.

## Development

```bash
python3 tests/test_units.py      # helpers: redaction, path rewriting, iCloud detection
python3 tests/test_redaction.py  # adversarial corpus: 38 secret kinds that must go, text that must stay
tests/e2e.sh                     # fake machines, a fake cloud routine, a fake Claude, bare remotes: 290+ checks
python3 tests/xos.py state init eli leo     # first machine: set up Eli
python3 tests/xos.py state send leo eli     # second: send to Eli
python3 tests/xos.py state receive eli leo  # first: pick up (carry state/ between machines)
claude plugin validate --strict .   # plugin + marketplace manifests
```

MIT licensed.
