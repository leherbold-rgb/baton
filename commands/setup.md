---
description: Set up baton in one go - install it, hook it into Claude Code, and choose whether your teammate's work continues on your plan when they run out of usage.
argument-hint: "--partner <their-name>"
---

Set up baton for the user. Arguments from the user: $ARGUMENTS

Keep this short and friendly. The user should only have to answer questions, not run commands.

Say this once, up front: baton works through a **private** git repo they share with their teammate. Handoffs carry
their conversation and uncommitted code, so baton refuses public repos and any host it can't confirm is private.

1. If there's no `--partner` in the arguments, ask for their teammate's name. Then set baton up:
   `BATON_NONINTERACTIVE=1 baton setup --partner <name> --no-fix`. This plugin puts `baton` on your PATH; the first
   setup installs baton to `~/.baton/app` so its hooks keep working when the plugin updates. If `baton` isn't found
   (an older Claude Code), or to update baton later, run instead:
   `curl -fsSL https://raw.githubusercontent.com/leherbold-rgb/baton/main/install.sh | BATON_NONINTERACTIVE=1 bash -s -- --partner <name> --no-fix`
2. Ask one question, in these words: "When <partner> runs out of Claude usage, should your Claude keep their work going
   on your plan? 1) on this computer (it has to be on)  2) in the cloud (your computer can be off; nothing secret is shared)  3) not now."
   Mention the default limits in one line: up to half of their 5-hour window, a quarter of their week, 3 runs a day,
   all changeable later. If step 1's output says something "stays on", tell them what it is, that 3 stops it, and that
   they can also leave it as it is.
3. Do what they chose, from inside the project folder they share with their teammate. Below, `baton` means `baton` if
   it's on PATH, otherwise `~/.baton/app/baton`:
   - 1: run `baton setup --continue local`.
   - 2: follow `/baton:cloud` (it creates their cloud routine with `/schedule`, triggered by the teammate's handoff PR
     label, so no token is ever shared).
   - 3: run `baton setup --continue off`, also when nothing seemed to be on. If it says something can still
     run, tell them.
   - leave it as it is: nothing.
4. Only if it applies, and only if they agree:
   - no git repo or GitHub remote yet: `baton repo create --invite <teammate's GitHub username> --handoff`
   - the setup output lists repos stuck in iCloud: `baton doctor --fix --path <repo>`
5. End with three short lines:
   - day to day they only need `/handoff`, `/pickup` and `baton chat <partner>` (`baton guide` shows them);
   - the one line to send their teammate (from the output);
   - restart Claude Code, or reload the VS Code window, so the hooks load.
