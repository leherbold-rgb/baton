# The 30-second demo

The goal is one recording that makes someone say "wait, it's the *same* conversation?". Real
machines, real Claude Code, no cuts in the middle of the handoff.

## Setup (before recording)

- Two machines, A (sender) and B (receiver), side by side or as a split screen. Both have baton set
  up against the same private repo (`/baton:setup --partner …`).
- On A, a Claude Code session that's clearly mid-task: a half-built feature with a visible
  uncommitted diff. A small web page or a failing test works best, because the viewer can see it.
- The repo is fresh on B (`git pull`), and the terminal font is big enough to read on a phone.

## Shot list

| time | screen | what happens |
|---|---|---|
| 0–4 s | A | Claude is mid-task. Overlay: "11:48 PM, out of usage". |
| 4–9 s | A | Type `/handoff`. Claude writes the brief; baton shows what it's about to send and you confirm. |
| 9–12 s | A | The receipt: ✓ conversation · ✓ encrypted for eli · ✓ code · ✓ verified. |
| 12–18 s | B | `baton pull` (or `/pickup`), then `claude --resume …`. |
| 18–26 s | B | Ask Claude: "what were we doing and what's next?" It answers from **A's** conversation, then makes the next change. |
| 26–30 s | end card | "baton: hand your Claude Code work to a teammate. github.com/leherbold-rgb/baton" |

**Variant (night shift):** A runs out of usage; B's computer is idle; `baton follow` on A shows B's
Claude working, line by line. End on `baton inbox` showing "done".

## Tips

- Record each machine with its own screen recorder, then cut them together on one timeline.
- Don't speed up the handoff itself. It's fast enough, and real speed is the point.
- Keep the brief on screen long enough to read one line of it. It shows this isn't just copying
  files.
- Post it with the problem first ("Claude Code has a weird problem…"), not the feature list.
