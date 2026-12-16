"""Headless test (1.9.1): arrows with a head at both ends, and stars.

An arrow stores the head of its tail apart (`tail_head`, "none" for an
arrow with a head at its tip only); `Heads at: Both ends` in the arrow
properties gives the tail the same head as the tip, and `Both ends` in the
menu of the arrow tool draws new arrows that way (kept in the settings).
A file without `tail_head` opens with one head per arrow.  The drawing
tool has three stars after the ellipse: 4, 5 and 6 points, filling their
box, in the diagram, in the exported program and in the saved graph.
"""
import os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
import numpy as np
import pandas as pd
import aplot

for name in ("showinfo", "showwarning", "showerror"):
    setattr(aplot.messagebox, name, lambda *a, **k: None)
aplot.messagebox.askyesno = lambda *a, **k: True
aplot.messagebox.askyesnocancel = lambda *a, **k: False

errors = []
root = tk.Tk()
root.report_callback_exception = lambda kind, value, tb: errors.append(value)
root.geometry("900x600+20+40")
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))


def settle(times=4, pause=0.03):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


x = np.arange(1.0, 11.0)
app.table.set_dataframe(pd.DataFrame({"x": x, "y": 2 * x}), check_all=True)
settle(4)
plot = app.open_plot("line_symbol")
settle(10)

# -- 1. one head, as before; then both ends through the properties -------------
key = plot.add_arrow("triangle", (0.2, 0.5), (0.8, 0.5))
state = plot.arrow_state[key]
assert state["tail_head"] == "none" and not aplot.arrow_both_ends(state)
assert len(plot.arrows[key]) == 2, "a shaft and one head"
shaft = plot.arrows[key][0].get_xdata()
assert abs(shaft[0] - 0.2) < 1e-9 and shaft[1] < 0.8
dialog = plot.edit_arrow(key)
settle(4)
assert dialog.ends_var.get() == "Tip only"
dialog.ends_var.set("Both ends")
dialog.apply()
settle(2)
assert state["tail_head"] == "triangle" and aplot.arrow_both_ends(state)
assert len(plot.arrows[key]) == 3, "a shaft and two heads"
shaft = plot.arrows[key][0].get_xdata()
assert shaft[0] > 0.2 and shaft[1] < 0.8, shaft
tip_head, tail_head = plot.arrows[key][1], plot.arrows[key][2]
assert np.isclose(tip_head.get_xy()[:, 0].max(), 0.8)
assert np.isclose(tail_head.get_xy()[:, 0].min(), 0.2)
# the head shape changes at both ends together
dialog.head_var.set("Chevron head")
dialog.apply()
settle(2)
assert state["head"] == "chevron" and state["tail_head"] == "chevron"
assert len(plot.arrows[key]) == 3
dialog.head_var.set("Concave head")
dialog.apply()
dialog.ends_var.set("Tip only")
dialog.apply()
assert state["tail_head"] == "none" and len(plot.arrows[key]) == 2
dialog.ends_var.set("Both ends")
dialog.apply()
dialog.close()
settle(2)
# a short arrow: each head takes at most half of it
short = plot.add_arrow("triangle", (0.5, 0.2), (0.62, 0.2))
plot.arrow_state[short]["tail_head"] = "triangle"
plot.arrow_state[short]["size"] = 400.0
plot.refresh_arrow(short)
_start, _end, heads = plot._arrow_parts(plot.arrow_state[short])
assert len(heads) == 2
tip_points = np.array(heads[0][2])
tail_points = np.array(heads[1][2])
assert tip_points[:, 0].min() >= 0.56 - 1e-9 and tail_points[:, 0].max() <= 0.56 + 1e-9
plot.remove_arrow(short)
print("both ends through the arrow properties ok")

# -- 2. the arrow tool: Both ends for new arrows, kept in the settings ----------
menu = plot.show_arrow_menu(popup=False)
labels = [menu.entrycget(i, "label") for i in range(menu.index("end") + 1)
          if menu.type(i) != "separator"]
