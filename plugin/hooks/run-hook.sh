#!/usr/bin/env bash
# Entry point for Longhand's hooks:
#   run-hook.sh inject PART   print one part of the skill into the session
#   run-hook.sh check         check what Claude just wrote, or is about to send
#
# Exit 2 is the one non-zero code this may return. It is how a hook hands its
# findings back to Claude, and only a finished check returns it. A missing
# python3 or a crash exits 0, so Longhand can never block a tool by breaking.
# Keep it bash 3.2 compatible (stock macOS).

HERE="$(cd "${BASH_SOURCE[0]%/*}" 2>/dev/null && pwd)"
MODE="${1:-}"

case "$MODE" in
  inject) [ "${LONGHAND_INJECT:-}" = "off" ] && exit 0 ;;
  check) [ "${LONGHAND_CHECK:-}" = "off" ] && exit 0 ;;
  *) exit 0 ;;
esac

PY="$(command -v python3 2>/dev/null)"
# On macOS without the command line tools, /usr/bin/python3 is a stub that
# opens an install dialog instead of running.
if [ "$PY" = "/usr/bin/python3" ] && [ "$(uname -s 2>/dev/null)" = "Darwin" ]; then
  xcode-select -p >/dev/null 2>&1 || PY=""
fi
[ -n "$PY" ] || exit 0

# No __pycache__ in the installed plugin.
export PYTHONDONTWRITEBYTECODE=1

if [ "$MODE" = "inject" ]; then
  OUT="$("$PY" "${HERE}/inject.py" "${2:-1}" 2>/dev/null)" || exit 0
  [ -n "$OUT" ] && printf '%s\n' "$OUT"
  exit 0
fi

OUT="$("$PY" "${HERE}/check_text.py" 2>/dev/null)"
# 10 is check_text.py's own code for "found something". Python itself exits 1
# on a crash and 2 when it can't open the script, so neither can mean that.
if [ $? -eq 10 ] && [ -n "$OUT" ]; then
  printf '%s\n' "$OUT" >&2
  exit 2
fi
exit 0
