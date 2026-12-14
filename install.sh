#!/usr/bin/env bash
# baton installer
#
#   curl -fsSL https://raw.githubusercontent.com/leherbold-rgb/baton/main/install.sh | bash
#   curl -fsSL https://raw.githubusercontent.com/leherbold-rgb/baton/main/install.sh | bash -s -- --partner <your-teammate>
#   ... | bash -s -- --partner <your-teammate> --pickup <repo link>   # also find or clone the repo and pick up
#
# Extra arguments are passed to `baton setup`. Re-running it updates baton.
set -euo pipefail

REPO="${BATON_REPO:-https://github.com/leherbold-rgb/baton.git}"
REF="${BATON_REF:-main}"   # a release tag (e.g. v0.5.0) pins the version; cloud routines use this
APP="${BATON_APP:-$HOME/.baton/app}"
BIN="${BATON_BIN_DIR:-$HOME/.local/bin}"

need() { command -v "$1" >/dev/null 2>&1 || { echo "baton needs $1 - install it with: $2" >&2; exit 1; }; }
if [ "$(uname)" = Darwin ]; then hint="xcode-select --install"; else hint="your package manager (apt install git python3)"; fi
need git "$hint"
need python3 "$hint"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' || { echo "baton needs Python 3.8 or newer" >&2; exit 1; }

# ./install.sh from a checkout uses that checkout; `curl | bash` clones into ~/.baton/app.
src="${BASH_SOURCE[0]:-}"
if [ -n "$src" ] && [ -f "$src" ] && [ -f "$(dirname "$src")/baton" ]; then
  APP="$(cd "$(dirname "$src")" && pwd)"
elif [ -d "$APP/.git" ]; then
  if [ "$REF" = main ]; then
    git -C "$APP" checkout -q main 2>/dev/null || true
    git -C "$APP" pull -q --ff-only
  else
    git -C "$APP" fetch -q --depth 1 origin "refs/tags/$REF:refs/tags/$REF" && git -C "$APP" checkout -q "$REF"
  fi
else
  mkdir -p "$(dirname "$APP")"
  git clone -q --depth 1 --branch "$REF" "$REPO" "$APP"
fi
chmod +x "$APP/baton"

# age encrypts each handoff's conversation so only its recipient can read it.
if ! command -v age >/dev/null 2>&1; then
  if command -v brew >/dev/null 2>&1; then
    echo "installing age (encrypts handoff conversations for their recipient)..."
    brew install age >/dev/null 2>&1 || echo "  couldn't install age; run: brew install age"
  else
    echo "tip: install age so handoff conversations are encrypted for their recipient (e.g. apt install age)"
  fi
fi

mkdir -p "$BIN"
ln -sf "$APP/baton" "$BIN/baton"
case ":$PATH:" in
  *":$BIN:"*) ;;
  *)
    case "${SHELL##*/}" in
      fish)
        mkdir -p "$HOME/.config/fish"; rc="$HOME/.config/fish/config.fish"
        line="fish_add_path $BIN  # baton: PATH" ;;
      bash)
        rc="$HOME/.bashrc"; [ "$(uname)" = Darwin ] && rc="$HOME/.bash_profile"
        line="export PATH=\"$BIN:\$PATH\"  # baton: PATH" ;;
      *)
        rc="$HOME/.zshrc"
        line="export PATH=\"$BIN:\$PATH\"  # baton: PATH" ;;
    esac
    if ! grep -qs "# baton: PATH" "$rc"; then
      printf '\n%s\n' "$line" >> "$rc"
      echo "added $BIN to your PATH in $rc (open a new terminal, or run $BIN/baton directly)"
    fi
    ;;
esac

# Let setup ask questions even when this script arrives through a pipe.
if [ -n "${BATON_NONINTERACTIVE:-}" ]; then
  exec "$APP/baton" setup "$@" </dev/null      # e.g. run by Claude: it asks the questions in the chat instead
elif [ -t 0 ]; then
  exec "$APP/baton" setup "$@"
elif (exec </dev/tty) 2>/dev/null; then
  exec "$APP/baton" setup "$@" </dev/tty
else
  exec "$APP/baton" setup "$@"
fi
