# Roadmap

**Git moves code. baton moves the work behind the code:** the conversation, the decisions, what's
unfinished, and who (or which agent) carries it next.

What's shipped is in [CHANGELOG.md](CHANGELOG.md). Next, roughly in this order. Each item has a
GitHub issue to discuss or claim.

1. **Living task memory.** A structured brief (objective, decisions, unresolved, current state, next
   step) that Claude refreshes on its own as context fills up. Then every handoff, including
   automatic ones, ships a current brief, and nobody has to read 500 messages to get up to speed.
   Inspectable and editable, never hidden.
2. **Cloud and night-shift policy.** A configurable `continue` / `ask` / `stop` policy (run tests
   and fix lint → continue; dependencies, schema or architecture → stop and report; deploy or
   delete data → never). It goes out with every "please continue" handoff, and both the cloud
   routine and the night shift enforce it.
3. **Inbox.** One place, `baton inbox` and later a small web view, listing unfinished AI work across
   your repos: who has it, ready / running / blocked / needs review, with one-step pickup.
4. **A cross-agent handoff format.** A documented, provider-neutral package (`handoff.json`, brief,
   decisions, changes, environment, transcript where supported) that Cursor, Codex and other
   agents can export and import. `baton export` is the first step.
5. **Shareable pickup links.** `baton push --share` makes an expiring, revocable invitation (never a
   public transcript), so a new teammate installs baton and accepts the work in one step.
6. **Relay.** Route work between people and agents by stage: build → an agent writes and runs tests
   → a person reviews. It uses the accounts, usage and machines people already have.

Ideas and pushback are welcome in the issues.
