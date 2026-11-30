---
description: Let your Claude cloud agent pick up a teammate's "please continue" handoffs, triggered by their handoff PR (no token anywhere). Your computer can be off.
argument-hint: "[teammate's baton name]"
---

Set up the user's cloud agent so a teammate's "please continue" handoffs start it. Teammate, if given: $ARGUMENTS

Explain in one or two lines first. The agent runs in the user's own claude.ai account, on their usage, within their
`baton lend` limits. It's started by a GitHub label on the teammate's handoff PR, filtered to that teammate's own PRs,
so no token is created or shared. Their computer can be off. Below, `baton` means `baton` if it's on PATH, otherwise
`~/.baton/app/baton`.

1. Run `baton cloud prompt --for <teammate>` from inside the shared repo and read its output. It names the repository
   (owner/repo), the teammate's GitHub login and the routine prompt.
2. If the Claude GitHub App isn't installed on that repository, give them the link from the output
   (https://github.com/apps/claude) and wait until they say it's done. Installing needs the repo owner or an admin.
3. Create the routine yourself with the `/schedule` skill (or the RemoteTrigger tool, if available):
   - repository: the shared repo;
   - prompt: exactly the prompt from step 1;
   - a GitHub trigger on pull requests with the **labeled** action, with filters: labels contain `baton-continue`, and
     author is one of <teammate's GitHub login>.

   If attaching the trigger from the CLI isn't possible, walk them through adding it at
   https://claude.ai/code/routines.
4. Run `baton cloud announce --for <teammate>`. If the output says it removed a token shared by baton 0.7, tell
   them clearly to click **Regenerate** on that routine's token at claude.ai/code/routines.
5. Confirm in two lines: what will start the agent, and how to stop it (`baton lend --pause`, `baton cloud unannounce`,
   or deleting the trigger).
