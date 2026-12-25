# Contributing

baton is one stdlib-only Python file (`baton`, Python 3.8+), an installer (`install.sh`), and the
Claude Code plugin (`.claude-plugin/`, `commands/`).

```bash
python3 tests/test_units.py                    # helpers: redaction, validation, path rewriting, ...
python3 tests/test_redaction.py                # adversarial corpus: 38 secret kinds that must go, text that must stay
BATON_NO_NOTIFY=1 bash tests/e2e.sh            # fake machines, fake cloud routine, fake Claude, crash tests: ~13 min
claude plugin validate --strict .              # plugin + marketplace manifests
```

`tests/xos.py` hands off between real machines on different OSes; CI runs it across jobs (Windows ↔ Linux,
macOS → Windows and each hand-back). Locally it runs the same steps on one machine:
`python3 tests/xos.py /tmp/st init ben ana`, then `send ana ben`, `receive ben ana --reply`, `receive ana ben`.

The end-to-end suite never touches your real `~/.claude`, `~/.baton` or any remote: every machine
is a temp HOME, and every remote is a local bare repo. Linux and Python 3.8:

```bash
docker run --rm -v "$PWD:/src:ro" python:3.8-slim bash -c \
  "apt-get -qq update && apt-get -qq install -y git >/dev/null && cp -r /src /b && cd /b && bash tests/e2e.sh"
```

Ground rules:

- **Never lose someone's work.** Anything baton replaces is backed up first and reported.
- **Treat every handoff as untrusted input.** Validate it, strip control characters, and frame
  teammate text as text.
- **Redact the text baton sends,** unless the user set `"redact": false`: the conversation, brief, notes and
  relay steps. Code is sent as it is.
- **Send only to repos baton can confirm are private.** The exceptions, all in `check_visibility`: the user vouched
  for it or turned the check off (`baton init --private`, `allow_unverified`, `allow_public`), a Claude cloud
  session that can't check a GitHub repo (it warns and sends), and a remote that's a local path (never checked).
- **Add a regression test with every fix.** CI runs on macOS, Linux and Windows, Python 3.8 and 3.12.

The repo holds what people need to use, build and contribute to baton. A unit test (`PublicFiles`) lists
the tracked files; adding a new one means adding it to that list on purpose.
