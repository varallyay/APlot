#!/bin/sh
# Run every headless test in this folder at one screen size.
# The keyboard tests (test_sheet_keys, test_shortcuts, test_plot_keys,
# test_regression_scroll, test_popovers_real,
# test_inline_rich_text) type and click for real when xdotool is
# installed, with openbox as the window manager when that is installed
# too; without them the keys are handed to Tk (APLOT_TEST_KEYS=tk does
# that on purpose).
cd "$(dirname "$0")"
geom="${1:-1280x800}"
# python3.12 when it is there (PYTHON=... chooses another one)
py="${PYTHON:-$(command -v python3.12 || command -v python3)}"
fails=""
# a test that stands still - waiting for a click, say - is stopped after
# this many seconds (TEST_TIMEOUT=... chooses another limit), so that one
# test never holds up the rest; perl is there on macOS and Linux alike
limit="${TEST_TIMEOUT:-600}"
alarm='alarm shift; exec @ARGV or die "$!\n"'
within() { perl -e "$alarm" "$limit" "$@"; }
# Linux: every test on a screen of its own (xvfb-run).  Without xvfb-run
# (macOS, Windows) the tests run on the desktop, with the keys handed to Tk
if command -v xvfb-run >/dev/null 2>&1; then
  # the limit inside the screen: the test itself is stopped, not xvfb-run
  run() { xvfb-run -a --server-args="-screen 0 ${geom}x24" \
            perl -e "$alarm" "$limit" "$py" -u "$1"; }
else
  geom="the desktop"
  run() { APLOT_TEST_KEYS="${APLOT_TEST_KEYS:-tk}" within "$py" -u "$1"; }
fi
for f in test_*.py; do
  # the name first: a test that stands still is seen at once
  printf '%-28s ' "$f"
  out=$(run "$f" 2>&1)
  status=$?
  if printf '%s' "$out" | grep -q '^ALL OK$'; then
    printf 'ok\n'
  elif [ "$status" -eq 142 ]; then          # SIGALRM: the limit was reached
    printf 'TIMED OUT after %s s (waiting for something?)\n' "$limit"
    printf '%s\n' "$out" | tail -25
    fails="$fails $f"
  else
    printf 'FAILED\n'; printf '%s\n' "$out" | tail -25
    fails="$fails $f"
  fi
done
if [ -n "$fails" ]; then echo "FAILED:$fails"; else echo "EVERY TEST OK ($geom)"; fi
