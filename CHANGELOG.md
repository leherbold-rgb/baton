# Changelog

## 0.13.2

Two fixes for handoffs reaching the wrong place: the retry command a push prints, and joining a repo as a new teammate.

- The retry shown outside a repo keeps the session, recipient and `--preview`, so previewing won't send a different conversation.
- Push, preview and snapshot report secrets removed from notes and briefs. Preview also says when redaction is off.
- If a push with just code and a brief fails, baton tells you where it saved the brief.
- `baton repo create --dry-run` warns that a push includes any secrets in existing commits.
- `baton setup` skips other people's handoffs when the person who invited you hasn't sent one yet. It shows the command to pick theirs up later.
- `baton repo create` tells you when an invitation fails and how to retry it without creating the repo again.

## 0.13.1

Pull and undo keep your own work in many more cases, conversations keep their order when they move between tools, and
redaction and encryption close several gaps.

- **`baton pull` and `baton undo` stop during an unfinished merge, rebase, cherry-pick or revert**, so your conflict resolutions are kept, even with `--force`.
- **A push whose code is refused no longer sends the conversation on its own.**
- **Undo brings back your own changes even if another worktree of the repo stashes something at the same moment.**
- **A conversation that once came to you encrypted stays private**, even if a later copy arrived unencrypted and you undo that pull.
- **Two key upgrades at once can't lose the old key**, so handoffs already sent to you still open.
- **Stopping push, pull or undo with SIGTERM cleans up** the temporary copies of the handoff.
- **Your Git hooks no longer run during a handoff**, so a failing hook can't stop one halfway.
- **Undo restores a file name whose capital letters changed** on macOS and Windows.
- **Pull warns when only Git LFS pointers arrived** and names the files to ask for.
- **Push warns when a teammate's last handoff used a key they haven't published**, because that computer may not be able to read your reply.
- **`baton lend --pause` says when cloud runs may still start** because the pause hasn't reached the remote.
- **With two Claude Code conversations under one ID, push picks the one from this repo** or asks which. Pull no longer overwrites one of two Codex conversations with the same ID.
- **Conversations saved with a UTF-8 byte-order mark keep their first message.**
- **`baton uninstall` also removes the MCP servers and skills it added to other tools**, and restores your status line after an upgrade from 0.13.0 if a backup has it.
- **Connecting Codex keeps your comments** above the next table in its config.
- **Suggested commands keep your options:** the sender, the tool, `--no-code` and Windows quoting. After you trust a new machine, baton reminds you to send again.
- **A slow fetch or push says which one timed out.**
- **Redaction keeps `%DB_PASSWORD%` placeholders in URLs.**
- **Damaged lending history no longer resets usage limits.** Baton stops and names the file to check.
- **A `keep_backups` in config.json that isn't a whole number now says so** instead of crashing.
- **Re-exporting a package leaves hard-linked backups alone:** it stops and asks for an empty folder.
- **Cloud runs stop when you lend a teammate zero 5-hour or weekly usage.**
- **`baton wake` and `push` won't use a saved cloud token if its owner's announced list leaves you out.** To cut a token off, regenerate it.
- **`baton wake` stops if it can't fetch your teammate's latest rules**, so it won't miss a new pause.
- **On Windows, a shared repo on a drive that isn't connected** is no longer mistaken for a server that baton can't confirm is private.
- **Windows snapshots made without the Git index** keep edits to tracked files in subfolders even when their names match an exclusion for untracked files.
- **Session backups made on Windows** preserve subfolders for subagent conversations when restored on macOS or Linux.
- **Uninstall leaves Claude settings untouched** when there are no baton hooks or status line to remove.
- **`baton try` cleans up its sandbox** when stopped with SIGTERM.
- **A missing or public remote, and a branch with your own commits, now say what to do next.**
- **The public-repo check looks at where you push**, when a remote fetches from one GitHub repo and pushes to another.
- **`baton verify --yes` shows a new teammate's command first,** once you've been shown someone else's here.
- **Pull no longer looks into another repository** when their code puts a link where a submodule was.
- **Undo stops while a pull is still running in the same folder**, so your uncommitted changes can be restored once it finishes.
- **Push and undo work in repos with very long folder names.**
- **Push suggests the closest teammate when you mistype `--to`,** and warns even when encryption is off or `age` is missing.
- **Redaction no longer damages nested JSON with `true` or `null`, `Optional[str]` annotations or `%(password)s` placeholders.**
- **Setup and handoffs work when your Git identity is set only in the repo.**
- **Connecting or removing baton keeps an indented table after its Codex config block.**
- **With git older than 2.41, a sparse checkout refuses a pull whose uncommitted changes add files,** because it can't tell whether they would be checked out.
- **Pull tells you when a handoff is already here** and skips the extra stash if your code and conversation still match. Add `--force` to pull it again.
- **An empty pull tells you to ask your teammate to run `baton push`.**
- **Pull shows where it saved the subagent files** alongside the saved conversation path.
- **Ctrl-C at “Send it?” confirms that nothing was sent.**
- **Teammates on Windows now see their own install line:** pipx, then setup and pull.
- **Push stops if `age` is missing and you name a teammate whose key you trust**, instead of sending in the open.
- **A push to everyone stops when a teammate's key changes**, even if another teammate can still read the handoff.
- **`baton keys trust` refuses a key ending for a teammate** instead of ignoring it.
- **Keys in tool logs are hidden even next to invalid UTF-8.** So are passwords like `StrongPass123!` in environment dumps and letters-only passwords in database URLs.
- **Conversion between tools no longer drops messages** that contain Unicode line separators, Gemini requests starting with a path, or Codex turns behind unknown records.
- **The MCP server sends only on `preview: false`**, survives bad parameters and reports a failed preview as an error.
- **New files matching your exclusions stay out even when Git sees a rename.**
- **Pull and undo keep the right branch when a tag has the same name.**
- **`baton inbox pick` rejects zero and negative numbers.**
- **Pull stops before a sparse checkout can silently drop incoming edits.**
- **Push warns about untracked nested repositories and leaves them out**, and handles thousands of excluded files.
- **`baton export -o` leaves existing files alone**, and `baton uninstall` restores your whole status line.
- **A human relay step waits for the person**, and an agent step wakes its registered cloud routine without `--wake`.
- **`baton watch` survives a full disk** without repeating runs, and picks up messages left behind by an interrupted run.
- **Chat shows live replies while you send**, and sends lines like `--help`.
- **Connect leaves broken agent settings alone**, and setup lists only tools that connected.
- **`baton update` says when the install failed.**
- **On a Mac without the Command Line Tools, the installer stops early** and names the command to run.
- **The command reference shows the arguments commands need,** for cloud runs, package export, wake notes and lending limits.
- **A damaged list of trusted keys no longer makes baton accept a changed key.** Push stops instead of encrypting to it, and says how to check the keys again.
- **Two first runs at the same time now use the same encryption key.** A run during a key upgrade waits for the new key.
- **`baton ask` messages sent back to back during a run now run oldest first**, not only the last one. A handoff sent between them still replaces the earlier ones.
- **`baton undo` restores a Codex or Gemini conversation replaced by a pull.** It also saves any turns you added since the pull.
- **Push warns about local submodule changes and continues the handoff.** Uncommitted submodule pointer moves are left out of the snapshot.
- **Pull shows the Git command to update submodules whose checkouts differ from the restored commit.** Pull and undo leave their working directories alone.
- **Baton shows a progress message when preparing a conversation file of 10 MiB or more.**
- **`baton verify --yes` shows the command again if it can't read the previous record.** Run it again to approve the command.
- **An unpublished `baton lend --pause` stays in force here even if another computer's clock runs ahead.**
- **On Linux, setup leaves hooks for programs named `Baton` alone.**
- **The watcher uses the tighter of your local and published lending limits for each teammate.**
- **Package export stops before writing if a package file is a symbolic link.**
- **`baton repo create` checks your GitHub login before changing your project.**
- **Baton tells you when it runs out of space or can't access a folder.** A failed write keeps your previous
  undo record intact, and push warns if it can't read any entries in a JSONL conversation.
