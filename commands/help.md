---
description: A guided tour of baton's commands, with your own names filled in, plus what to do next.
argument-hint: "[a command or topic, e.g. cloud, lend, pull]"
---

Show the user how to use baton. Topic, if they gave one: $ARGUMENTS

1. Run `baton guide` (or `~/.baton/app/baton guide` if `baton` isn't on PATH) and show its output. Keep its grouping:
   everyday, automatic, when you're away, lending your usage, safety nets, setup.
2. If they asked about a topic, run `baton <command> --help` for it too and explain it in plain words with one
   example.
3. Then run `baton status` and, inside a repo, `baton team`, and suggest the one or two next steps that fit their
   setup. For example: no partner set yet, partner has no watcher or cloud agent, or the repo is in iCloud.
   Keep it short.
