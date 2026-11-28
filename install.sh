#!/usr/bin/env bash
# baton installer
#
#   curl -fsSL https://raw.githubusercontent.com/leherbold-rgb/baton/main/install.sh | bash
#   curl -fsSL https://raw.githubusercontent.com/leherbold-rgb/baton/main/install.sh | bash -s -- --partner <your-teammate>
#
# Extra arguments are passed to `baton setup`. Re-running it updates baton.
set -euo pipefail

REPO="${BATON_REPO:-https://github.com/leherbold-rgb/baton.git}"
APP="${BATON_APP:-$HOME/.baton/app}"
BIN="${BATON_BIN_DIR:-$HOME/.local/bin}"

need() { command -v "$1" >/dev/null 2>&1 || { echo "baton needs $1 - install it with: $2" >&2; exit 1; }; }
need git "xcode-select --install"
need python3 "xcode-select --install"

# ./install.sh from a checkout uses that checkout; `curl | bash` clones into ~/.baton/app.
src="${BASH_SOURCE[0]:-}"
if [ -n "$src" ] && [ -f "$src" ] && [ -f "$(dirname "$src")/baton" ]; then
  APP="$(cd "$(dirname "$src")" && pwd)"
elif [ -d "$APP/.git" ]; then
  git -C "$APP" pull -q --ff-only
else
  mkdir -p "$(dirname "$APP")"
  git clone -q --depth 1 "$REPO" "$APP"
fi
chmod +x "$APP/baton"

mkdir -p "$BIN"
ln -sf "$APP/baton" "$BIN/baton"
case ":$PATH:" in
  *":$BIN:"*) ;;
  *)
    rc="$HOME/.zshrc"; [ "${SHELL##*/}" = "bash" ] && rc="$HOME/.bashrc"
    if ! grep -qs "# baton: PATH" "$rc"; then
      printf '\nexport PATH="%s:$PATH"  # baton: PATH\n' "$BIN" >> "$rc"
      echo "added $BIN to your PATH in $rc (takes effect in new terminals)"
    fi
    ;;
esac

# Let setup ask questions even when this script arrives through a pipe.
if [ -t 0 ]; then
  exec "$APP/baton" setup "$@"
elif (exec </dev/tty) 2>/dev/null; then
  exec "$APP/baton" setup "$@" </dev/tty
else
  exec "$APP/baton" setup "$@"
fi
