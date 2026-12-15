#!/usr/bin/env bash
# In CI with the newest Codex: does baton's Codex plugin load? Adds this checkout as a marketplace, installs the plugin,
# checks Codex registered its MCP server, then starts that server exactly as Codex would (command, args, env, cwd from
# `codex mcp list --json`) and asks it for its tools. Needs no Codex login; it stops before anything talks to a model.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
export CODEX_HOME="${RUNNER_TEMP:-$HOME}/codex-plugin-home"    # not under /tmp: Codex wants that for its helpers
rm -rf "$CODEX_HOME" && mkdir -p "$CODEX_HOME"
T="$(mktemp -d)"; trap 'rm -rf "$T" "$CODEX_HOME"' EXIT
VERSION="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' "$HERE/plugin.json")"
codex --version
q() { codex "$@" 2> >(grep -v '^WARNING: proceeding' >&2); }

q plugin marketplace add "$HERE" --json > "$T/added.json"
q plugin list --available --json > "$T/available.json"
q plugin add baton@baton
q plugin list --json > "$T/installed.json"
q mcp list --json > "$T/mcp.json"

python3 - "$T" "$VERSION" <<'PY'
import json, subprocess, sys
t, version = sys.argv[1], sys.argv[2]
load = lambda n: json.load(open("%s/%s.json" % (t, n)))
def check(what, ok):
    print("  %s  %s" % ("ok  " if ok else "FAIL", what))
    if not ok:
        sys.exit(1)
check("Codex reads .agents/plugins/marketplace.json as marketplace 'baton'", load("added")["marketplaceName"] == "baton")
av = [p for p in load("available")["available"] if p["pluginId"] == "baton@baton"]
check("it offers baton@baton, version %s from plugin.json" % version, av and av[0]["version"] == version)
inst = [p for p in load("installed")["installed"] if p["pluginId"] == "baton@baton"]
check("`codex plugin add baton@baton` installs and enables it", inst and inst[0]["installed"] and inst[0]["enabled"])
srv = [s for s in load("mcp") if s["name"] == "baton"]
check("Codex registered baton's MCP server from mcp.json", srv and srv[0]["enabled"])
tr = srv[0]["transport"]
print("    %s %s" % (tr["command"], " ".join(tr["args"])))
msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "codex-ci", "version": "0"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}]
p = subprocess.run([tr["command"]] + tr["args"], cwd=tr.get("cwd"), env=dict(__import__("os").environ, **(tr.get("env") or {})),
                   input="".join(json.dumps(m) + "\n" for m in msgs), capture_output=True, text=True, timeout=60)
out = [json.loads(l) for l in p.stdout.splitlines() if l.strip()]
check("the server starts as Codex starts it and answers initialize", any(r.get("id") == 1 and "result" in r for r in out))
tools = [x["name"] for r in out if r.get("id") == 2 for x in r["result"]["tools"]]
print("    tools: %s" % ", ".join(tools))
check("and lists baton's tools", {"baton_handoff", "baton_pickup", "baton_inbox"} <= set(tools))
PY
echo "codex plugin: all good"
