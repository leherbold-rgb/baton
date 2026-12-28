# baton

**Hand an AI coding session to a teammate, or to their AI, and get it back: the same conversation and
your uncommitted code, on their machine, in Claude Code, Codex or Gemini CLI.**

For people who code with an AI assistant and share a private Git repo with someone. When you have to
leave mid-task, your teammate continues where you stopped instead of starting over.
Everything travels through your own repo (there is no baton server), and a conversation you hand to a
teammate you've named (`--partner` at setup, or `--to`) is end-to-end encrypted when you've both run setup
inside that repo with [age](https://age-encryption.org) installed. To check, `baton push --preview` says
whether it will be, and sends nothing.

**Try the whole handoff alone, in about a minute.** A pretend teammate, a throwaway folder, no setup,
no network, nothing of yours read or changed:

```
uvx --from baton-handover baton try
```

(Needs [uv](https://docs.astral.sh/uv/); nothing gets installed. Or `pipx install baton-handover`, then `baton try`.)

![baton try: you hand off to a pretend teammate, they see it in their inbox, pick up your code and conversation, and hand it back](docs/demo/try.svg)

<sub>A real run of `baton try --fast`, slowed down to read: you push (with the brief and the encryption
receipt), sam sees it in their inbox and picks it up, then hands it back. The run itself takes about
4 seconds. Recorded and rendered by the scripts in [docs/demo](docs/demo).</sub>

## What it does

You're deep in a session with Claude Code, Codex or Gemini CLI, and you have to leave mid-task.
With baton, your teammate continues the **same conversation** with your **uncommitted code** on their
own machine, **in whichever AI they use**. Or their AI keeps it going while you're both
away. When it's done, it comes back to you.

```
you ──/handoff──▶ teammate (same conversation + code)  ──▶ back to you
          └─────▶ their AI agent, within limits they set ──┘
```

> **Needs a private Git repo you both can push to.** Handoffs carry your conversation and your
> uncommitted code. baton refuses to use a public repo, or a host it can't confirm is private
> ([exceptions](docs/REFERENCE.md#threat-model)).
> Your teammate needs the same: access to that repo, git, Python 3.8+ and, for encryption,
> [age](https://age-encryption.org). No account, no server, nothing to sign up for.

## Quick start: one command each

In Claude Code, each of you runs:

```
/plugin marketplace add leherbold-rgb/baton
/plugin install baton@baton
/baton:setup --partner <the other person's name>
```

Setup asks one question: *when your teammate runs out of usage, should your Claude keep their work
going?* That's it. The plugin brings the `baton` command with it; no separate install.

Two things that trip people up:

- **`<the other person's name>` is the name baton uses for them**, which their own setup prints
  ("set up as 'sam'"): by default, their GitHub login via `gh`, the first word of their git
  `user.name`, or their computer login. Got it wrong? With age installed, and once someone else is known on the repo (they've run
  setup there or handed off), baton won't send your conversation to a name nobody there uses unless you
  confirm it. It tells you who does, and `baton init --partner <name>` fixes the default. Before that it
  can't tell, so check the name.
- **Both of you run setup inside the shared repo before the first handoff.** With age installed, setup
  publishes your encryption key to that repo, whatever you answer to its question. Until your teammate's
  key is there, a handoff to them isn't encrypted; the preview and the receipt say so.

**In Gemini CLI**, install the extension, then ask Gemini to "set up baton with <teammate>":

```
gemini extensions install https://github.com/leherbold-rgb/baton
```

**In Codex**, add the marketplace, then open `/plugins` in Codex and install **baton** (or run
`codex plugin add baton@baton`). CI installs it in the newest Codex every week and starts its MCP server; if it
fails for you, use the terminal line below:

```
codex plugin marketplace add leherbold-rgb/baton
```

**Using Cursor or something else?** From any terminal:

```
curl -fsSL https://raw.githubusercontent.com/leherbold-rgb/baton/main/install.sh | bash -s -- --partner <name>
```

That connects every AI tool it finds on your computer. Prefer a package manager?
`pipx install baton-handover` (or `uv tool install baton-handover`),
then `baton setup --partner <name>`.

## Send work

```
/handoff
```

Claude writes a short brief (goal, decisions, what's half done, next steps) and hands over your
conversation and uncommitted code. Before you send, baton shows exactly what's going.
In a terminal, run `baton push --note "what's next"` instead: your note stands in for the brief.
Outside an AI tool, baton looks for a Claude Code conversation by default. For Codex or Gemini CLI,
add `--agent codex` or `--agent gemini` to both `baton push --preview` and the send command, including
when sending work back. If baton finds no conversation, `--note` sends just the code and note.
Preview that with `baton push --preview --note "what's next"`.

This also happens **on its own**, without asking first, when your 5-hour or weekly usage or the
conversation's context is nearly full, and before Claude Code compacts a conversation. `baton init --auto off`
stops that; `--auto snapshot` keeps a local backup instead.

## Receive work

```
/pickup
```

You get your teammate's branch, their uncommitted changes and their conversation, ready for
`claude --resume`, with paths fixed for your machine. Changed your mind? `baton undo` puts
everything back. When you're done, `/handoff` sends it back to them. In a terminal, `/pickup` is
`baton pull`.

**Never used baton?** Your teammate's message has one line for you. It installs baton, clones the
repo if you don't have it, and picks up their work:

```
curl -fsSL https://raw.githubusercontent.com/leherbold-rgb/baton/main/install.sh | bash -s -- --partner leo --pickup https://github.com/team/app/tree/baton/leo
```

Already have baton? `baton pull <link>` from any folder.

Switching computers yourself? Hand off on one, run `baton pull --mine` on the other. Run
`baton keys trust <you>` once on each and those handoffs are encrypted from then on. **Until you do, they
aren't**: anyone who can read the repo can read the conversation, and the preview says so. If you lose one, remove
its access to your git host: baton can't take a computer off your handoffs yet.
[More about two machines](docs/REFERENCE.md#two-machines-one-person).

Every pickup also says what baton checked for itself, so you don't have to take the note on trust:
the last test run in the conversation (passed, failed, or edited since) and any changed file the
brief doesn't mention.

## Any AI, Claude optional

| you work in | you can hand off | they pick up in |
|---|---|---|
| Claude Code, Codex, Gemini CLI | the conversation, code and brief | Claude Code, Codex or Gemini CLI, with the conversation converted |
| Cursor, Copilot, Windsurf, any MCP tool | the code and brief | any of these, with a briefing |

```
baton connect          # connect supported tools found here
```

Then ask your tool in plain words: "hand this off to Eli", "pick up Leo's work". No Claude Code on
your computer? `baton setup` connects your other tools instead. No AI at all? `baton view` opens a
handoff as one readable page: the brief, the diff and the whole conversation.

## Keep work moving

- **See everything in one place:** `baton inbox` shows what's waiting for you, running, finished,
  or needing you.
- **Proven pickup, not "tests pass" on trust:** after a pickup into Claude Code, baton offers to re-run
  the sender's last test command on your machine (it shows the exact command and asks; `baton pull --verify`
  is your yes). After a pickup into another tool, run `baton verify` yourself. The result, its duration and
  the commit it ran on go back to the sender's `baton inbox` and `baton status`, and onto their handoff PR.
  Never in watch, night or cloud runs.
- **Let their AI continue.** When you can't continue (you're away, or out of usage), your teammate's
  Claude can pick up where you stopped: on their computer, or in the cloud with their computer off.
- **Watch and message their local run from any terminal:** `baton chat <them>`.
- **Chain people and agents:** `baton push --note "what's next" --relay "agent:eli:write the tests" --relay "human:eli:review"`.
- **Ask why a line is there:** `baton why src/net.py:42` finds the handoff that brought that line (who,
  when, which AI), its brief, and the turn whose edit wrote it, if your key can read that conversation.
  `baton log` lists past handoffs, one per line. Both fetch if history is empty. Use `--fetch` to refresh or `--no-fetch` to stay offline.

## Your agent, your usage, your rules

Everyone uses their own Claude login; baton never asks for it or shares it. When someone else's handoff
runs on **your** Claude plan, you decide everything:

| | default | change it |
|---|---|---|
| **How much** | up to half your 5-hour window, a quarter of your week, 3 runs a day | `baton lend <them> --weekly 50 --session 50` |
| **Off switch** | pause every teammate run, local and cloud, at once | `baton lend --pause` |
| **Safe to do** | run and fix tests, lint, bugs that are part of the task, docs | `baton policy` |
| **Stop and ask** | new dependencies, migrations, architecture changes, anything needing a secret | `baton policy --add-stop "..."` |
| **Never** | push to shared branches, merge, deploy, publish, delete data. The agent is told not to; runs on your computer also block common commands like `git push` and `npm publish` | `baton policy --add-never "..."` |

Runs happen in a separate working copy, so your own checkout is never touched. They wait while
you're using Claude yourself, or while your computer is busy.

## Security and privacy, honestly

- **Conversations are encrypted to the teammate you hand off to,** once their key is on the repo. Name
  them with `--partner` at setup or `--to` when you push. Repo access alone isn't enough to read
  them. Handoffs between your own two machines are encrypted once you've approved the other one
  (`baton keys trust <you>`), not before. Encryption is
  post-quantum (age's ML-KEM-768 + X25519 hybrid) when age 1.3 or newer is installed, so a recording
  of the repo today can't be decrypted by a future quantum computer; older age falls back
  to classic X25519. The receipt says which one each handoff got; `baton keys upgrade` moves
  an older key to post-quantum, and `baton init --encrypt pq-only` never sends a classic copy. baton creates a key for each person; a teammate's key is pinned the first time
  you send to them by name, or push after they've handed off, and baton refuses to send if it ever changes unexpectedly. This needs
  [age](https://age-encryption.org) (`brew install age`). Without it, baton tells you clearly that
  the conversation is readable by anyone with repo access.
- **Your teammate needs a key before you hand off.** They publish one by running `baton setup` inside
  the shared repo with age installed. Hand off before that, and the conversation goes unencrypted
  (the receipt and the preview before sending say so), unless it came to you encrypted: then baton won't send it.
  To always refuse: `baton init --encrypt required`.
- **The code, the brief and the handoff's details are not encrypted.** Anyone who can read the repo can read your
  uncommitted code (just like a pushed branch), the brief or `--note`, `baton ask` messages, the last test
  command from the conversation, and details such as file names, folder paths and times. A teammate's AI working
  for you while you watch also reports there in plain text. The conversation itself, its title included, stays
  encrypted. [The full list](docs/REFERENCE.md#what-is-and-isnt-encrypted).
- **Secrets are redacted from the conversation, brief, notes and relay steps before they leave your machine,**
  unless you set `"redact": false`. Redaction is tested
  against 38 kinds of keys, tokens and passwords plus a detector for random-looking strings. It's pattern-based, so it
  **can't guarantee** it catches everything. Look over the preview (`baton push --preview`), and
  keep the repo private.
- **Your code isn't redacted.** A key written in a source file, or in a `.env` that git tracks, goes to the
  repo as it is, just like a pushed branch. New files whose names look
  like secrets (`.env`, `*.pem`, `*.key`) stay on your machine until you commit them.
- **Nothing is ever lost.** Everything baton replaces is backed up first. Pushes and pulls are
  tested by killing baton at every step, and `baton undo` reverses a pickup.

## Install details

- **In Claude Code, Gemini CLI or Codex:** the plugin or extension lines above. They run baton from their own copy
  and need git and Python 3.8+; the first setup installs it to `~/.baton/app` for hooks and other tools.
- **From any terminal:** `curl -fsSL https://raw.githubusercontent.com/leherbold-rgb/baton/main/install.sh | bash`
- **With pipx or uv:** `pipx install baton-handover` (or `uv tool install baton-handover`), then `baton setup`.
  Update with `pipx upgrade baton-handover`. The package is `baton-handover`: `pip install baton` gets an
  unrelated project.
- **Requirements:** git and Python 3.8+ (both come with macOS's command line tools).
  [age](https://age-encryption.org) is recommended (encryption; 1.3 or newer, which apt doesn't have yet, to send to a
  teammate whose age made a post-quantum key); the GitHub CLI `gh` is optional
  (privacy checks, pickup links, cloud wake). macOS, Linux and Windows.
- **On Windows** (PowerShell or cmd, no WSL needed): install [Git for Windows](https://git-scm.com/downloads/win)
  and Python 3.8+, then `pipx install baton-handover`
  and `baton setup`. For encryption: `winget install --id FiloSottile.age`; for GitHub: `winget install --id GitHub.cli`.
  Setup, send, inbox, pick up, view and `baton try` work for Claude Code, Codex and Gemini CLI sessions (CI runs them
  on Windows), and CI hands off between real Windows, Linux and macOS machines both ways, encrypted, checking the
  code, the conversation's place and its paths. Not yet tested on Windows: a live Claude Code running baton's hooks
  there (they're written for the Git Bash it runs hooks in). Not on Windows: the
  `curl | bash` installer and the background watcher (`baton watch`); run those in
  [WSL](https://learn.microsoft.com/windows/wsl/), where baton is the Linux version. A Windows teammate joins with
  pipx, `baton setup --partner <you>` and `baton pull`, not the `curl | bash` line baton prints.

## Learn more

- [Reference](docs/REFERENCE.md): every command and how it all works
- [Handoff format](FORMAT.md): the provider-neutral package, and the session formats baton converts
- [Roadmap](ROADMAP.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

MIT licensed.

<!-- mcp-name: io.github.leherbold-rgb/baton -->
