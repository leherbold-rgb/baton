---
description: Set up baton in one go - install it, hook it into Claude Code, and choose whether your teammate's work continues on your plan when they run out of usage.
argument-hint: "--partner <their-name>"
---

Set up baton for the user. Arguments from the user: $ARGUMENTS

Keep this short and friendly. The user should only have to answer questions, not run commands.

1. If there's no `--partner` in the arguments, ask for their teammate's name. Then install or update baton:
   `curl -fsSL https://raw.githubusercontent.com/leherbold-rgb/baton/main/install.sh | BATON_NONINTERACTIVE=1 bash -s -- --partner <name> --no-fix`
2. Ask one question, in these words: "When <partner> runs out of Claude usage, should your Claude keep their work going
   on your plan? 1) on this computer (it has to be on)  2) in the cloud (your computer can be off)  3) not now."
   Mention the default limits in one line: up to half of their 5-hour window, a quarter of their week, 3 runs a day,
   all changeable later.
3. Do what they chose, from inside the project folder they share with their teammate:
   - 1: run `~/.baton/app/baton setup --continue local`.
   - 2: run `~/.baton/app/baton cloud prompt` and walk them through the web steps it prints (claude.ai/code/routines,
     paste the prompt, add an API trigger, generate a token). Then ask them to copy the token and type this themselves,
     so the token never goes through this chat:
     `! pbpaste | ~/.baton/app/baton cloud connect --url <the fire url> --token-stdin`
   - 3: nothing.
4. Only if it applies, and only if they agree:
   - no git repo or GitHub remote yet: `~/.baton/app/baton repo create --invite <teammate's GitHub username> --handoff`
   - the setup output lists repos stuck in iCloud: `~/.baton/app/baton doctor --fix --path <repo>`
5. End with three short lines:
   - day to day they only need `/handoff`, `/pickup` and `baton chat <partner>` (`baton guide` shows them);
   - the one line to send their teammate (from the output);
   - restart Claude Code, or reload the VS Code window, so the hooks load.