- **When a computer can't open a conversation, the suggested retry keeps your `--into` choice.** If a resend
  reaches only you, baton tells you which teammates need another copy.
- **Baton reminds you to check with your teammate before trusting a new machine.** The instructions for trusting
  your own computers also say to use the latest baton on each.
- **`baton gate` stops a cloud run if the request is empty or unreadable.**
- **`baton setup` says when it couldn't check whether your cloud agent is still taking handoffs** after a failed fetch.
- **`baton pull` and `baton undo` back up ignored files, folders and conversation files before replacing them.** Both leave symlink targets alone. Undo also checks for staged edits.
- **An empty `baton inbox` tells you where to start.** If you're outside a repo and baton knows no projects yet,
  it suggests running `baton inbox` once inside the shared repo.
- **A briefing keeps what the AI said between commands** when shortening a long turn already moved between tools.
- **`baton undo` names only stashes from this worktree.** After an interrupted pull it points you to the previous
  conversation backup, and when you continue an imported conversation it saves the subagent files before removing them.
- **A conversation picked up in another tool now reads in the order it happened.** Moving between Claude Code, Codex and
  Gemini CLI used to put everything the AI said in a turn first, then all its commands and their output below. Now each
  command sits where it was run, in both directions, and in `baton view` and the briefing too. A conversation
  you already picked up stays as it is.
- **A long turn keeps its ending in a briefing and in an automatic brief.** Both used to keep only the start, so the
  AI's conclusion could be cut off. Now they keep the start and the end, and a briefing says how many commands it left out.
- **Pulling twice no longer leaves your own changes behind when you undo.** `baton undo` only knew the last pull, so after a
  second one your uncommitted changes stayed in `git stash` while it said they were back. Now each `baton undo` reverses
  one pull, tells you when there is an earlier one to undo, and names any stash a pull made that still holds changes. If
  the stash with your changes is gone, it says so and how to get them back.
