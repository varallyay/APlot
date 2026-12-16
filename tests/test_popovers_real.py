"""Headless test (1.11.0): the new popovers and rows, clicked and typed for real.

With xdotool (and openbox as the window manager) the clicks and keys go
through the X server, as a person's would - which matters for windows
without a frame, that a window manager may not give the keyboard to:

* the quick colour swatch: a click on the colour opens it, a click on a
  tile chooses; the hex field takes typed keys and Enter; a click elsewhere
  closes it; Escape closes it;
* the symbol palette: a click on a letter writes it into the text being
  edited in place, which stays open;
* the second row of a diagram: every button of it can be seen in a diagram
  window of the size it opens with on a 1280 x 800 screen, and its hints
  stand above the buttons;
* the `Auto` switch is clicked off and on.
"""
import os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import tkinter as tk
import numpy as np
import pandas as pd
import aplot
from keys_help import Keys

for name in ("showinfo", "showwarning", "showerror"):
    setattr(aplot.messagebox, name, lambda *a, **k: None)
aplot.messagebox.askyesno = lambda *a, **k: True
aplot.messagebox.askyesnocancel = lambda *a, **k: False

errors = []
root = tk.Tk()
root.report_callback_exception = lambda kind, value, tb: errors.append(value)
SW, SH = root.winfo_screenwidth(), root.winfo_screenheight()
root.geometry(f"{int(SW * 0.44)}x{int(SH * 0.6)}+10+40")
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))
keys = Keys(root)
print("keys:", keys.how)
x = np.linspace(0.0, 10.0, 12)
app.table.set_dataframe(pd.DataFrame({"x": x, "y1": np.sin(x)}), check_all=True)
keys.settle(4)

# -- 1. the Auto switch, clicked --------------------------------------------------
assert app.auto_update_enabled()
keys.click(app.auto_update_cb, 8, app.auto_update_cb.winfo_height() // 2)
assert not app.auto_update_enabled(), "a click switches it off"
keys.click(app.auto_update_cb, 8, app.auto_update_cb.winfo_height() // 2)
assert app.auto_update_enabled()
print("the Auto switch is clicked off and on ok")

# -- 2. the diagram and its second row ---------------------------------------------
plot = app.open_plot("line_symbol")
keys.settle(14)
keys.activate(plot)
row = plot.format_toolbar
right_edge = row.winfo_rootx() + row.winfo_width()
hidden = [w for w in row.winfo_children()
          if w.winfo_ismapped() and w.winfo_rootx() + w.winfo_width() > right_edge + 1]
needed = row.winfo_reqwidth()
print(f"diagram {plot.winfo_width()} px wide, the second row needs {needed} px")
assert plot.lock_button.winfo_ismapped()
assert not hidden and needed <= plot.winfo_width(), \
    f"the second row is cut: needs {needed} px of {plot.winfo_width()}"
# the hint of a top row button stands above it
tip = plot.zoom_in_button.tooltip
window = tip.show()
keys.settle(2)
if window is not None:
    assert window.winfo_rooty() + window.winfo_height() <= plot.zoom_in_button.winfo_rooty(), \
        "above the button"
    tip.hide()
print("every button of the second row is seen; hints stand above ok")

# -- 3. the quick swatch, for real ------------------------------------------------
# (on a screen narrower than 1280 points the windows stand over each other,
# and under Xvfb + openbox - with 1.10.2 as well - clicks into them are then
# not delivered; test_palettes_swatch and test_text_format check the
# popovers at every size)
if SW < 1280:
    print(f"a {SW} px screen: the swatch is clicked for real only from 1280 px")
else:
    dialog = plot.edit_title()
    keys.settle(8)
    keys.activate(dialog)                 # in front, where it is worked in
    swatch = dialog.color
    keys.click(swatch.preview, 10, 8)
    keys.settle(6)
    popup = swatch._popover
    assert popup is not None and popup.winfo_ismapped(), "a click opens the popover"
    tile = popup._basic_tiles[8]                 # the first publication red
    keys.click(tile, 8, 8)
    keys.settle(4)
    assert swatch._popover is None and swatch.color.lower() == "#d62728", swatch.color
    assert plot.fonts["title_color"].lower() == "#d62728", "the title took it"
    print("a click opens the swatch popover, a click on a tile chooses ok")

    keys.click(swatch.preview, 10, 8)
    keys.settle(6)
    popup = swatch._popover
    entry = popup.hex_entry
    keys.click(entry, entry.winfo_width() - 4, entry.winfo_height() // 2)
    keys.settle(2)
    focus_ok = root.focus_get() is entry
    if focus_ok:
        entry.delete(0, "end")
        keys.type("2050c0")
        keys.press("Return")
        keys.settle(4)
        assert swatch._popover is None and swatch.color.lower() == "#2050c0", swatch.color
        print("the hex field takes typed keys and Enter ok")
    else:
        # a frameless window that does not get the keyboard: the field cannot be
        # typed into - that is a fault on this desktop
        raise AssertionError(f"the hex field does not get the keyboard: {root.focus_get()}")

    keys.click(swatch.preview, 10, 8)
    keys.settle(6)
    assert swatch._popover is not None
    keys.click(dialog, 5, dialog.winfo_height() - 5)
    keys.settle(10)
    assert swatch._popover is None, "a click elsewhere closes it"
    keys.click(swatch.preview, 10, 8)
    keys.settle(6)
    keys.press("Escape")
    keys.settle(4)
    assert swatch._popover is None, "Escape closes it"
    dialog.close()
    keys.settle(4)
    print("a click elsewhere and Escape close the popover ok")

# -- 4. the symbol palette, for real --------------------------------------------
if SW >= 1280:
    plot.select_object("text", "title")
    editor = plot.begin_inline_edit("text", "title")
    keys.settle(4)
    editor.delete("1.0", "end")
    editor.insert("1.0", "angle ")
    editor.mark_set("insert", "end-1c")
    keys.click(plot.symbols_button, 10, 8)
    keys.settle(6)
    popup = aplot.SymbolPickerPopover._active[1]
    keys.click(popup.symbol_buttons["θ"], 6, 6)
    keys.settle(6)
    assert plot._inline is not None, "the text stays open while the palette is used"
    assert editor.get("1.0", "end-1c") == "angle θ", editor.get("1.0", "end-1c")
    keys.click(plot.symbols_button, 10, 8)
    keys.settle(4)
    assert aplot.SymbolPickerPopover._active is None, "a second click closes it"
    plot.commit_inline_edit()
    keys.settle(4)
    assert plot.ax.get_title() == "angle θ"
    print("a letter clicked in the palette goes into the text written in place ok")

assert not errors, errors
keys.close()
print("ALL OK")
