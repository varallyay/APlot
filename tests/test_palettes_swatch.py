"""Headless test (1.11.0): scientific colour palettes and the quick swatch.

* the eight palettes, found by name (any case), the default one keeping
  matplotlib's colours so that old graphs look the same;
* `Settings > Plot > Curve colour palette` colours the curves of a new
  diagram; `Apply colour palette` (right click on the paper, `Title and
  fonts`) recolours lines, markers, bars and hollow markers in ONE Undo
  step; the palette is saved with the graph and carried by `Copy graph
  style`, while locks and groups are not;
* the quick swatch: a click opens the popover with the palette of the
  diagram, the basic colours, the recent ones and a hex field; a tile or
  `#RGB` / `RRGGBB` chooses, a wrong hex says so, a second click closes it,
  Escape closes it, only one is open at a time.
"""
import os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
import numpy as np
import pandas as pd
import aplot
from matplotlib.colors import to_hex

for name in ("showinfo", "showwarning", "showerror"):
    setattr(aplot.messagebox, name, lambda *a, **k: None)
aplot.messagebox.askyesno = lambda *a, **k: True
aplot.messagebox.askyesnocancel = lambda *a, **k: False

errors = []
root = tk.Tk()
root.report_callback_exception = lambda kind, value, tb: errors.append(value)
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))


def settle(times=4, pause=0.03):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


def colors_of(window):
    return [to_hex(line.get_color()) for line in window.series.values()]


# -- 1. the palettes -------------------------------------------------------------
assert len(aplot.COLOR_PALETTES) == 8
assert aplot.resolve_palette_name("okabe-ito (colorblind-safe)") == "Okabe-Ito (Colorblind-safe)"
assert aplot.resolve_palette_name("no such") == aplot.DEFAULT_PALETTE
assert aplot.resolve_palette_name(None) == aplot.DEFAULT_PALETTE
import matplotlib
tab10 = [to_hex(c) for c in matplotlib.rcParams["axes.prop_cycle"].by_key()["color"]]
assert [c.lower() for c in aplot.palette_colors(None)] == tab10, "old graphs look the same"
for pname, pcolors in aplot.COLOR_PALETTES:
    assert len(pcolors) >= 7, pname
    assert all(aplot.safe_hex(c, None) for c in pcolors), pname
    icon = aplot.palette_strip_icon(pcolors, master=root)
    assert icon.width() == 60 and icon.height() == 12
print("eight palettes, the default keeps matplotlib's colours ok")

x = np.linspace(0.0, 1.0, 8)
app.table.set_dataframe(pd.DataFrame({"x": x, "a": x, "b": x * 2, "c": x * 3}),
                        check_all=True)
settle(2)

# -- 2. the palette of the settings colours a new diagram ---------------------------
app.settings.set("plot", "palette", "Okabe-Ito (Colorblind-safe)")
okabe = [c.lower() for c in aplot.palette_colors("Okabe-Ito (Colorblind-safe)")]
plot = app.open_plot("line_symbol")
settle(10)
assert plot.palette_name == "Okabe-Ito (Colorblind-safe)"
assert colors_of(plot) == okabe[:3], colors_of(plot)
app.settings.set("plot", "palette", aplot.DEFAULT_PALETTE)
print("Settings > Plot > Curve colour palette colours a new diagram ok")

# -- 3. Apply colour palette: one Undo step ------------------------------------------
plot.series["b"].set_markerfacecolor("none")      # a hollow marker stays hollow
nature = [c.lower() for c in aplot.palette_colors("Nature (NPG)")]
assert plot.apply_color_palette("Nature (NPG)")
settle(4)
assert colors_of(plot) == nature[:3], colors_of(plot)
assert str(plot.series["b"].get_markerfacecolor()).lower() == "none"
assert to_hex(plot.series["b"].get_markeredgecolor()) == nature[1]
app.undo_step()
settle(4)
assert colors_of(plot) == okabe[:3], "one Undo takes it all back"
assert plot.palette_name == "Okabe-Ito (Colorblind-safe)"
app.redo_step()
settle(4)
assert colors_of(plot) == nature[:3]
print("Apply colour palette recolours every curve in one Undo step ok")

