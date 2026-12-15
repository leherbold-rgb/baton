# Releasing

A release is a version bump plus a tag. Pushing a `v*` tag runs
[.github/workflows/release.yml](../.github/workflows/release.yml), which:

1. checks the tag matches `VERSION` in `baton_cli.py` and every manifest (`server.json`, `plugin.json`,
   `.claude-plugin/plugin.json`, `gemini-extension.json`);
2. builds the package and publishes it to PyPI as `baton-ai`;
3. publishes `server.json` to the official MCP registry as `io.github.leherbold-rgb/baton`.

Neither step uses a stored API key: both log in with GitHub's own OIDC token ("trusted publishing").

## One-time setup (PyPI)

PyPI has to be told to trust this workflow before the first publish:

1. Sign in at https://pypi.org (turn on two-factor authentication if asked).
2. Go to **Your account → Publishing** (https://pypi.org/manage/account/publishing/) and add a
   **pending publisher** for GitHub:
   - PyPI project name: `baton-ai`
   - Owner: `leherbold-rgb`
   - Repository name: `baton`
   - Workflow name: `release.yml`
   - Environment name: `pypi`
3. Publish the current tag: `gh workflow run release.yml -f tag=v0.11.0` (or **Actions → release → Run
   workflow** with tag `v0.11.0`).

A pending publisher doesn't reserve the name: until the first publish succeeds, someone else could take
`baton-ai`. Do step 3 right after step 2.

The MCP registry needs no setup: the `io.github.leherbold-rgb/` namespace is proven by the GitHub token, and
the README carries the `mcp-name:` line the registry checks on PyPI.

## Each release

1. Bump `VERSION` in `baton_cli.py` and the version in the four manifests (`server.json` has it twice).
   `tests/test_units.py` fails if they disagree.
2. Turn `## Unreleased` in CHANGELOG.md into `## X.Y.Z` with a one-line summary.
3. Merge that through a PR, then tag the merge commit and push the tag:
   `git tag -a vX.Y.Z -m "baton X.Y.Z" && git push origin vX.Y.Z`.
4. Create the GitHub Release from the changelog section (`gh release create vX.Y.Z --notes-file ...`).
