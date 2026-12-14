# Ideas: where baton could go as a company

These are working notes, not commitments. They cover what could make baton hard to copy, and how it could
get better as more people use it. Shipped work is in [CHANGELOG.md](../CHANGELOG.md), and near-term work is in
[ROADMAP.md](../ROADMAP.md).

## Where we stand (December 2026)

- **The space is real and funded.** (Checked 2026-12-13; sources in the private competitor map.)
  - Mosaic (YC S26), whose product is now called Ocean, lets a teammate pick up where someone left
    off and reports about 2,000 installs and 37 orgs. It's the closest YC company.
  - Zed Delta (Aug 2026, a Claude Code plugin since Oct) lets a teammate join a conversation plus
    its uncommitted edits by link. Zed has raised $42M+.
  - Bellows sells cross-agent "Hand over" at $19/seat ("Your agent hit its limit. The work kept going.").
  - Entire ($60M seed, 5.4k stars) stores agent sessions as git refs a teammate can resume, without
    encryption or uncommitted work.
  - Others: Agent Relay, herdr and Jcode (YC F26/S26), SageOx (reportedly a $15M seed), Braid,
    WorkLedger, Vibivibi (hosted E2E session sharing), cct (age-encrypted, own machines only),
    SessionFS, Supafork, Kungfu, cli-continues, Warp session sharing. Skillsync (YC W26) has
    pivoted to agent skills. Lore has moved to lore.link.
  - Native tools have mostly solved resuming *your own* work elsewhere: Claude teleport and Remote
    Control, Codex handoff and `--cloud`, Cursor (now Grok Build) cloud agents, Copilot CLI `/share`.
    Handing to *another person* is still read-only or same-account in all of them. Users ask for it
    in anthropics/claude-code#98937 (open) and #11455; #40981 was closed as a duplicate.
  - YC's Fall 2026 "multiplayer AI" request is only confirmed from secondary sources so far.
- **Converting a session between AI tools is already free.** sessport, txcript (from Skillsync) and
  casr all do it. baton 0.10 does it too, but it's table stakes, not a moat.
- **Platform risk.** Anthropic, OpenAI and Google can each add sharing inside their own tool. None
  of them will build "hand your Claude work to Codex", so a neutral layer has a reason to exist.
- **What baton has that the converters don't:** it moves work between *people*, not just between one
  person's tools. That includes:
  - the code and the conversation, encrypted for the recipient;
  - a brief;
  - who owns it next (inbox, relay);
  - usage lending with limits;
  - no baton server, because it runs through a repo the team already has (unattended cloud runs
    use GitHub and claude.ai routines).
- **What isn't unique:** checking a handoff's claims. tagteam-ai, handoffmd, relevio, Succession and
  WorkLedger all check handoffs against git or evidence. No tool found combines handing off to another
  person, switching AI tools, uncommitted code, encryption to the recipient and no server.

## Customer signal to follow up

- **Caleb** asked whether baton works "when you're signed out of Claude". 0.10 now covers three
  readings of that: picking up in another AI, handing off with no AI writing the brief, and reading a
  handoff with no AI at all (`baton view`). **Ask him what he was trying to do**; his answer should
  shape what comes next. Write down every request like this one, with who asked and why.

## Possible moats

1. **Neutrality.** It's the one layer the model companies won't build, because each wants your work
   to stay in its own tool. The pitch: "work moves between people and AIs, whichever AI they use."
2. **Trust.** End-to-end encryption, redaction tested against 38 kinds of secrets, open source, and no
   server. This is for companies that won't upload agent sessions to a startup. Hard to bolt on later.
3. **The record of agent work.** Every handoff stores *why* the code changed, whichever AI wrote it.
   Search it, attach it to the PR, and onboard new teammates with it. After a few months a team's
   history is hard to leave. This is a switching cost that grows on its own.
4. **The standard.** If FORMAT.md becomes how tools exchange unfinished work (as PDF did for documents,
   or OpenAPI for APIs), every tool that adopts it makes baton more useful. Publish the spec, offer the
   adapters as a library, and get one or two tools to support it natively.

## Growth that's built in: the more people use it, the better it gets

Each idea is marked with the kind of effect it has, and what to measure to know it's working.

1. **Every handoff is an invite** (viral loop). Handing work to someone not yet on baton sends them a
   pickup link and the one-line install. Contractors hand to clients, maintainers to contributors,
   friends to friends.
   - *Measure:* handoffs per user that reach someone new, and how many of those people install.
2. **Bigger teams get more out of it** (direct network effect). With usage lending, a five-person
   team has five plans' worth of off-hours capacity. Someone is always awake to take the work, in any
   time zone, on any AI.
   - *Measure:* value per user against team size; handoffs that finish overnight.
3. **Format fixes reach everyone faster** (data network effect, opt in). An anonymous report says only
   "converting a Codex 0.99 session to Gemini 0.60 failed", with versions and an error type and never
   content. The more users, the sooner a format change is caught and fixed for everyone.
   - *Measure:* time from a tool release to a baton fix.
4. **Redaction gets better with scale** (data network effect, opt in). When someone marks something
   as "that was a secret", baton keeps only its *shape*, like `prefix_` plus 32 characters of
   letters and digits, never the value. Shared shapes make the redaction corpus stronger for everyone.
   - *Measure:* secrets that get through, per thousand handoffs, in red-team tests.
5. **Briefs get better with use** (learning loop, opt in). Did the person who received the work
   finish it without asking the sender anything? Briefs that lead to clean pickups teach the automatic
   brief what to include.
   - *Measure:* the share of pickups with no follow-up question to the sender.
6. **Shared relays** (marketplace effect). Relays that worked, like "build, then an agent writes and
   runs the tests, then a person reviews", get published as templates. More teams means more proven
   templates.
   - *Measure:* how often templates are reused.

The rules for anything shared:
- opt in only;
- never conversation or code content;
- every report readable before it's sent.

That keeps the trust moat intact.

## How it could make money

- **Free and open source:** the CLI, the format, the adapters and git-based handoffs.
- **Paid, for teams:**
  - a hosted relay, so no shared repo is needed;
  - company-managed keys, SSO and audit logs;
  - retention rules;
  - a web inbox and the searchable record of agent work;
  - analytics on where agent work stalls.
- **Avoid as the pitch:** "use your teammate's plan when you're out of usage." It's memorable, but a
  business built on stretching someone else's usage limits is fragile and may conflict with the AI
  providers' terms. Keep the feature; sell continuity and the record.

## What to prove before raising money

- **Weekly active handoffs.** The one number that matters. Target: 20 to 50 outside teams handing
  off every week.
- **Cross-tool handoffs.** The share of handoffs where the sender and receiver use different AIs.
  That's the neutrality thesis, measured.
- **New people reached.** The share of handoffs that bring in someone new. That's the built-in
  growth, measured.
- **A 30-second demo** ([DEMO.md](DEMO.md)), plus a Show HN and posts in the Claude Code, Codex and
  Gemini communities.
