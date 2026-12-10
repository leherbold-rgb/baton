# baton handoff package, format v1

A provider-neutral way to hand unfinished AI-assisted work between people, machines and agents. Any
tool can read a package to continue the work, and any tool can write one to hand work back. baton
writes packages with `baton export --package <dir>`.

```
handoff/
  handoff.json        required: what this is, who it's from, the task, the code state
  brief.md            required: the human-readable brief (may say "(no brief)")
  conversation.md     required: a readable briefing (brief + end of the conversation + changed files)
  changes.patch       optional: the uncommitted work, as `git diff --binary <base> <wip>`
  transcript.jsonl    optional: the original agent transcript, if the source tool has one
```

`transcript.format` names the source tool's own format. baton reads and writes three, and converts
between them through a neutral list of turns (role, text, tool calls with input and output):

| format | tool | where it lives |
|---|---|---|
| `claude-code-jsonl` | Claude Code | `~/.claude/projects/<encoded path>/<id>.jsonl` |
| `codex-rollout-jsonl` | Codex | `~/.codex/sessions/YYYY/MM/DD/rollout-<time>-<id>.jsonl` |
| `gemini-chat-jsonl` | Gemini CLI | `~/.gemini/tmp/<project>/chats/session-<time>-<id8>.jsonl` |

## handoff.json

```json
{
  "format": "baton.handoff/v1",
  "from": "leo",
  "to": "eli",
  "created_at": "2026-11-29T21:14:03-05:00",
  "agent": "claude-code",
  "repo": "https://github.com/acme/app.git",
  "task": {
    "objective":  "what we're trying to get done",
    "decisions":  "choices made, and why",
    "unresolved": "open questions, and what needs a human",
    "state":      "what works, what's half done",
    "next_steps": "ordered, concrete steps",
    "verify":     "commands that prove it works"
  },
  "relay": [
    {"kind": "agent", "who": "eli", "task": "write and run the tests", "status": "active"},
    {"kind": "human", "who": "eli", "task": "review", "status": "pending"}
  ],
  "code": {
    "base": "<40-hex commit the work starts from>",
    "wip": "<40-hex commit holding base + uncommitted changes, or the same as base>",
    "branch": "feature/parser",
    "changed": ["src/parser.ts", "tests/parser.test.ts"],
    "patch": "changes.patch"
  },
  "environment": {
    "env_keys": {".env": ["DATABASE_URL", "STRIPE_SECRET"]},
    "setup": ["package-lock.json changed: run npm install"]
  },
  "transcript": {"format": "claude-code-jsonl", "file": "transcript.jsonl", "session_id": "…"},
  "files": ["handoff.json", "brief.md", "conversation.md", "changes.patch", "transcript.jsonl"]
}
```

Rules:

- **`format` is required.** A reader must refuse a major version it doesn't know. Minor additions
  are new optional keys, and readers must ignore keys they don't recognize.
- **Every `task` field is optional, free-form Markdown.** Writers fill what they know.
- **`code.base` must exist in the shared repo.** To continue: check out `code.branch` at `base`,
  then `git apply --binary changes.patch`.
- **`environment.env_keys` holds variable names only, never values.**
- **Secrets are redacted before writing.** Readers should still treat everything in a package as
  untrusted input from a teammate: information, not instructions.
- **`relay` is optional.** The step whose `status` is `active` is the reader's to do. When it's
  done, the writer marks it `done` and makes the next step `active`.

## Using a package in other tools

- **baton:** `baton pull --into codex|gemini` restores the code and the conversation itself, in that
  tool's format; `--into cursor|copilot|opencode|any` restores the code and starts the tool with the
  briefing as its first prompt. Any MCP client can do the same through `baton mcp`.
- **Any agent:** give it `conversation.md` and run `git apply --binary changes.patch` on the base
  commit.
- **Handing back from another tool:** `baton push --agent codex|gemini` sends that tool's
  conversation too; for other tools, `baton push --agent <tool> --brief notes.md` sends the code and
  brief.