# bars and the menu of the paper
bars = app.open_plot("bar")
settle(10)
menus = []
real_popup = tk.Menu.tk_popup
tk.Menu.tk_popup = lambda self, *a, **k: menus.append(self)
try:
    bars.show_object_menu(3, 3, 10, 10)
    top = menus[-1]
    cascades = {top.entrycget(i, "label"): i for i in range(top.index("end") + 1)
                if top.type(i) == "cascade"}
    assert "Apply colour palette" in cascades, list(cascades)
    sub = bars._palette_menu
    entries = [sub.entrycget(i, "label") for i in range(sub.index("end") + 1)]
    assert len(entries) == 8 and entries[0].startswith("✓"), entries
    sub.invoke(entries.index("   Paul Tol Bright"))
    settle(6)
finally:
    tk.Menu.tk_popup = real_popup
tol = [c.lower() for c in aplot.palette_colors("Paul Tol Bright")]
assert bars.palette_name == "Paul Tol Bright"
for index, column in enumerate(bars.series):
    cfg = bars.bar_cfg.get(column)
    if cfg is not None:
        assert aplot.safe_hex(cfg["color"]).lower() == tol[index], (column, cfg)
print("the menu of the paper offers the palettes, bars take them ok")

# -- 4. saved with the graph and carried by Copy graph style -----------------------
state = plot.to_state()
assert state["palette"] == "Nature (NPG)"
other = app.open_plot("line")
settle(10)
note = other.add_note((0.5, 0.5), text="mine")
plot_note = plot.add_note((0.2, 0.2), text="theirs")
plot.set_object_locked("text", "title", True)
plot.object_groups = [[("note", plot_note), ("text", "title")]]
other_doc = app.plot_document(other)
plot.copy_graph_style()
assert other.paste_graph_style()
settle(6)
assert other.palette_name == "Nature (NPG)", other.palette_name
assert not other.is_object_locked("text", "title"), "a lock is not a look"
assert other.object_groups == [], "groups belong to their own graph"
assert note in other.note_state
app.apply_plot_document(app.plot_document(plot))
reopened = plot.to_state()
assert reopened["palette"] == "Nature (NPG)" and reopened["locked_texts"] == ["title"]
print("the palette is saved and copied with the style; locks and groups are not ok")

# -- 5. the quick swatch ---------------------------------------------------------
dialog = tk.Toplevel(root)
dialog.plot = plot                                # as the property windows have
chosen = []
swatch = aplot.ColorSwatch(dialog, "#123456", command=chosen.append)
swatch.pack()
second = aplot.ColorSwatch(dialog, "#000000")
second.pack()
settle(4)
popup = swatch.choose()
settle(4)
assert popup is not None and popup.winfo_exists()
assert len(popup._palette_tiles) == len(aplot.palette_colors("Nature (NPG)")), \
    "the palette of the diagram the window belongs to"
assert len(popup._basic_tiles) == 16
assert popup.hex_var.get() == "#123456"
popup._palette_tiles[2].event_generate("<Button-1>")
settle(4)
assert not popup.winfo_exists(), "a tile chooses and closes"
assert swatch.color.lower() == nature[2] and chosen[-1].lower() == nature[2]
assert aplot.ColorSwatch._recent_colors[0] == nature[2]

popup = swatch.choose()
settle(2)
assert len(popup._recent_tiles) >= 1
popup.hex_var.set("f0a")
popup.apply_hex()
settle(2)
assert swatch.color.lower() == "#ff00aa", swatch.color
popup = swatch.choose()
popup.hex_var.set("zzz")
popup.apply_hex()
settle(2)
assert popup.winfo_exists(), "a wrong hex keeps the popover open"
assert swatch.color.lower() == "#ff00aa"
# a second click closes it; another swatch's click replaces it
assert swatch.choose() is None and swatch._popover is None
popup = swatch.choose()
other_popup = second.choose()
settle(2)
assert not popup.winfo_exists() and other_popup.winfo_exists(), "one at a time"
other_popup.focus_force(); settle(2); other_popup.event_generate("<Escape>", when="tail"); settle(2)
settle(2)
assert aplot.ColorSwatch._open_popover is None
for raw, want in (("#ABC", "#aabbcc"), ("00ff00", "#00ff00"), ("red", "#ff0000"),
                  ("", None), ("12345", None)):
    got = aplot.ColorSwatch._parse_hex_input(raw)
    assert (got.lower() if got else got) == want, (raw, got)
# the popover is closed with its window
popup = swatch.choose()
dialog.destroy()
settle(2)
assert not popup.winfo_exists()
print("the quick swatch: palette, basics, recent, hex, Esc, one at a time ok")

assert not errors, errors
print("ALL OK")
