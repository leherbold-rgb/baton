---
description: Connect Claude cloud agents to baton, so a teammate's handoff can start your cloud agent while you're away (or yours can start theirs).
argument-hint: "[receive | send <teammate>]"
---

Help the user connect baton to Claude cloud agents (cloud routines). Arguments from the user: $ARGUMENTS

baton must already be installed. If `~/.baton/app/baton` and `baton` are both missing, run `/baton:setup` first.
Below, `baton` means `baton` if it's on PATH, otherwise `~/.baton/app/baton`.

Work out which side the user is on. Ask if it isn't clear from the arguments:

**receive** - the user wants *their own* cloud agent to pick up handoffs from a teammate:
1. Run `baton cloud prompt` and show its output. It has the setup steps and the prompt to paste into the routine.
2. Walk them through it: open https://claude.ai/code/routines, create a routine on the shared repository, paste the
   prompt, add an **API** trigger, copy the **Fire URL**, and **Generate token**.
3. Tell them to send the Fire URL and token to their teammate privately, for example in a direct message, and never
   to commit them. They can revoke access any time by regenerating the token.
4. Mention that runs use *their* Claude plan usage, and that the agent pushes only to `claude/baton/...` branches.

**send** - a teammate gave the user a Fire URL and token, and the user wants their handoffs to wake that agent:
1. Ask for the teammate's name and the Fire URL. The URL isn't secret, so it's fine to paste it in the chat.
2. Don't ask for the token in the chat. Tell them to copy the token to the clipboard, then type this themselves (the
   leading `!` runs it as a shell command):
   `! pbpaste | baton cloud add <name> --url <fire url> --token-stdin`
3. Then run `baton cloud list` to confirm it's registered, and explain the options:
   - `baton push --wake` hands off and wakes the agent.
   - `baton wake <name> --note "..."` wakes it for the last handoff, with extra instructions.
   - Automatic 95% handoffs wake it too, unless it was added with `--no-auto`.