- **`baton undo` keeps what you did after the pull.** Commits you made on the pulled branch are saved on a `baton-backup/`
  branch, and a conversation you continued is saved before it's removed or replaced. A new file that looks like a secret
  (`.env`) now stops the undo, as other changes do. Files added next to the conversation (a subagent's, for example) and
  git-ignored files your old branch replaces are copied first. A file that only your teammate's uncommitted `.gitignore`
  was hiding is kept, or saved in `~/.baton/backups` if you had one by that name before the pull.
- **What you had staged before a pull comes back staged when you undo.** If your branch changed too much for that, your
  changes come back unstaged and the staged version is saved on a `baton-backup/` branch. If they conflict, undo still
  finishes, and they stay in `git stash`.
- **`baton undo` after a pull without code** no longer says which branch you're back on: it leaves your code as it is.
- **`baton undo` after an interrupted pull** no longer takes out the stash of a pull you made a few seconds earlier.
- **`baton undo` in the folder of an automatic run** no longer moves or deletes your own branch with the same name as
  your teammate's.

## 0.13.0

Handoffs between your own two computers can be encrypted, encrypted handoffs give less away, and pauses and limits hold
on every computer you use.

- **Handoffs between your own two computers can now be encrypted without extra steps each time.** Run
  `baton keys trust <you>` once on each, and a plain `baton push` is encrypted to your other machine. Before, it went
  unencrypted even then, unless you added `--to <you>`. Until you approve the other machine it still goes unencrypted;
  the preview, the receipt and `baton setup` on the second machine say how to change that.
- **With another machine approved, a push that names nobody is never sent unencrypted.** If others
  are on the repo but none has a key yet, or one is new to you, baton asks you to add `--to <name>`. If your approved machine's key changes or
  disappears from the repo, handoffs for just you stop until you run `baton keys trust <you>` again.
- **A conversation that came to you encrypted is no longer sent on unencrypted.** Handing back from a computer that hadn't
  approved the other one, or handing a teammate's conversation to someone without a key, used to put it in the repo for
  everyone with access. baton now refuses, saves it on your computer and says what to run. This covers
  conversations you pull from this version on, in the session baton imports them into; `baton init --encrypt off` still
  sends everything unencrypted.
- **A teammate who has run `baton setup` but never handed off now counts.** A push that named nobody said "no teammate has
  published an encryption key yet" and went unencrypted. Now, if nobody else has handed off on the repo, it's encrypted
  to them and baton names them, unless you've approved another computer or require encryption: then it asks you to name
  them first. A computer of yours you haven't approved gets only the code and brief from such a handoff.
- **An encrypted handoff no longer carries earlier unencrypted ones along.** If you handed off a conversation
  unencrypted and later encrypted, the readable version stayed in the history of the new handoff, while the receipt said
  only you or your teammate could read it. The first encrypted handoff now starts a fresh history. baton can't take back
  what was already sent: a copy can still be on the git host and in clones. The preview and the receipt now say so when
  this computer knows of an earlier unencrypted handoff.
- **The reference now says what to do when you lose a computer:** what it can still open, what stops it, and what can't be
  undone. baton can't take a computer off your handoffs yet.
- **`baton keys trust <you>` now shows the end of each key and asks.** It used to approve every key published under your
  name at once, and anyone who can push to the repo can publish one. In a script, add the last 12 characters of the key.
- **An encrypted handoff no longer shows its title or your last prompt to everyone with repo access.** They were
  readable next to the encrypted conversation (the title in the commit message too). Your teammate's `baton pull`
  reads the title from the conversation. Before that, and in a baton older than this one, it says "untitled";
  `baton log` shows the brief's first line. Handoffs already sent stay as they were.
- **An automatic brief no longer repeats an encrypted conversation.** Handing off from Codex or Gemini CLI without a
  brief (or with `--auto-brief`) copied your requests and the last reply into a brief anyone with repo access can read.
  Next to an encrypted conversation it now leaves them out, and the receipt says so. A teammate's cloud agent can't
  open the conversation, so add a `--note` for it. Without encryption nothing changes.
- **The preview now shows the last test command too**, because it isn't encrypted: your teammate's baton offers to
  re-run it. The reference now lists what is encrypted and what anyone with repo access can read.
- **`--to` and `baton ask` no longer use up your relay step.** After you picked one up, your next push in that repo went
  to the relay's next person even if you named someone else, and so did `baton ask`. Now naming someone else leaves the
  step open. A push that names nobody still finishes the step, and the preview and receipt now say who it goes to and why.
- **A relay step is done only once its handoff has gone out.** A preview, a "no" at "Send it?" or a push that failed used
  to end it, so the real push went to your default partner.
- **When `baton export --package` replaces an earlier package, nothing of the old one stays behind.** The earlier
  conversation or patch stayed there when the new handoff had none.
- **A handoff for someone else no longer starts your Claude.** With three people on a repo, `baton ask eli` could also
  start Sam's, if Sam's `baton watch` or cloud agent takes work from the same person. Both now skip handoffs addressed
  to someone else; one that names nobody still runs. They go by the name in your baton, so your teammate's `--partner`
  or `--to` has to match it; if it doesn't, the watcher's log says who the handoff was for. `baton wake <name>` says so
  when your last handoff was for someone else.
- **`baton cloud unannounce` now stops your cloud agent.** Your teammates' baton stopped starting it, but its own check
  let a run through if the `baton-continue` label was put on a PR by hand. It also stops runs started with a token
  you gave a teammate. If you unannounced with an older baton, run it once more. It now names the repos it reached,
  says so when it couldn't be shared, and names other repos where this computer last saw your agent announced.
- **Answering 3, "not now", to "keep their work going?" stops what an earlier yes started on that computer**: the
  background watcher (for every teammate it covers) and your announced cloud agent. `baton setup --continue off` does the
  same. Before, both kept running. Pressing Enter turns nothing on or off. If something is on, setup says so instead of
  saying their work won't continue, also when an earlier `unannounce` didn't get through. A cloud agent you announced
  only from another machine stays on, and you're told where and how to turn it off. If you started a `baton watch`
  yourself, you're told it's still running. A typo is asked again.
- **Two cloud runs at once can't both use the last run of the day.** Each run is now counted before it starts, one at a
  time, and one that can't be counted doesn't start. A damaged count, or damaged rules on the repo, stop a cloud run too.
- **A newer handoff from someone you haven't allowed no longer keeps your cloud agent from an allowed one.**
- **A message to a watcher whose last worktree was deleted now starts from the sender's work.** It used to carry on in a
  new worktree without their code. If that worktree is there but can't be opened, or the message itself can't be
  read or is empty, it waits instead of being dropped or run without its text.
- A cloud agent uses the baton version named in its prompt: after updating, paste `baton cloud prompt` into your routine
  again to get these checks there. (`unannounce` works without that, if the prompt already has the `baton gate` step.)
- **`baton init --auto off` now stops every automatic handoff of your sessions.** The one just before Claude Code
  compacts a conversation ignored the setting and still sent the conversation and code; with `--auto snapshot` it
  sent them too. Now `off` sends nothing and `snapshot` only keeps a local backup. Once updated, there's nothing to
  set up again, and `baton push` works as before. Setup no longer says "auto handoff at 95%" when you've turned it off.
- **An automatic handoff no longer wakes a cloud agent you added with `baton cloud add --no-auto`.** If that teammate
  had also run `baton cloud announce`, baton still started their agent through your handoff PR. `baton push --wake`
  still wakes it.
- **You're told when an automatic handoff is held back.** If encryption is required and your teammate has no key, their
  key changed, or nobody on the repo uses that name, nothing was sent and only a log file said so. On macOS and Linux
  a notification now says why. The conversation is still backed up locally.
- **A key baton recognizes in a relay step is now redacted.** The text you gave `baton push --relay` was sent as you
  typed it, readable in the repo by anyone with access. It's now cleaned like notes and briefs, and one that came in
  with an older handoff isn't sent again in your next handoff. If you ever put a real key in a relay step, change it.
- **The start of a key no longer slips through where baton shortens text.** The last prompt, last test command,
  automatic brief, live view and the title of a Codex or Gemini CLI session were cut to length first and redacted
  after, and half a key doesn't look like one. They're now redacted first. The live view (`baton follow`) also uses your own `redact_patterns`.
- **What `try`, `setup`, `push`, `pull`, `undo` and `doctor` print is shorter and plainer.** Setup now ends with the line to
  send your teammate, and in Claude Code, `baton pull` shows how to hand back before how to resume. `baton doctor` no
  longer says the GitHub CLI is needed: it's optional.
- **Your own `handoff` or `pickup` skill is no longer overwritten or deleted.** `baton setup`, `install` and `update`
  replaced a Claude Code skill of that name without a word, and `baton uninstall` deleted its whole folder. Now baton
  leaves a skill that isn't its own, says so and names the command to use instead. The same goes for a skill called
  `baton` in the folders `baton connect` writes to. If you edited baton's own skill, an update still replaces it, but
  your copy is saved in `~/.baton/backups/skills` first and you're told where (except by the `baton update` that brings
  you this version: the older baton runs that one). If the copy can't be saved, baton leaves the skill as it is and says
  so. `baton guide` lists `/handoff` and `/pickup` only where they're baton's.
- **Working alone on two computers, baton now tells you the next command.** The receipt said "your teammate runs", and
  on your other computer `baton pull` said there was nothing to pull. The receipt of a push that names nobody, that error,
  `baton inbox pick` and `/pickup` now name `baton pull --mine`, and setup without a partner says how to add your other computer.
- **A computer of yours that can't open a conversation now says how to fix it.** It used to say "encrypted for leo, not
  you" to Leo. Now it names what's missing (age, setup, or approval from the computer that sent it) and what to run where.
- **The notification of an automatic handoff now says when the conversation wasn't encrypted, and why.** Before, only
  the terminal output said so, and nobody is watching that.
- **Clearer messages about keys.** A push stopped by a changed key no longer says "encryption is required" unless you
  set that. The receipt no longer calls this computer's key old when it's your other computer's. `baton keys upgrade`
  reminds you to approve the new key on your other computers, and `baton keys trust <you>` says to check the ending, or
  to run setup on the other computer first.
- **Without git, baton now says so and how to install it.** `baton try`, `push`, `pull` and other commands that need git
  ended in a Python traceback, and setup stopped halfway. On a Mac without the command line tools, some said you weren't
  in a project repo. Now setup checks first, and a push still keeps a local backup of the conversation.
- **A password in double quotes in a conversation is now redacted like one without quotes.** `DB_PASSWORD="..."`,
  `API_KEY: "..."` and `--password "..."` were caught in a brief or note but not in the conversation itself. If one
  was in a conversation you handed off, change it. A comma or an escaped quote in the password no longer leaves part
  of it behind, and `os.environ["API_KEY"] = "..."` and `--token "..."` are caught too.
- **`mysql -p...`, `sshpass -p ...`, `docker login` and `Bearer ...` at the start of a line in a conversation are now
  redacted.** They were only caught further into a line.
- **Redaction no longer damages lines of a conversation.** A random-looking token at the start of a line, a quoted
  `-----BEGIN ... PRIVATE KEY-----` or a token count in the millions could leave that line of the session file
  unreadable, so the message could be missing for your teammate. Token counts and limits now stay as they are.
