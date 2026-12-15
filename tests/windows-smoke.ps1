# Native Windows smoke test: two pretend machines (separate USERPROFILEs, different clone paths) and one bare
# remote. Runs what a Windows user runs: setup, push, inbox, view, pull, then checks what landed on disk.
# Usage (PowerShell, from the repo root):  ./tests/windows-smoke.ps1 [path\to\baton.exe]
param([string]$Baton = "")
$ErrorActionPreference = "Stop"
if (-not $Baton) { $Baton = (Get-Command baton).Source }
$T = Join-Path ([IO.Path]::GetTempPath()) ("baton-win-" + [guid]::NewGuid().ToString("N").Substring(0, 8))
New-Item -ItemType Directory $T | Out-Null
$T = (Resolve-Path $T).Path

function Use-Machine($name) {
    $h = Join-Path $T $name
    New-Item -ItemType Directory -Force $h | Out-Null
    $env:USERPROFILE = $h; $env:HOME = $h; $env:BATON_HOME = "$h\.baton"; $env:CLAUDE_CONFIG_DIR = "$h\.claude"
    $env:CODEX_HOME = "$h\.codex"; $env:BATON_GEMINI_HOME = "$h\.gemini"; $env:APPDATA = "$h\AppData\Roaming"
    $env:BATON_NO_NOTIFY = "1"; $env:GIT_TERMINAL_PROMPT = "0"
    return $h
}
function Run { & $Baton @args; if ($LASTEXITCODE) { throw "baton $args failed ($LASTEXITCODE)" } }
function G { & git -c user.name=t -c user.email=t@example.com @args; if ($LASTEXITCODE) { throw "git $args failed" } }
function Check($ok, $what) { if (-not $ok) { throw "FAIL: $what" }; Write-Output "  ok  $what" }

try {
    $remote = "$T\remote.git"
    G init -q --bare $remote

    # --- ana, mid-task on Windows
    $ana = Use-Machine "ana"
    $repo = "$ana\code\app"
    G clone -q $remote $repo
    Set-Location $repo
    Set-Content -NoNewline -Path "app.py" -Value "print('hi')`n"
    G add -A; G commit -qm "start"; G push -q origin HEAD
    Run setup --name ana --partner ben --yes
    $settings = Get-Content "$ana\.claude\settings.json" -Raw
    Check ($settings -match "hook session-start") "setup wired Claude Code's hooks"
    Check ($settings -notmatch '\\\\') "hook commands use forward slashes (Claude Code runs them in Git Bash)"
    # a Claude Code conversation where Claude Code keeps it on Windows: ~/.claude/projects/<cwd, non-alphanumerics as ->
    $sid = [guid]::NewGuid().ToString()
    $proj = "$ana\.claude\projects\" + ($repo -replace '[^A-Za-z0-9]', '-')
    New-Item -ItemType Directory -Force $proj | Out-Null
    $rows = @(
        @{type = "user"; cwd = $repo; sessionId = $sid; uuid = "u1"; parentUuid = $null; timestamp = "2026-12-14T10:00:00Z"
          message = @{role = "user"; content = "Add a greeting in $repo\app.py, café ✓" } },
        @{type = "assistant"; cwd = $repo; sessionId = $sid; uuid = "u2"; parentUuid = "u1"; timestamp = "2026-12-14T10:00:05Z"
          message = @{role = "assistant"; content = @(@{type = "text"; text = "Done; next: wire it into main." }) } }
    )
    [IO.File]::WriteAllText("$proj\$sid.jsonl", (($rows | ForEach-Object { $_ | ConvertTo-Json -Compress -Depth 8 }) -join "`n") + "`n")
    Add-Content -Path "app.py" -Value "print('hello from ana')"
    Run push --yes --note "greeting half done"

    # --- ben, on another Windows machine with the repo somewhere else
    $ben = Use-Machine "ben"
    $repo2 = "$ben\src\app"
    G clone -q $remote $repo2
    Set-Location $repo2
    Run setup --name ben --partner ana --yes
    $inbox = (& $Baton inbox) -join "`n"; Write-Output $inbox
    Check ($inbox -match "ana") "ben's inbox shows ana's handoff"
    Run view --no-open --from ana --output "$ben\view.html"
    Check ((Get-Content "$ben\view.html" -Raw -Encoding utf8) -match "wire it into main") "view renders the conversation"
    Run pull --from ana --no-launch --no-verify
    Check ((Get-Content "$repo2\app.py" -Raw) -match "hello from ana") "pull restored ana's uncommitted change"
    $got = Get-ChildItem -Recurse -Filter "$sid.jsonl" "$ben\.claude\projects"
    Check ($got.Count -eq 1) "the conversation landed in ben's ~/.claude/projects"
    Check ($got[0].Directory.Name -eq ($repo2 -replace '[^A-Za-z0-9]', '-')) "in the folder Claude Code uses for ben's checkout"
    $raw = [IO.File]::ReadAllText($got[0].FullName)
    Check ($raw.Contains(($repo2 | ConvertTo-Json))) "paths now point at ben's checkout"
    Check (-not $raw.Contains(($repo | ConvertTo-Json))) "ana's path is gone"
    Check ($raw.Contains("café ✓")) "non-ASCII text survived"
    Check (-not $raw.Contains("`r")) "no CRLF crept into the JSONL"

    # --- the background watcher is the one thing that says no, clearly
    $w = (& $Baton watch --from ana 2>&1) -join "`n"
    Check (($LASTEXITCODE -ne 0) -and ($w -match "WSL") -and ($w -notmatch "Traceback")) "baton watch explains it needs WSL"
    Write-Output "windows smoke: all good"
    $global:LASTEXITCODE = 0        # the refused `baton watch` above left 1 here
} finally {
    Set-Location ([IO.Path]::GetTempPath())
    Remove-Item -Recurse -Force $T -ErrorAction SilentlyContinue
}
