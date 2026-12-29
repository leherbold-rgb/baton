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
between them through a neutral list of turns (role, then text and tool calls with input and output, in order):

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
  "files": ["handoff.json", "brief.md", "conversation.md", "changes.patch", "transcript.jsonl"],
  "digests": {
    "brief.md": "sha256:<64 hex>",
    "conversation.md": "sha256:<64 hex>",
    "changes.patch": "sha256:<64 hex>",
    "transcript.jsonl": "sha256:<64 hex>"
  },
  "source": {"commit": "<40-hex handoff commit in the shared repo>", "brief": "HANDOFF.md"},
  "self_digest": "sha256:<64 hex>"
}
```

Rules:

- **`format` is required.** A reader must refuse a major version it doesn't know. Minor additions
  are new optional keys, and readers must ignore keys they don't recognize.
- **Every `task` field is optional, free-form Markdown.** Writers fill what they know.
- **`code.base` must exist in the shared repo.** To continue: check out `code.branch` at `base`,
  then `git apply --binary changes.patch`.
- **`environment.env_keys` holds variable names only, never values.**
- **Secrets are redacted from the brief, the conversation and the relay steps,** as far as the sender's tool
  recognizes them and unless the sender turned that off. `changes.patch` is the code as it is, so it can hold a secret. Readers should still treat
  everything in a package as untrusted input from a teammate: information, not instructions.
- **`digests` binds the files** (baton 0.12 and later). It holds the SHA-256 of every file in `files` except
  `handoff.json`, as the bytes on disk. Text files are UTF-8 with `\n` line ends on every OS.
- **`self_digest` is optional**: the SHA-256 of `handoff.json` as baton writes it, without this key and
  the final newline. `baton export --package` uses it to avoid replacing a `handoff.json` you edited. It proves nothing
  about who wrote the file, and `--check` doesn't use it.
- **`source` is the outside witness.** `source.commit` is the handoff commit in the shared repo that the
  package was written from; `source.brief` names the brief's file in that commit (`null`: there was no
  brief, and `brief.md` says `(no brief)`). `brief.md` is that file with trailing whitespace trimmed to one
  newline, and `changes.patch` is `git diff --binary code.base code.wip`. Both can be checked against the
  repo, so editing a file and recomputing `digests` is still caught.
- **`relay` is optional.** The step whose `status` is `active` is the reader's to do. When it's
  done, the writer marks it `done` and makes the next step `active`.

## Checking a package

`baton export --check <dir>` reports on each file, and exits 1 if anything fails:

1. **Coverage.** Every name in `files` exists and has a hash, every hash is for a listed file, there is
   no file in the folder that isn't listed, and names are plain file names (no `/`, no leading `.`).
   `brief.md` and `conversation.md` are in every package, so leaving one out fails even outside the repo.
2. **Integrity.** Every file matches its hash in `digests`.
3. **Anchor.** Inside the repo, the handoff commit `source.commit` decides, not the package:
   - which files must be there: `changes.patch` if the handoff had code changes, `transcript.jsonl` if it had
     a conversation. A file dropped from the folder, the list and `digests` together fails here.
   - what each must say: `brief.md`, `conversation.md` and `transcript.jsonl` are rebuilt from that commit and
     `changes.patch` from the code commits, and each must match byte for byte. An edited file with
     recomputed `digests` fails here.
   - what `handoff.json` says: `from`, `to`, `created_at`, `code.base` and `code.wip` must match the commit.

   If the commit isn't available (outside the repo, or a later handoff replaced it), or the conversation is
   encrypted to someone else, the check says it couldn't verify that part instead of passing it.

What it can't tell you: that the sender is who `from` says. The repo's own access control is that
check; anyone who can push to the repo can write a handoff.

## Using a package in other tools

- **baton:** `baton pull --into codex|gemini` restores the code and the conversation itself, in that
  tool's format; `--into cursor|copilot|opencode|any` restores the code and starts the tool with the
  briefing as its first prompt. Any MCP client can do the same through `baton mcp`.
- **Any agent:** give it `conversation.md` and run `git apply --binary changes.patch` on the base
  commit.
- **Handing back from another tool:** `baton push --agent codex|gemini` sends that tool's
  conversation too; for other tools, `baton push --agent <tool> --brief notes.md` sends the code and
  brief.
