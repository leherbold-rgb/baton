---
description: Install or update baton (hand this Claude Code session and its uncommitted work to a teammate), wire it into Claude Code, and check your repos for iCloud problems.
argument-hint: "[--partner <their-name>]"
---

Set up baton for the user. Arguments from the user: $ARGUMENTS

1. Run this one command (it installs baton to `~/.baton/app`, or updates it if it's already there):

   ```bash
   curl -fsSL https://raw.githubusercontent.com/leherbold-rgb/baton/main/install.sh | bash -s -- $ARGUMENTS
   ```

2. Summarise the output in a few lines: the name baton picked for them, and that the statusline, hooks,
   `/handoff` and `/pickup` are installed.
3. If the output lists repos that live in iCloud, each with a `fix:` command, explain in one line that git
   times out in iCloud-offloaded folders. Ask which ones to move. Run `~/.baton/app/baton doctor --fix --path <repo>`
   only for the repos they approve. It is non-destructive: the iCloud copy is left as it is.
4. If the project has no git repo yet (or no GitHub remote), offer to make one: `~/.baton/app/baton repo create
   --invite <teammate's GitHub username> --handoff` creates a private GitHub repo, pushes the folder and invites them.
   Only run it if the user agrees.
5. Mention continuation once. If their teammate's agent should keep working on their handoffs while they're away,
   the recommended way is the teammate's **cloud agent** (`baton cloud prompt` on the teammate's side; their computer
   can be off). The alternative is `baton watch --install --from <user's name>` on the teammate's computer, which has
   to stay awake. Either way the teammate sets limits with `baton lend`.
6. Give a short tour: run `baton guide` and walk the user through it in a few lines (handing off, picking up,
   automatic handoffs, waking a teammate's agent, lending usage). Say that `/baton:help` shows it again any time.
7. Finish with the invite line from the output, for their teammate to run, and tell them to restart Claude Code
   (or reload the VS Code window) so the new hooks and statusline load.
