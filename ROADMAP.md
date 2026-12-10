# Roadmap

**Git moves code. baton moves the work behind the code:** the conversation, the decisions, what's
unfinished, and who (or which agent) carries it next.

What's shipped is in [CHANGELOG.md](CHANGELOG.md). Every item below has a first version as of 0.8. Each has a
GitHub issue for what comes next.

1. **Living task memory** ([#1](https://github.com/leherbold-rgb/baton/issues/1)). A structured brief (objective, decisions, unresolved, current state, next
   step) that Claude refreshes on its own as context fills up. Then every handoff, including
   automatic ones, ships a current brief, and nobody has to read 500 messages to get up to speed.
   Inspectable and editable, never hidden.
2. **Cloud and night-shift policy** ([#2](https://github.com/leherbold-rgb/baton/issues/2)). A configurable `continue` / `ask` / `stop` policy (run tests
   and fix lint → continue; dependencies, schema or architecture → stop and report; deploy or
   delete data → never). It goes out with every "please continue" handoff, and both the cloud
   routine and the night shift enforce it.
3. **Inbox** ([#3](https://github.com/leherbold-rgb/baton/issues/3)). One place, `baton inbox` and later a small web view, listing unfinished AI work across
   your repos: who has it, ready / running / blocked / needs review, with one-step pickup.
4. **A cross-agent handoff format** ([#4](https://github.com/leherbold-rgb/baton/issues/4)). A documented, provider-neutral package (`handoff.json`, brief,
   decisions, changes, environment, transcript where supported) that Cursor, Codex and other
   agents can export and import. `baton export` is the first step.
5. **Shareable pickup links** ([#5](https://github.com/leherbold-rgb/baton/issues/5)). `baton push --share` makes an expiring, revocable invitation (never a
   public transcript), so a new teammate installs baton and accepts the work in one step.
6. **Relay** ([#6](https://github.com/leherbold-rgb/baton/issues/6)). Route work between people and agents by stage: build → an agent writes and runs tests
   → a person reviews. It uses the accounts, usage and machines people already have.

7. **Any AI, Claude optional** (0.10). Hand off from and pick up into Claude Code, Codex and Gemini
   CLI with the conversation converted between them; Cursor, Copilot, Windsurf and any MCP client
   get code and briefs through `baton mcp`. Where this goes next, and why it matters for the
   business, is in [docs/IDEAS.md](docs/IDEAS.md).

Ideas and pushback are welcome in the issues.

## Next

- **Any AI:** read Cursor's and Copilot's conversations (they're in local databases, not files),
  keep tool calls as real tool calls when converting, and a test on a real Codex install for the
  Codex writer (covered today by format tests and the weekly CI check).
- **Inbox:** a small web view, and notifications that link straight to `baton inbox pick`.
- **Format:** an import side (`baton push --from-package`) so other tools can hand work *to* baton
  without the CLI.
- **Relay:** conditions ("if the tests fail, back to leo"), parallel steps, and relays defined once
  per repo.
- **Policy:** per-teammate policies, and the "never" list enforced in cloud runs through branch
  protection.

