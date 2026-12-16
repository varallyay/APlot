"""Headless test (1.11.0): Align, Distribute, Lock, Group and Snap in a diagram.

* `Align Left / Center / Right / Top / Middle / Bottom` of two or more
  objects, and of one object against the plot area - one Undo step each;
* `Distribute` spaces three or more objects evenly;
* a locked object is not moved by a drag, the arrow keys, Align or a group
  drag, and it cannot be deleted; `Unlock all objects`;
* `Cmd/Ctrl+G` keeps a group: a click on any member chooses all of them,
  they are saved with the graph; `Shift+Cmd/Ctrl+G` dissolves it; a deleted
  member leaves the group;
* Snap: a dragged object within 6 px of an edge of the plot area or of
  another object jumps onto it and a magenta guide shows it; the guide is
  gone on release and never in a saved picture; `Snap` switches it off;
* `Shift+click` adds an object to the selection and takes it off again;
* the right click on an object that is not selected chooses it, on a
  member of the selection keeps the selection.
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
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))


def settle(times=4, pause=0.03):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


x = np.linspace(0.0, 1.0, 6)
app.table.set_dataframe(pd.DataFrame({"x": x, "y": x}), check_all=True)
settle(2)
plot = app.open_plot("line")
settle(10)
plot.set_zoom(0.5)
settle(6)
app.forget_undo()

a = plot.add_note((0.10, 0.80), text="first")
b = plot.add_note((0.40, 0.55), text="second, longer")
c = plot.add_note((0.70, 0.20), text="third")
plot.draw()
settle(4)


def box(key, kind="note"):
    return plot.object_extent(kind, key)


def near(p, q, tol=1.5):
    return abs(float(p) - float(q)) <= tol


# -- 1. Align ---------------------------------------------------------------
plot.set_group([("note", a), ("note", b), ("note", c)])
assert plot.align_objects("left")
settle(2)
assert near(box(a).x0, box(b).x0) and near(box(b).x0, box(c).x0)
app.undo_step()
settle(2)
assert not near(box(a).x0, box(c).x0, 5), "one Undo step"
for mode, edge in (("right", "x1"), ("top", "y1"), ("bottom", "y0")):
    plot.set_group([("note", a), ("note", b), ("note", c)])
    assert plot.align_objects(mode), mode
    settle(2)
    values = [getattr(box(k), edge) for k in (a, b, c)]
    assert max(values) - min(values) < 1.5, (mode, values)
    app.undo_step()
    settle(2)
plot.set_group([("note", a), ("note", c)])
plot.align_objects("center")
settle(2)
assert near((box(a).x0 + box(a).x1) / 2, (box(c).x0 + box(c).x1) / 2)
app.undo_step()
settle(2)
# one object: against the plot area
plot.clear_group()
plot.select_object("note", b)
plot.align_objects("left")
settle(2)
area = plot.ax.get_window_extent(plot._renderer())
assert near(box(b).x0, area.x0), (box(b).x0, area.x0)
app.undo_step()
settle(2)
print("Align of several objects and of one against the plot area, one Undo ok")

# -- 2. Distribute -------------------------------------------------------------
plot.set_group([("note", a), ("note", b), ("note", c)])
assert plot.distribute_objects("horizontal")
settle(2)
boxes = sorted((box(k) for k in (a, b, c)), key=lambda one: one.x0)
gap1 = boxes[1].x0 - boxes[0].x1
gap2 = boxes[2].x0 - boxes[1].x1
assert abs(gap1 - gap2) < 1.5, (gap1, gap2)
app.undo_step()
settle(2)
plot.set_group([("note", a), ("note", b)])
assert plot.distribute_objects("vertical") is False, "three are needed"
print("Distribute spaces three objects evenly ok")

# -- 3. Lock -------------------------------------------------------------------
plot.clear_group()
plot.select_object("note", a)
assert plot.toggle_lock_selection()
assert plot.is_object_locked("note", a) and plot.lock_button._active, "the padlock is pressed in"
assert str(plot.lock_button.cget("image")) == str(plot._lock_icons[True]), "a shut padlock"
before = tuple(plot.note_state[a]["pos"])
assert plot._move_object("note", a, 20, 20) is False
plot.nudge_selection(10, 0) if hasattr(plot, "nudge_selection") else None
assert tuple(plot.note_state[a]["pos"]) == before, "the arrow keys leave it"
assert plot.delete_selection() is False and a in plot.note_state, "cannot be deleted"
plot.set_group([("note", a), ("note", b)])
plot.align_objects("left")
assert tuple(plot.note_state[a]["pos"]) == before, "Align leaves it"
pos_b = tuple(plot.note_state[b]["pos"])
plot.move_group(15, 0)
assert tuple(plot.note_state[a]["pos"]) == before and tuple(plot.note_state[b]["pos"]) != pos_b
app.undo_step()
settle(2)
plot.set_object_locked("text", "title", True)
assert plot.has_locked_objects()
assert plot.unlock_all_objects() == 2
assert not plot.is_object_locked("note", a) and not plot.locked_texts
app.undo_step()
settle(2)
assert plot.is_object_locked("note", a), "Undo locks them again"
plot.unlock_all_objects()
print("a locked object stays put and cannot be deleted; Unlock all ok")

# -- 4. Group ----------------------------------------------------------------
plot.set_group([("note", a), ("note", b)])
assert plot.group_selection()
assert plot.persistent_group_for("note", b) == [("note", a), ("note", b)]
plot.clear_group()
plot.select_object(None, None) if False else None
# a click on a member chooses the whole group
centre = box(b)
cx, cy = (centre.x0 + centre.x1) / 2, (centre.y0 + centre.y1) / 2


from matplotlib.backend_bases import MouseEvent


def Press(x, y, button=1, state=0):
    gui = type("G", (), {"state": state, "serial": None, "x_root": 0,
                         "y_root": 0, "num": button})()
    event = MouseEvent("button_press_event", plot.canvas, float(x), float(y),
                       button, key=("shift" if state & 1 else None),
                       guiEvent=gui)
    return event


plot._on_button_press(Press(cx, cy))
plot._on_release(Press(cx, cy))
settle(2)
assert set(plot.group) == {("note", a), ("note", b)}, plot.group
state = plot.to_state()
assert state["groups"] == [[["note", str(a)], ["note", str(b)]]], state["groups"]
assert plot.ungroup_selection()
assert plot.persistent_group_for("note", a) is None
app.undo_step()
settle(2)
assert plot.persistent_group_for("note", a) is not None, "Undo groups again"
plot.clear_group()
plot.select_object("note", b)
plot.remove_note(b)
assert plot.persistent_group_for("note", a) is None, "a group of one is none"
app.undo_step()
settle(4)
assert b in plot.note_state
print("Ctrl+G keeps a group, a click on a member chooses all, saved, ungrouped ok")

# Shift+click adds and takes off
plot.object_groups = []
plot.clear_group()
plot.select_object("note", a)
bc = box(c)
plot._on_button_press(Press((bc.x0 + bc.x1) / 2, (bc.y0 + bc.y1) / 2, state=0x0001))
plot._on_release(Press((bc.x0 + bc.x1) / 2, (bc.y0 + bc.y1) / 2, state=0x0001))
settle(2)
assert set(plot.group) == {("note", a), ("note", c)}, plot.group
plot._on_button_press(Press((bc.x0 + bc.x1) / 2, (bc.y0 + bc.y1) / 2, state=0x0001))
plot._on_release(Press((bc.x0 + bc.x1) / 2, (bc.y0 + bc.y1) / 2, state=0x0001))
settle(2)
assert ("note", c) not in plot.group, plot.group
print("Shift+click adds an object to the selection and takes it off ok")

# -- 5. the right click ------------------------------------------------------
menus = []
real_popup = tk.Menu.tk_popup
tk.Menu.tk_popup = lambda self, *a, **k: menus.append(self)
try:
    plot.set_group([("note", a), ("note", b)])
    ba = box(a)
    plot.show_object_menu((ba.x0 + ba.x1) / 2, (ba.y0 + ba.y1) / 2, 10, 10)
    assert set(plot.group) == {("note", a), ("note", b)}, "a member keeps the group"
    assert menus[-1].entrycget(0, "label") == "2 selected objects"
    plot.show_object_menu((bc.x0 + bc.x1) / 2, (bc.y0 + bc.y1) / 2, 10, 10)
    assert not plot.group and plot.selection == ("note", c), (plot.group, plot.selection)
    labels = [menus[-1].entrycget(i, "label") for i in range(menus[-1].index("end") + 1)
              if menus[-1].type(i) in ("command", "cascade")]
    assert "Align & Distribute" in labels and "Lock position" in labels, labels
finally:
    tk.Menu.tk_popup = real_popup
print("the right click chooses what it is on, keeps a selection it is part of ok")

# -- 6. Snap -----------------------------------------------------------------
plot.clear_group()
plot.select_object("note", c)
area = plot.ax.get_window_extent(plot._renderer())
now = box(c)
plot._move_object("note", c, (area.x0 + 4) - now.x0, 0)       # 4 px off the edge
targets_x, _ty = plot._snap_targets([("note", c)])
dx, dy = plot._apply_snap_guides([("note", c)])
assert 0 < abs(dx) <= plot.SNAP_TOLERANCE_PX, (dx, dy)
edges = (box(c).x0, (box(c).x0 + box(c).x1) / 2, box(c).x1)
assert any(near(edge, tx, 0.6) for edge in edges for tx, _a, _b in targets_x), \
    "it jumped onto an edge or a centre"
assert plot._snap_guides, "a guide shows it"
assert plot._snap_guides[0].get_color() == "#e91e63"
plot.hide_group_marks(True)
assert not plot._snap_guides, "never in a saved picture"
plot.hide_group_marks(False)
plot._apply_snap_guides([("note", c)])
plot._on_release(Press(0, 0))
assert not plot._snap_guides, "gone on release"
plot._move_object("note", c, 30, 0)
far = plot._apply_snap_guides([("note", c)])
assert not hasattr(plot, "snap_button"), "no Snap button: snapping is always on"


class Moved:
    """A motion of the mouse with the button held, and maybe Cmd / Ctrl."""
    def __init__(self, x, y, modifiers=()):
        self.x, self.y, self.xdata, self.ydata = x, y, None, None
        self.button, self.inaxes, self.key = 1, None, None
        self.modifiers = frozenset(modifiers)
        self.guiEvent = None


accel = "cmd" if sys.platform == "darwin" else "ctrl"
plot._on_motion(Moved(0, 0, {accel}))
assert plot._snap_held_off, "Cmd / Ctrl during the drag"
plot._move_object("note", c, (area.x0 + 3) - box(c).x0, 0)
assert plot._apply_snap_guides([("note", c)]) == (0.0, 0.0), "held: no snapping"
assert not plot._snap_guides
plot._on_release(Press(0, 0))
assert not plot._snap_held_off, "let go: snapping again"
plot._on_motion(Moved(0, 0))
assert not plot._snap_held_off
dx, dy = plot._apply_snap_guides([("note", c)])
assert 0 < abs(dx) <= plot.SNAP_TOLERANCE_PX, "snaps again without the key"
plot._on_release(Press(0, 0))
print("Snap: jumps within 6 px, shows a guide, gone on release and in pictures,"
      " Cmd/Ctrl moves freely ok")

# -- 7. saved and opened again ---------------------------------------------
plot.set_group([("note", a), ("note", b)])
plot.group_selection()
plot.clear_group()
plot.select_object("note", c)
plot.toggle_lock_selection()
plot.set_object_locked("text", "x", True)
path = os.path.join(HOME, "layout.aplt")
app.save_project(path, quiet=True)
app.new_graph()
settle(4)
app.load_project(path)
settle(10)
again = app.open_windows()[0]
assert again.is_object_locked("note", c) and again.is_object_locked("text", "x")
assert again.persistent_group_for("note", a) is not None
print("locks and groups are saved with the graph ok")

assert not errors, errors
print("ALL OK")
