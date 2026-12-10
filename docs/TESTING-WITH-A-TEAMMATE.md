# Testing baton on two real machines

A checklist for the first real run between two people (for example Leo and Eli). It takes about 30
minutes. The automated tests fake two machines on one computer; this checks the things only real
machines, real accounts and real GitHub can.

Write down anything that surprises you, especially confusing messages. Those are the bugs that
matter most.

## 0. Before you start

- [ ] Both: a private repo you can both push to, cloned outside iCloud (for example in `~/code`).
- [ ] Both: `brew install age` (encryption) and `gh auth login` (privacy checks, pickup links).
- [ ] Both, in Claude Code: `/plugin marketplace add leherbold-rgb/baton`, `/plugin install baton@baton`,
      `/baton:setup --partner <other person>`. Then restart Claude Code.
- [ ] Both: `baton keys` shows a key. In the shared repo, `baton team` shows the other person after
      their first push.

## 1. The basic handoff (A → B → A)

- [ ] A: in a Claude session with an uncommitted change, run `/handoff`. Check that the preview looks
      right: files, "encrypted so only A and B can read it", redactions.
- [ ] B: `/pickup`, then `claude --resume <id>`. Ask "what were we doing?" B's Claude should know.
- [ ] B: make a change, then `/handoff`. A: `/pickup`. Is it the same conversation, continued?
- [ ] A: `baton undo` right after a pickup. Is everything exactly as it was?

## 2. Safety

- [ ] Paste a fake secret into a Claude message (for example
      `DATABASE_URL=postgres://admin:S3cr3tPassw0rd@db.example.com/app`), then
      hand off. The preview should say it was redacted, and B shouldn't see it.
- [ ] Put a `.env` file and a `server.pem` in the repo (untracked), then hand off. They should be
      listed as "kept here".
- [ ] A third person with repo access (or `git log --all -p` on the repo) shouldn't be able to read the
      conversation: only `session.jsonl.age`, no readable text.

## 3. When you run out of usage

- [ ] B: `/baton:setup`, then choose "on this computer". `baton team` (on A) shows B's watcher online.
- [ ] A: `baton push --wake --note "add a test for X"`. B's machine starts a run.
- [ ] A: `baton follow B`. You can see it working, then `baton export --from B-night` to read the
      result.
- [ ] A: `baton chat B` and type a follow-up. B's Claude does it next.
- [ ] B: `baton lend A --runs-per-day 1`, then hand off twice. The second run should be refused.

## 4. Cloud (optional)

- [ ] B: `/baton:cloud`. The Claude GitHub App is installed, the routine and label trigger are
      created, and `baton cloud announce` is done.
- [ ] A: `baton push --wake`. The receipt says it woke B's cloud agent through the handoff PR. The
      routine run appears at claude.ai/code/routines, and its result comes back as `B-cloud`.

## 5. Another AI (optional)

- [ ] Whoever uses Codex or Gemini CLI: `baton connect`, then restart it.
- [ ] In that tool, ask it to "hand this off to <the other person>". It should preview first, then send.
- [ ] The other person: `/pickup` in Claude. Ask "what were we doing?". It answers from the *Codex or
      Gemini* conversation, with a note at the top saying where it came from.
- [ ] Hand it back, then `baton pull --into codex` (or `gemini`). The printed `codex resume` /
      `gemini --resume` command opens the conversation, continued.
- [ ] `baton view` opens the handoff in your browser: brief, diff and conversation.

## 6. Report back

Open an issue (or tell Leo) with: what you ran, what you expected, what happened, and the output of
`baton doctor`. Anything under `~/.baton/baton.log` is useful too. It contains no conversation
text, but look it over before sharing.