assert labels == [name for name, _c in aplot.ARROW_HEADS] + ["Both ends"], labels
assert not plot.arrow_both and not plot.arrow_button.both
plot.set_arrow_both(True, arm=False)
assert plot.arrow_button.both
new = plot.add_arrow(None, (0.3, 0.3), (0.6, 0.6))
assert plot.arrow_state[new]["tail_head"] == plot.arrow_head
assert len(plot.arrows[new]) == 3
plot.arm_arrow_drawing("convex", armed=False)     # another head: both stay
assert plot.arrow_button.both
again = aplot.Config(os.path.join(HOME, "settings.json"))
assert again.get("arrow", "ends") == "Both ends", again.get("arrow", "ends")
print("Both ends in the menu of the arrow tool ok")

# -- 3. stars: after the ellipse, filling their box ------------------------------
codes = [code for _name, code in aplot.SHAPE_KINDS]
assert codes[codes.index("ellipse") + 1:codes.index("ellipse") + 4] == \
    ["star4", "star5", "star6"], codes
for kind, count in (("star4", 4), ("star5", 5), ("star6", 6)):
    corners = np.array(aplot.star_points(kind, 0.1, 0.2, 0.3, 0.4))
    assert len(corners) == 2 * count
    assert np.isclose(corners[:, 0].min(), 0.1) and np.isclose(corners[:, 0].max(), 0.4)
    assert np.isclose(corners[:, 1].min(), 0.2) and np.isclose(corners[:, 1].max(), 0.6)
    assert np.isclose(corners[0, 1], 0.6), "the first point straight up"
    assert aplot.shape_tool_icon(kind) is not None
stars = {}
for index, kind in enumerate(("star4", "star5", "star6")):
    stars[kind] = plot.add_shape(kind, (0.1 + 0.3 * index, 0.1), (0.2, 0.2))
    patch = plot.shapes[stars[kind]]
    assert isinstance(patch, aplot.Polygon)
    assert len(patch.get_xy()) >= 2 * int(kind[-1])
    plot.shape_button.set_shape(kind)
settle(4)
# a click in the middle hits the star, a corner of its box does not
patch = plot.shapes[stars["star5"]]
middle = patch.get_transform().transform((0.5, 0.2))
inside = plot.ax.transAxes.transform((0.5, 0.2))
corner = plot.ax.transAxes.transform((0.401, 0.101))
assert plot.shape_at(*inside) == stars["star5"]
assert plot.shape_at(*corner) != stars["star5"]
dialog = plot.edit_shape(stars["star6"])
settle(4)
assert "6-pointed star" in dialog.title()
dialog.close()
print("three stars after the ellipse ok")

# -- 4. the exported program and the saved graph ---------------------------------
script = plot.to_script()
assert script.count("joinstyle='miter'") >= 3
compile(script, "graph.py", "exec")
document = plot.to_state()
saved = [one for one in document["arrows"] if one["name"] == str(key)][0]
assert saved["tail_head"] == "concave", saved
path = os.path.join(HOME, "kept.aplt")
assert app.save_project(path, quiet=True)
assert app.load_project(path)
settle(10)
plot = app.open_windows()[-1]
both = [state for state in plot.arrow_state.values()
        if aplot.arrow_both_ends(state)]
assert len(both) == 2, plot.arrow_state
kinds = sorted(state["kind"] for state in plot.shape_state.values())
assert kinds == ["star4", "star5", "star6"], kinds
# an older file: no tail_head -> a head at the tip only, whatever the setting
old = plot.to_state()
for arrow in old["arrows"]:
    arrow.pop("tail_head", None)
plot.apply_state(old)
settle(4)
assert plot.arrow_both                          # new arrows: both ends
assert not any(aplot.arrow_both_ends(state)
               for state in plot.arrow_state.values()), plot.arrow_state
print("the exported program, the saved graph and older files ok")

assert not errors, errors
print("ALL OK")