- The README, reference and guide now say what redaction covers (the conversation, brief, notes and relay steps, not
  your code) and when a handoff can go to a repo baton can't confirm is private.
- **`baton guide` follows `baton init --auto`.** It said baton hands off on its own even when you had set `off` or
  `snapshot`.
- **The pickup warning no longer misses a file you've changed too.** `baton pull --preview` and the heads-up
  before a pull skipped the first file in `git status` when it was modified or deleted but not staged. Your
  version was stashed either way; now you're told first.
- **Setup publishes your encryption key to the private repo you run it in, whatever you answer.** Answering "not
  now" to "keep their work going?", or running setup with nobody there to answer, used to skip it, so a teammate's
  first handoff to you went unencrypted. Run outside a repo, setup now says the key isn't published yet. Lending
  rules you already published from another machine are kept. (`setup --cloud` still publishes no key.)
- **A second machine no longer hides the first one's key.** If your first machine had only ever pushed, publishing
  a key from another one made teammates' baton stop sending, or encrypt to the new machine only. Both keys are
  now published, and teammates keep using the one they already trust.
- **Two of your machines publishing at the same moment no longer drop each other's key.** The last one used to
  replace what the other had just written. baton now replaces only the version it read; if that changed, it
  reads again and adds to it.
- **A pause set on one machine is no longer lifted by another.** `baton lend <name>`, `baton cloud announce`,
  `baton keys upgrade` and turning on "keep their work going" shared all of that machine's rules, so they could undo
  a `baton lend --pause` and the limits you had set elsewhere. Now a command changes only its own setting, and the
  newest `--pause` or `--resume` counts, whichever machine it came from. Update baton on all your machines: an older
  one still shares everything it has.
- **A running `baton watch` obeys rule changes right away.** It read your settings once, when it started. A pause,
  a resume or a new limit now counts from its next check, and so does a pause from your other machine. A run that
  has already started isn't stopped.
- **Setup tells you when another machine already uses your name in that repo.** Its key is kept, so a laptop that
  only ever pushed isn't shut out. If it isn't yours, you now know to pick another name.
- **`baton export --check` no longer calls a package broken because you can't read its conversation.** For a handoff
  encrypted to someone else it now says that part can't be checked.
- **The webhook no longer gets a password saved in the remote's address.** The repo address it sends is now cleaned the
  same way as everywhere else.
- **If you were shown a teammate's test command, `baton verify --yes` won't run a different one.** When they pushed
  another since `baton pull` or `baton verify` showed you theirs, it shows the new one and stops. If you weren't shown
  one yet, `--yes` still runs it. A command with a `..` path (`tests/../x.sh`, `pytest "../tests"`) now always needs a
  person to read it first.
- **`baton export --package` never overwrites files it didn't write, or that you changed since.** Pick an empty folder,
  or a package from this version on that you haven't edited, `handoff.json` included. baton can't tell whether a
  package from an older version was edited, so it leaves that one alone too.
- **A `baton init --private` confirmation no longer covers other ports on the same host**, which can be another server.
  Ports 22, 80 and 443 still count as the plain address. If your git server uses another port, run it once more.
- **On Windows, running setup twice no longer puts baton's statusline inside itself** (if it already did, run setup once
  more), and `baton setup --continue local` says the background watcher needs WSL instead of trying to install it.
- **On Windows, setup run with no input no longer stops with an error at its question.** Windows reports "no input"
  as a terminal, so baton asked and got no answer. It now carries on as it does on macOS and Linux.
- The README now says a teammate has to be named for encryption, how to check before sending, when a wrong
  partner name is caught, and the terminal commands for `/handoff` and `/pickup`.
- The README's `baton try` demo is re-recorded: its last step shows today's install command,
  `pipx install baton-handover`, instead of a git URL.
- Corrected the 0.10.0 note on the weekly format check: only Gemini CLI can fail it; Codex gets a warning.

## 0.12.1

Handoff package checks now cover every file: a dropped file or an edited conversation is caught too.

