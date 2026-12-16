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
# Linux: every test on a screen of its own (xvfb-run).  Without xvfb-run
# (macOS, Windows) the tests run on the desktop, with the keys handed to Tk
if command -v xvfb-run >/dev/null 2>&1; then
  run() { xvfb-run -a --server-args="-screen 0 ${geom}x24" "$py" -u "$1"; }
else
  geom="the desktop"
  run() { APLOT_TEST_KEYS="${APLOT_TEST_KEYS:-tk}" "$py" -u "$1"; }
fi
for f in test_*.py; do
  out=$(run "$f" 2>&1)
  if printf '%s' "$out" | grep -q '^ALL OK$'; then
    printf '%-28s ok\n' "$f"
  else
    printf '%-28s FAILED\n' "$f"; printf '%s\n' "$out" | tail -25
    fails="$fails $f"
  fi
done
if [ -n "$fails" ]; then echo "FAILED:$fails"; else echo "EVERY TEST OK ($geom)"; fi