- **`baton export --check` catches a dropped file and checks every file against the repo** (#4). The
  handoff commit, not the package's own list, now decides which files must be there, so leaving
  `changes.patch` or `transcript.jsonl` out of the folder, the list and the hashes together fails.
  `conversation.md` and `transcript.jsonl` are rebuilt from the commit and compared, like the brief and
  the patch, and `handoff.json`'s sender, recipient, time and code commits must match it. Packages now
  write the handoff's own timestamp instead of "3h ago", so they read the same later.
- `baton try`'s last step installs from PyPI (`pipx install baton-handover`) instead of a git URL.

## 0.12.0

A wrong partner name can't leak a conversation, and handoff packages prove they weren't edited.

- **Handoff packages bind their files** (#4). `baton export --package` now writes a SHA-256 for every file,
  and the handoff commit in the shared repo as an outside witness. `baton export --check <dir>` reports per
  file: nothing edited, missing or added, and the brief and code match what was sent. Editing `brief.md` and
  recomputing the hashes is still caught, because the repo holds the original. See FORMAT.md.
- **A wrong partner name no longer sends your conversation unencrypted.** If you hand off to a name nobody on
  the repo uses while someone else does (`bob` when their baton calls them `b`), baton doesn't send it and names
  who does use baton there. At a terminal it asks first, defaulting to no, in case it really is a new teammate
  who hasn't run setup yet; automatic handoffs never send it.
- The README installs from PyPI: `pipx install baton-handover`, or `uvx --from baton-handover baton try`.

## 0.11.1

The first release on PyPI, as `baton-handover`, plus clearer first steps from a stranger test.

- **Releases publish themselves.** Pushing a version tag now publishes baton to PyPI and the official MCP
  registry from GitHub Actions, with no stored API keys (trusted publishing).
- **The package is now `baton-handover`.** PyPI refused `baton-ai` as too close to an existing project. If you
  installed with pipx or uv before, `baton update` still names the right package to upgrade.
- **Clearer first steps, from following the README cold** (a stranger test):
  - A partner name nobody on the repo uses no longer fails quietly. Handing off to `bob` when your teammate's
    baton calls them `b` used to send every conversation unencrypted ("bob hasn't published a key") and never
    reach them. The push now names who does use baton on the repo and the `baton init --partner` line to fix it.
  - "hasn't published an encryption key" says how they get one (`baton setup` with age), not "they need baton 0.9".
  - `baton try` run through `uvx` now tells you to install baton before step 1 (uvx's copy is gone afterwards),
    and says which name to pass to `--partner`.
  - `baton help` (and `baton help push`) work; `baton --help` ends with where to start; the hidden `gate`
    command no longer shows up as `==SUPPRESS==` in the command list.
  - No Claude Code session in this folder? The error now points Codex, Gemini CLI and Cursor users to `--agent`.
  - Setup no longer says encryption covers a teammate who hasn't set up yet, and no longer calls `gh` required:
    without it baton asks GitHub's public API whether a repo is private.
  - README: what your teammate needs, which name `--partner` wants, why you both run setup before the first
    handoff, `baton init --encrypt required`, and that the package is `baton-handover` (not `baton` on PyPI).

## 0.11.0

Try it alone, install it from inside your AI tool, run it on Windows, and ask which handoff wrote a line.

- **`baton log --forget`** deletes the record of past handoffs that `baton why` keeps on this computer (up to
  500, under `refs/baton-log/`). Without age those include readable conversations, so you can clear them.
- **Fix: handoffs between Windows and macOS/Linux.** A new CI run hands off between real Windows, Linux and macOS
  machines (one runner each: Windows → Linux, Linux → Windows, macOS → Windows, each with a hand-back) and found:
  - Paths in the conversation kept the sender's separators past the repo folder: `C:\Users\ana\app\src\a.py`
    arrived as `/home/ben/app\src\a.py`, and a Mac path arrived on Windows as `C:\...\app/src/a.py`. The rest
    of each path now gets the receiver's separator too. A Windows path written with forward slashes (`C:/Users/...`,
    as Claude Code's Git Bash commands write it) or with a lower-case drive letter (`c:\`, from VS Code) is now
    rewritten as well.
  - A conversation started in a subfolder on Windows (`pkg\web`) landed in a folder named `pkg\web` on a Mac or
    Linux machine instead of `pkg/web`. Sent with `/` now, and read either way.
  - Ubuntu's apt age (1.1) can't encrypt for the post-quantum key a Windows teammate's age 1.4 makes, and the push
    failed with age's "couldn't start plugin: age-plugin-pq". It now says to update age, and where to get it.
- **The Codex plugin is checked in a real Codex.** CI (weekly, with the newest Codex) adds this repo as a Codex
  marketplace, runs `codex plugin add baton@baton`, checks Codex registered baton's MCP server, and starts that
  server the way Codex does and lists its tools (`tests/codex-plugin.sh`). No login needed, so it stops there.
- **Native Windows.** baton now runs on Windows (PowerShell or cmd, with Git for Windows), not just macOS and
  Linux. A new `windows-latest` CI job installs it with pip, runs the unit tests, `baton try` for Claude Code, Codex
  and Gemini CLI sessions, and a PowerShell script (`tests/windows-smoke.ps1`) where two Windows machines set up,
  push, check the inbox, view and pull. What changed to get there:
  - baton started with `os.uname()`, which Windows doesn't have; the machine name now comes from `platform.node()`
    there (unchanged elsewhere, so machine ids stay the same).
  - Every file and subprocess read or write says UTF-8 instead of using the locale's encoding (cp1252 on Windows).
    Output to a pipe is UTF-8 there, so `▸` and `…` no longer crash a hook or a redirected run.
  - git gets its stdin as bytes: in text mode Windows turns `\n` into `\r\n`, and `git mktree` kept the `\r` in file
    names, so handoffs couldn't be read. The object-store `alternates` file is written with `\n` for the same reason.
  - Lock files check whether their owner is alive with `OpenProcess`: `os.kill(pid, 0)` on Windows sends Ctrl-C.
  - Hooks and the statusline are written with forward slashes (Claude Code runs hook commands in Git Bash on
    Windows), and MCP configs start a `baton` script through Python, since those tools start only a real `.exe`.
  - On Windows, paths compare case-insensitively with either slash (unchanged elsewhere); Gemini CLI's project
    registry is looked up by the lower-cased path, as Gemini CLI writes it there; folders with read-only git objects
    can be deleted.
  - The Claude Code plugin's `bin/baton` finds `baton.exe` and waits for it, since Windows has no `exec`.
  - `baton watch` (the background watcher) says it needs macOS, Linux or WSL instead of failing partway through.
    `baton view` opens the browser with `os.startfile`.
- **`baton why FILE:LINE`: the record of agent work.** Point at a line of code and get the handoff that
  brought it: who handed off to whom, when, which AI, the brief, and the prompt and tool call that wrote the
  line, from Claude Code, Codex or Gemini CLI conversations. It ties the line to handoffs through what each
  handoff already stores (the uncommitted work and the commit it started from), `git blame` and `git log -L`,
  so it also finds lines that changed after the handoff, and lines committed before one. Conversations
  encrypted for someone else stay closed, and it says who they're for. Local and offline by default; it
  fetches only when nothing is known yet, or with `--fetch`. `--json` for tools, and a `baton_why` MCP tool.
  - **`baton log [FILE]`** lists past handoffs in this repo, one per line (`--json` too).
  - Pushes and pulls keep each handoff they see under `refs/baton-log/` in baton's side store (at most 500),
    so the record survives the sender's next handoff.
- **The README opens with what baton does, for whom, the one command to try it, and a recording of
  `baton try --fast`** (an animated SVG, light and dark). It's real output, slowed down to read:
  `docs/demo/record.py` records a run in a throwaway HOME, `docs/demo/render.py` (stdlib only) turns it
  into the SVG, and a unit test fails when `baton try`'s output drifts from the recording.
- **Install baton from inside your AI tool.** Each tool's own extension system can now install baton straight from
  this repo:
  - **Claude Code:** the plugin now brings the `baton` command (its `bin/` folder is on Claude's PATH), so
    `/plugin install baton@baton` alone gives a working baton. If you already have baton installed, the plugin's copy defers to it;
    otherwise `baton setup` from the plugin installs baton to `~/.baton/app` first, so hooks never point at the plugin's versioned cache copy (`baton_command()` now skips
    any `plugins/cache/` path).
  - **Gemini CLI:** `gemini extensions install https://github.com/leherbold-rgb/baton` (new `gemini-extension.json`:
    baton's MCP server plus a short context file). Adding the `gemini-cli-extension` topic lists it in the gallery.
  - **Codex:** `codex plugin marketplace add leherbold-rgb/baton`, then install from `/plugins` (new portable
    Agent Plugins `plugin.json` and `mcp.json`, and `.agents/plugins/marketplace.json`).
  - On a computer where baton isn't set up yet, its MCP server tells the AI how to run the installer.
  - `server.json` moves to the MCP registry's current schema (2025-12-11). A unit test keeps every manifest's version
    in step with baton's.
- **`baton try`: see a whole handoff alone, in about a minute.** You can't try a two-person tool by
  yourself, so `baton try` brings a pretend teammate. It runs the real push, inbox, pickup and hand-back
  between two pretend machines in a throwaway folder (a local bare repo as the remote, a separate HOME and
  baton home for each side), and checks the results as it goes: your uncommitted code arrived, the
  conversation resumes with the teammate's paths, the fake API key in it was redacted, and with age the
  shared repo holds only ciphertext. No network, no prompts, nothing of yours read or written, and the
  folder is deleted at the end. Uses the conversation format of the AI you have installed (Claude Code,
  Codex or Gemini CLI; `--agent` to pick), works without age (and says what age adds), and ends with the
  three commands to do it for real. `--fast` drops the pauses. `baton` with no arguments now points
  first-time users at it, and no longer creates `~/.baton` just to print help.
- **Fix: picking up in Codex or Gemini CLI, then handing back, no longer reports a false clash.**
  `baton pull --into codex|gemini` didn't record the pickup, so the hand-back push said the sender "has
  continued this session since" and asked for `--force`. Found by `baton try --agent codex`.
- **A push that sends nothing says so.** `baton push` from a folder above the repo (a Claude session
  started in `~/code`, say) used to make a local backup and exit 0, so it looked like the handoff went
  out. It now exits non-zero with "not sent", names the repo the session worked in, and gives the exact
  fix: `cd <repo> && baton push`, or `baton init --repo <repo>`. Hook-driven pushes are unchanged.
- **`baton init --private`** confirms a GitLab, Bitbucket or other non-GitHub remote is private, so
  baton sends transcripts there. Only that exact remote is trusted (a changed remote must be confirmed
  again), and GitHub repos are still checked with GitHub. The refusal now prints this command instead
  of asking you to edit config.json.

- **Proven pickup.** A handoff note can say "tests pass" for work that never landed. After `baton pull`,
  baton now offers to re-run the sender's last test command on the receiver's machine: it shows the
  exact command (control characters stripped, only a single-line command that looks like a test run)
  and asks y/N, defaulting to No. `baton pull --verify` and `baton verify --yes` are explicit consent;
  with no terminal and no flag, nothing runs. Compound commands (`;`, `&&`, pipes, `$`) always need a
  person to confirm. Never in watch, night or cloud runs. The result (passed/failed, exit code, duration,
  the commit and the handoff snapshot it ran on) is pushed to `refs/baton/<you>/verified-<sender>`; the
  sender sees it in `baton inbox` and `baton status`, and it is commented on their handoff PR if there is one.
- **One line from a link to working.** Every place baton tells someone about your work (`baton invite`,
  the pickup card on `push --share`, webhook messages, and the receipt when you hand off to someone
  who has never used baton) now gives one line: `curl ... | bash -s -- --partner <you> --pickup <link>`.
  It installs baton, finds their clone of the repo or clones it into `~/code`, and picks up your work.
  Before, a teammate without a clone hit "run `baton pull` inside your clone" with no repo named.
- **`baton pull <link>`** works from any folder: a handoff PR, a `github.com/<o>/<r>/tree/baton/<you>`
  link, a repo page or a git URL. Links that aren't one (options, `ext::`) are refused.
- **The hand-back goes home.** A pickup sets the sender as your partner if you don't have one, so
  `/handoff` (or `baton push`) goes straight back to them; the pickup says so.
- **Fixed: a changed key no longer means plaintext.** `baton push` with no `--to` refused nothing when
  a teammate's trusted key had CHANGED (or only a NEW machine had a key): with no one else to encrypt to
  it sent the conversation unencrypted. It now stops, as `--to` already did. The same goes for a
  teammate you trust who suddenly publishes no key at all; `baton keys trust <them>` forgets their keys
  if they really turned encryption off.
- **Fixed: what teammates write can't crash baton or your terminal.** Machine labels and ids in a
  policy are stripped of terminal escapes; a policy whose `machines` isn't an object, and a handoff's
  meta with a non-list `encrypted.to`, a NaN/Infinity timestamp, odd `usage`, `agent`, `route_why` or
  session format, are handled instead of crashing `push`, `pull` or `baton keys`.
- **Fixed: package installs run their own `baton`.** When a hook started baton without its install
  folder on PATH, background handoffs ran a file that doesn't exist; baton now uses the script it was
  started from.

## 0.10.0

Any AI, Claude optional: work moves between people and between tools.

- **Codex and Gemini CLI conversations travel too.** `baton push --agent codex|gemini` hands off that
  tool's session (newest for the repo, or `--session <id>`), redacted and encrypted like Claude's.
- **Conversations are converted for the receiver's tool.** Pick up into Claude Code, Codex or Gemini
  CLI (`baton pull --into ...`, or set once with `baton connect`): a Codex session resumes as a Claude
  conversation, a Gemini session comes back to Claude, a Claude session opens in `codex resume` or
  `gemini --resume`. Same-tool handoffs keep the native file, tool calls included; across tools, tool
  calls and results come across as text with a note saying where the conversation came from.
- **`baton connect` and `baton mcp`.** One command wires baton into Codex, Gemini CLI, Cursor,
  Copilot and Windsurf: an MCP server with `baton_handoff`, `baton_pickup`, `baton_inbox` and
  `baton_view`, plus a baton skill. Existing settings are kept and backed up; `--remove` undoes it.
- **Claude Code is optional.** On a computer with only other AI tools, `baton setup` connects them
  instead of installing Claude hooks, and pickups open in that tool.
- **No AI needed.** Handoffs from tools that can't write a brief get an automatic one, written from
  the conversation and labelled as such (`--auto-brief` for Claude when you're out of usage).
  `baton view` opens any handoff as one readable page: brief, diff and conversation.
- **Format drift is watched.** Every Monday CI installs the newest Gemini CLI and Codex and tries them on
  sessions baton wrote (`tests/compat.sh`). It fails if Gemini CLI doesn't list the session. For Codex it
  only prints a warning when the session doesn't seem to load, because Codex can't list sessions offline.
- **Post-quantum encryption.** New baton keys are post-quantum (age's ML-KEM-768 + X25519 hybrid,
  `age1pq1…`) wherever age 1.3+ is installed, so handoffs recorded today stay private even against a
  future quantum computer. Older age falls back to classic keys, and keys made before 0.10 are kept.
  A team mixing both gets one encrypted copy per key type, since age can't mix them in one file.
- **Fixed: age 1.4 keys.** age 1.4 makes post-quantum keys by default, and 0.9 didn't recognise them,
  so it quietly left the conversation unencrypted. Update to 0.10 if you installed age recently.
- Handoffs now record their conversation's format. Update both machines: 0.9 can't read a Codex or
  Gemini conversation.
- **Two machines, one person.** Each of your machines now publishes its own encryption key, and
  `baton keys trust <you>` lets your other machine read your handoffs, so `baton pull --mine` brings
  the conversation too, not just the code. Before, a second machine replaced the first one's key,
  so your teammates saw it as CHANGED every time you switched. Now they see a new machine and keep
  using the keys they trust. See "Two machines, one person" in the reference.
- **Checked by baton.** A handoff note says what the sender's AI believes it did; baton now adds
  what it can check for itself: the last test run in the conversation (the command, whether it
  passed or failed, and whether code was edited after it) and any changed file the brief never
  mentions. It's in `baton pull`, the briefing, `baton view` and the pickup link. Works for Claude
  Code, Codex and Gemini CLI conversations.
- Long tool output in converted conversations keeps its end as well as its start, so a test
  run's verdict survives.
- **Install with pipx or uv.** `pipx install git+https://github.com/leherbold-rgb/baton` works
  without cloning anything; hooks, the statusline and the watcher find the installed `baton`.
  `baton update` tells package installs to update through their package manager. The package is
  named `baton-ai` (ready for PyPI), and `server.json` describes baton's MCP server for the MCP
  registry.
- Webhook messages (Slack, Discord) now include the one-line install for teammates who don't have
  baton yet.
- **Post-quantum, honestly.** The receipt and `--preview` now say whether the conversation is
  post-quantum or classic, and whose older key made it classic. `baton keys upgrade` swaps a
  classic key for a post-quantum one and keeps the old key so earlier handoffs still open.
  `baton init --encrypt pq-only` never sends a classic copy: classic-only recipients are left out,
  and a push you aim at one stops with the fix. `baton keys` marks each key post-quantum or classic.

## 0.9.0

Trust: you can see what leaves your machine, and only the recipient can read your conversation.

- **Per-recipient encryption.** The conversation (and extra files) are encrypted with
  [age](https://age-encryption.org) to the sender and the people it's handed to, so repo access
  alone can't read them. baton makes a key for each person and publishes the public half with their
  policy. A teammate's key is pinned the first time it's seen, and a changed key blocks the push
  until you confirm it with `baton keys trust <name>`. `baton keys` shows yours. Configure with
  `baton init --encrypt auto|required|off`. The code and the short brief are not encrypted, and cloud
  agents (which can't hold a key) get the code and brief only.
- **Preflight on every push.** baton lists exactly what's about to leave: files, files kept here,
  the conversation and whether it's encrypted, what was redacted by kind, and the size.
  `baton push --preview` shows it without sending; interactive pushes ask first (`--yes` skips).
  `/handoff` now previews and asks before sending. The receipt says "encrypted" and what was
  redacted.
- **Redaction overhaul.** Many more key formats (SendGrid, Hugging Face, Replicate, DigitalOcean,
  Shopify, Telegram, Discord, Twilio, Docker, Azure storage, passwords on command lines and in URLs)
  plus a detector for random-looking strings. Checked against an adversarial corpus of 38 secret
  kinds and a set of ordinary text that must survive (`tests/test_redaction.py`).
- **Crash-tested.** The e2e suite kills baton at every step of a push and a pull. The next push
  always works, and `baton undo` always restores your branch and your own uncommitted changes.
- **Setup shows your rules.** When you choose to let your teammate's work continue on your plan,
  setup shows the usage limits, what's safe / stop-and-ask / never, and the off switch.
- The README is restructured around send / receive / keep moving / your rules; the full reference
  moved to [docs/REFERENCE.md](docs/REFERENCE.md). New: a demo script and a two-machine test checklist.
- The installer installs age with Homebrew when it's missing; CI installs it everywhere.

## 0.8.0

No more shared tokens, and the rest of the roadmap.

- **A cloud wake with no token anywhere.** A teammate's cloud routine is triggered by a GitHub label
  on your draft handoff PR, filtered to PRs authored by you. `baton cloud announce` (or
  `/baton:cloud`) sets it up, and the routine's first step, `baton gate`, enforces the owner's pause
  and runs-per-day limits. Token sharing through the repo (0.7's `cloud connect`) is removed, and
  any 0.7 token ref is deleted with a reminder to regenerate the token.
- **Inbox (#3):** `baton inbox` lists everything waiting for you, running, done, needing you or sent,
  across all your repos. `baton inbox pick N` acts on a row.
- **Cross-agent format (#4):** [FORMAT.md](FORMAT.md) defines handoff package v1.
  `baton export --package DIR` writes one. `baton pull --into codex|cursor|any` continues in another
  agent, and `baton push --agent <tool>` hands work back from it.
- **Pickup links (#5):** `baton push --share` prints your draft handoff PR, a private pickup page that
  closing the PR revokes. `baton invite --github <user>` brings someone in.
- **Relay v1 (#6):** `baton push --relay "agent:eli:write the tests" --relay "human:eli:review"`.
  Each step forwards automatically to the next, human steps show in the inbox, and `baton relay`
  shows progress.
- **#1:** `baton brief --edit`.
- **#2:** night runs *enforce* the "never" list through Claude's `--disallowedTools`, not just the
  prompt.

## 0.7.0

Simpler: one command each.

- `/baton:setup` (or `baton setup`) asks one question: when your teammate runs out of usage,
  should your Claude keep their work going, on this computer, in the cloud, or not now? It then
  sets that up with sensible limits: half the 5-hour window, a quarter of the week, 3 runs a day.
  You can also pass `--continue local|cloud|off`.
- `baton cloud connect` shares your cloud agent through the private repo, so your teammate needs
  to do nothing. `baton cloud disconnect` removes it. The shared token is never saved in the
  teammate's config.
- `baton guide` shows the three things you'll actually use: `/handoff`, `/pickup` and
  `baton chat`. `baton guide --all` lists everything.
- **Private repos only, said up front:** the README quick start, setup, `baton guide` and
  `/baton:setup` all state it, and setup warns right away when the repo isn't confirmed private.
- **The cloud trade-off is explicit:** `baton cloud connect` explains that anyone who can read the
  private repo could start your cloud agent on your usage, how to revoke it, and the private
  alternative. It shares nothing without `--yes` or a confirmation.
- Tests: 241 end-to-end checks.

## 0.6.0

From the second audit's roadmap, plus a fourth independent review.

- **Living brief (#1):** `baton brief` keeps a structured brief per session (objective, decisions
  and why, unresolved, current state, next steps, how to verify). Every handoff carries it,
  automatic ones included. A prompt hook asks Claude once to refresh it when context passes 75%.
- **Continuation policy (#2):** `baton policy` sets continue / stop-and-report / never lists. They
  go into the night-shift prompt and the cloud routine prompt.
- **Watch and steer a teammate's Claude with no credits:** `baton follow <who>` shows the night
  run live, and `baton chat <who>` lets you type messages to it as you go.
- **Faster statusline:** about 43 ms instead of 82. The code is now an importable module
  (`baton_cli.py`), so its bytecode is cached, and heavy imports load only when needed.
- **Review fixes:**
  - asks are routed and capped as their real sender;
  - a handoff routed to the cloud runs locally if the cloud wake never happened;
  - one watcher per machine, handoffs recorded before running, and no orphaned Claude if the
    watcher dies;
  - `repo create` never commits `.env`, keys, credentials or `node_modules`;
  - a failed hand-back is retried as a fork and reported;
  - usage-limit handoffs are never swallowed by the repeat guards;
  - runs without usage readings are charged conservatively;
  - refused runs wait instead of being dropped;
  - `--dry-run` doesn't consume handoffs;
  - a deleted worktree heals itself;
  - `lend` changes are shared even when run outside the repo;
  - `watch --install` only installs a service that can work;
  - the beacon isn't spammed;
  - night runs don't fire your own hooks;
  - a ceiling of 0 means 0.
- Beacons, policies and live views are only written to repos baton can confirm are private.
- Tests: 228 end-to-end checks and 37 unit tests.

## 0.5.1

- `baton guide` and `/baton:help`: a tour of every command with your names filled in. Setup ends
  with it.
- Cloud agents are now limited too. `baton lend` shares your rules on the repo (runs per day, per
  teammate), and a teammate's baton won't wake your cloud agent past them. Cloud runs are
  time-boxed by the routine prompt.
- `baton lend --pause` / `--resume` stops every teammate run, local and cloud.
- Docs: the cloud agent is the recommended way to continue while you're away, since your computer
  can be off. The local watcher is the alternative for when you want live usage caps and an exact
  `--resume`.

## 0.5.0

Hardening after three independent review agents (data safety, security, UX), plus the night shift.

- **Security.** Pulled handoffs are validated: unsafe session ids that could write files anywhere
  are refused, and `rel_cwd`, SHAs and branch names are checked. A `claude/` branch can't shadow a
  person's handoff. Titles, prompts, briefs, notes and wake payloads are redacted, with many more
  secret shapes covered. Credential files (`.npmrc`, `id_ed25519`, `*.p8`, `service-account*.json`,
  `*.tfstate` and more) are never sent. The privacy check covers SSH aliases and non-GitHub hosts.
  Credentials never appear in argv or errors. Teammate text is stripped of terminal escapes.
  `~/.baton` is 0700. The cloud prompt pins a release tag.
- **Data safety.**
  - Git-ignored files a pull would overwrite are backed up.
  - Detached commits are kept, and a pull never strands a stash.
  - A transcript with turns the incoming one lacks is backed up and reported.
  - Path rewriting is JSON-escape aware.
  - Long-path folder names match Claude Code's.
  - Store writes are serialized and pushes are atomic.
  - The half-written last line is never sent.
  - Submodules survive the iCloud fallback.
- **Night shift:** `baton watch [--install]` runs a teammate's "please continue" handoff with your
  own Claude, in a separate worktree. It only polls with git, so it costs no credits until there's
  work. It defers while you're busy or the machine is loaded.
- **Usage caps:** `baton lend` lets the receiver cap a teammate's runs per 5-hour and weekly
  window, plus a ceiling. Runs are metered live from rate-limit events and stopped at the cap.
- **Zero-credit control:** `baton ask <who> "..."` continues the night conversation, `baton team`
  shows watchers, and routing sends a handoff to an idle machine *or* the cloud agent, never both.
- **Core handoff:**
  - divergence guard (compares transcript row ids, no clocks)
  - `pull --preview`, `baton undo`, `pull --mine`
  - `baton export` (Markdown for any tool)
  - setup hints (lockfiles, missing `.env` keys, names only)
  - review list of files that can run code
  - receipts that read the refs back from the remote
  - webhooks for Slack, Discord or JSON
- **Also:**
  - `handoff_repo`, so sessions outside any repo still hand off
  - `baton repo create`
  - only usage-limit handoffs (or `--wake`) ask anyone to continue
- **Fixes:**
  - snapshot pruning on fast machines
  - `/handoff` on Linux
  - the statusline never prints a traceback
  - clearer errors
  - installer support for fish and macOS bash, pinned versions, and a Python version check
- **Tests:** 190 end-to-end checks and 37 unit tests, on macOS and Linux, Python 3.8 and 3.12.

## 0.4.1

- **Fails closed on privacy.** baton now refuses to push to a GitHub repo when it can't confirm
  the repo is private (for example, `gh` isn't installed or logged in). Before, it only warned.
  Set `"allow_unverified": true` in `~/.baton/config.json` to push anyway. Claude cloud
  sessions, which usually have no `gh`, still only warn.
- Local snapshots made within the same second no longer slip past the 3-per-session limit.
- Tests: the owner-only permissions check works with Linux `stat`, and the end-to-end suite
  runs correctly from inside a Claude cloud session.

## 0.4.0

- **Cloud agents.** A teammate can let your handoffs start a Claude cloud routine in their
  account, so work continues while they're asleep:
  - `baton cloud prompt` prints the routine prompt and setup steps.
  - `baton cloud add <name> --url <fire url> --token-stdin` registers it. The token goes in
    `~/.baton/secrets.json` with owner-only permissions.
  - `baton push --wake` and `baton wake <name> --note "..."` start it, and automatic 95%
    handoffs do too.
- `baton pull --cloud` gives a cloud session a briefing (brief plus the end of the
  conversation) instead of importing a transcript it can't resume.
- `baton setup --cloud` sets up a cloud run, which pushes to `claude/baton/<name>` branches.
- Handoffs without a conversation (code plus brief only) are supported, as cloud runs need them.
- Automatic handoffs reuse the last brief written for the session.
- While a cloud agent is registered, handoffs are also published on a `baton/<name>-session`
  branch. Pulls fall back to branches when hidden refs can't be fetched. Cloud mode turns on
  automatically when `CLAUDE_CODE_REMOTE=true`.
- `/baton:cloud` plugin command for both sides; it never asks for the token in chat.
- Docs and prompts use generic names: baton is for any two people sharing a repo.

## 0.3.0

- **Install from inside Claude Code.** The repo is now a plugin marketplace:
  `/plugin marketplace add leherbold-rgb/baton`, `/plugin install baton@baton`, then
  `/baton:setup`.
- **Daily handoffs stay small.** Bundles are chained per session, so each push uploads only the
  new part of the conversation. In a test, a 200 KB addition went from 712 KB to 38 KB on the
  wire.
- Conversations live in a self-repacking side store (`~/.baton/stores/`) and never touch the
  project's `.git`. Before, every push left a full copy there.
- Transcripts are stored uncompressed in git, so deltas work; git compresses them anyway.
  Subagent files are stored individually, so unchanged ones are never re-sent.
- Local backups keep the newest 3 per session and 10 per repo, under a 200 MB cap (was 30 full
  copies per repo).
- `baton setup` run non-interactively (for example by Claude) only reports iCloud repos, and never
  moves them unasked.
- Reads handoffs made by 0.2.

## 0.2.0

- **`baton doctor [--fix]`** finds repos that iCloud "Optimize Mac Storage" has offloaded. git
  times out in those (`unable to map index file: Operation timed out`). `--fix` moves your work
  to a clone outside iCloud. It reuses an existing clone or makes a new one on the same branch,
  rescues uncommitted changes, unpushed branches and stashes, and copies your Claude Code
  conversations and project memory with paths rewritten, so `claude --resume` works from the new
  folder. The iCloud copy is never modified. It still works when iCloud won't return
  `.git/index`: baton rebuilds the snapshot from the files on disk.
- **`baton setup`** does all of setup in one command with no required questions. It detects your
  name from `gh`, wires up Claude Code, finds iCloud repos you use Claude in and offers to fix
  them, then prints the one-line invite for your partner.
- **One-line install:** `curl -fsSL https://raw.githubusercontent.com/leherbold-rgb/baton/main/install.sh | bash`.
- **Never hangs:** every git call has a timeout. The conversation is backed up locally *before*
  any git work, so a broken repo still gets its 95% backup. Failures show in the statusline and
  as a desktop notification instead of failing silently.
- If a remote refuses `refs/baton/*`, baton falls back to a `baton/<name>-session` branch and
  remembers that choice.
- Auto-handoffs skip the push when nothing changed since the last one.
- `baton invite` and `baton update`.
- CI on macOS and Linux: unit tests plus an 85-check end-to-end suite.

## 0.1.0

- `push` / `pull` / `list` / `status` / `snapshot`: hand a Claude Code conversation and the exact
  code state (branch plus uncommitted and untracked changes) through the project's git remote.
- Statusline auto-handoff at 95% of context, 5-hour or weekly usage. PreCompact and SessionStart
  hooks. `/handoff` and `/pickup` skills.
- Secret redaction, untracked secret files left at home, refusal to push to public repos.
