"""Headless test: what the property windows of a diagram change, and a text
dragged with the pointer, are steps of Undo and Redo of their own.

* a colour scale chosen in `Curve properties` is a step: Undo after a later
  drag of the title takes back only the drag, and Redo brings the drag
  back - the colour scale stays (before, the change of the curve window
  was no step at all, and neither was the drag of the title: Undo went
  back to an older step and took the colour scale with it);
* changes made one right after the other in the same window (a number
  being typed) are one step;
* an open curve window shows what the curve has after Undo, so its next
  change does not send the old settings back;
* the title, axis label and text box windows are steps as well;
* the toolbar has Bring to front and Send to back after Picture, between
  two lines; the title is in the stack and can be covered;
* deleting a sheet deletes the diagrams drawn from it alone, closed ones
  too, and keeps those of a sheet that is glued to others.
"""
import os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
from tkinter import ttk
import numpy as np
import pandas as pd
import aplot
from matplotlib.backend_bases import MouseEvent

for name in ("showinfo", "showwarning", "showerror"):
    setattr(aplot.messagebox, name, lambda *a, **k: None)
asked = []


def say_yes(*args, **_kw):
    asked.append(args)
    return True


aplot.messagebox.askyesno = say_yes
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


def mouse(plot, name, x, y):
    event = MouseEvent(name, plot.canvas, x, y, button=1)
    {"button_press_event": plot._on_button_press,
     "motion_notify_event": plot._on_motion,
     "button_release_event": plot._on_release}[name](event)


def drag(plot, start, end, steps=5):
    mouse(plot, "button_press_event", *start)
    for step in range(1, steps + 1):
        mouse(plot, "motion_notify_event",
              start[0] + (end[0] - start[0]) * step / steps,
              start[1] + (end[1] - start[1]) * step / steps)
    mouse(plot, "button_release_event", *end)
    settle(2)


def long_ago():
    """The steps so far were made a while ago: the next one is new."""
    for step in app.undo.done:
        step.stamp -= 10.0 * aplot.UNDO_MERGE_SECONDS


def labels():
    return [step.label for step in app.undo.done]


gx, gy = np.meshgrid(np.linspace(0.0, 4.0, 9), np.linspace(0.0, 3.0, 7))
grid = pd.DataFrame({"x": gx.ravel(), "y": gy.ravel(),
                     "z": np.sin(gx.ravel()) * gy.ravel()})
app.table.set_dataframe(grid, check_all=True)
settle(2)
plot = app.open_plot("pcolor")
settle(8)
plot.apply_title_artist("A colour surface")
plot.draw()
settle(2)
column = next(name for name in plot.series
              if plot.series_style.get(name, plot.plot_style) == "pcolor")
app.forget_undo()


def cmap():
    return plot.surface_cfg[column]["cmap"]


def curve_window():
    return plot._dialogs.get(id(plot.series[column]))


def choose(code):
    dialog = curve_window()
    dialog.sf_cmap_var.set(aplot.name_of(aplot.COLOR_MAPS, code, code))
    dialog._apply()
    settle(3)


# -- 1. a colour scale, then the title dragged: Undo takes back the drag ----
plot.open_series_dialog(plot.series[column])
settle(4)
choose("cividis")
long_ago()
choose("coolwarm")
assert cmap() == "coolwarm"
assert len(app.undo.done) == 2, labels()
long_ago()
plot.canvas.draw()
box = plot.text_artist("title").get_window_extent(plot.canvas.get_renderer())
start = ((box.x0 + box.x1) / 2.0, (box.y0 + box.y1) / 2.0)
before = tuple(plot.text_offset["title"])
drag(plot, start, (start[0] + 40, start[1] + 12))
moved = tuple(plot.text_offset["title"])
assert moved != before
assert labels()[-1] == "moving the object", labels()
assert app.undo_step()
settle(3)
assert cmap() == "coolwarm", cmap()
assert tuple(plot.text_offset["title"]) == before
assert app.redo_step()
settle(3)
assert cmap() == "coolwarm", cmap()
assert tuple(plot.text_offset["title"]) == moved
assert app.undo_step() and app.undo_step()
settle(3)
assert cmap() == "cividis", cmap()
assert app.redo_step()
settle(3)
assert cmap() == "coolwarm" and tuple(plot.text_offset["title"]) == before
print("a colour scale is a step, the drag of the title another ok")

# -- 2. typing a number is one step ----------------------------------------
app.redo_step()
settle(3)
long_ago()
count = len(app.undo.done)
dialog = curve_window()
for text in ("0", "0.", "0.5"):
    dialog.sf_alpha_var.set(text)
    settle(1)
assert plot.surface_cfg[column]["alpha"] == 0.5
assert len(app.undo.done) == count + 1, labels()
print("the keys of one number are one step ok")

# -- 3. the curve window shows what Undo put back ---------------------------
open_one = curve_window()
assert app.undo_step()
settle(4)
assert plot.surface_cfg[column]["alpha"] == 1.0
dialog = curve_window()
assert dialog is open_one and dialog.winfo_exists(), "the same window stays"
assert float(dialog.sf_alpha_var.get()) == 1.0, dialog.sf_alpha_var.get()
assert app.undo.can_redo(), "showing it again made no step"
choose("plasma")
assert cmap() == "plasma" and plot.surface_cfg[column]["alpha"] == 1.0
assert not app.undo.can_redo()
dialog.close()
settle(2)
print("the curve window follows Undo and sends nothing old back ok")

# -- 4. the text windows are steps too --------------------------------------
long_ago()
window = plot.edit_axis_label("x")
settle(4)
old_label = plot.axis_label("x")
window.text_var.set("Width [um]")
window.apply()
settle(3)
assert plot.axis_label("x") == "Width [um]"
assert labels()[-1] == "the axis label", labels()
assert app.undo_step()
settle(3)
assert plot.axis_label("x") == old_label
assert app.redo_step()
settle(3)
assert plot.axis_label("x") == "Width [um]"
print("the label window is a step ok")

window.close()
settle(2)

# -- 6. Picture | Bring to front, Send to back | Align -----------------------
left = [w for w in plot.toolbar.pack_slaves()
        if w.pack_info().get("side") == "left"]
at = left.index(plot.align_menu_button)
assert left[at - 1].winfo_class() == "TSeparator"
assert left[at - 3:at - 1] == [plot.front_button, plot.back_button]
assert left[at - 4].winfo_class() == "TSeparator"
assert left[at - 5] is plot.picture_button
print("Picture | Bring to front, Send to back | Align ok")

# -- 6b. the title is in the stack: an object laid over it covers it --------
assert ("text", "title") in plot.stack_members()
assert plot.stack_members()[0] == ("text", "title"), plot.stack_members()
key = plot.add_shape("rect", (0.4, 1.0), (0.2, 0.1))
settle(2)
assert plot.object_z("shape", key) > plot.ax.title.get_zorder()
plot.select_object("text", "title")
long_ago()
assert plot.front_selection()
settle(2)
assert plot.stack_members()[-1] == ("text", "title")
assert plot.ax.title.get_zorder() > plot.object_z("shape", key)
assert labels()[-1] == "the order of the objects", labels()
saved = plot.to_state()["title"]["z"]
assert saved == plot.ax.title.get_zorder()
assert "zorder=" in plot.to_script()
assert plot.back_selection()
settle(2)
assert plot.stack_members()[0] == ("text", "title")
assert app.undo_step()
settle(3)
assert plot.ax.title.get_zorder() == saved, "Undo puts the title back in front"
plot.select_object("shape", key)
assert plot.back_selection() and plot.stack_members()[0] == ("shape", key)
plot.remove_shape(key)
settle(2)
print("the title is in the stack, the toolbar moves it ok")

# -- 6c. Bring forward / Send backward go past what overlaps -----------------
# the title steps past the curves and the axes it does not touch: one
# Send backward takes it behind a drawing laid over it (before, it went
# behind one neighbour per click, and nothing showed for a dozen clicks)
key = plot.add_shape("rect", (0.4, 1.0), (0.2, 0.1))
far = plot.add_shape("rect", (1.25, 1.3), (0.05, 0.05))   # touches nothing
settle(2)
plot.select_object("text", "title")
long_ago()
assert plot.front_selection()
settle(2)
order = plot.stack_members()
assert order[-1] == ("text", "title") and len(order) > 4, order
assert plot.lower_selection()
settle(2)
order = plot.stack_members()
assert order.index(("text", "title")) == order.index(("shape", key)) - 1, order
assert plot.ax.title.get_zorder() < plot.object_z("shape", key)
assert plot.raise_selection()          # ...and one click brings it out again
settle(2)
order = plot.stack_members()
assert order.index(("text", "title")) > order.index(("shape", key)), order
assert plot.ax.title.get_zorder() > plot.object_z("shape", key)
# nothing overlaps the far drawing: one step takes it the whole way
plot.select_object("shape", far)
assert plot.back_selection()
assert plot.raise_selection()
assert plot.stack_members()[-1] == ("shape", far), plot.stack_members()
plot.remove_shape(far)
plot.remove_shape(key)
settle(2)
print("Bring forward and Send backward go past what overlaps ok")

# -- 7. a deleted sheet takes its diagrams with it ---------------------------
lines = pd.DataFrame({"t": np.arange(5.0), "v": np.arange(5.0) ** 2})
app.add_tab(f"Sheet {len(app.tables) + 1}")
settle(2)
second = len(app.tables) - 1
app.notebook.select(second)
settle(2)
app.table.set_dataframe(lines, check_all=True)
settle(2)
shown = app.open_plot("line")
settle(6)
hidden = app.open_plot("scatter")
settle(6)
assert shown.source_tab == second and hidden.source_tab == second
hidden.close_window()
settle(3)
assert hidden in app.closed_windows()
assert app.diagrams_of_tab(second) == [shown, hidden]
asked.clear()
app.delete_tab(second)
settle(4)
assert len(asked) == 1 and "2 diagrams" in asked[0][1], asked
assert not shown.winfo_exists() and not hidden.winfo_exists()
assert app.open_windows() == [plot], app.open_windows()
assert plot.source_tab == 0
print("deleting a sheet deletes its diagrams, closed ones too ok")

# a sheet glued to the one before it: its diagrams have the other sheet
app.add_tab(f"Sheet {len(app.tables) + 1}")
settle(2)
glued = len(app.tables) - 1
app.tables[glued].plot_with_previous_var.set(True)
settle(2)
assert app.diagrams_of_tab(0) == [] and app.diagrams_of_tab(glued) == []
asked.clear()
app.delete_tab(glued)
settle(3)
assert "deleted too" not in asked[0][1]
assert app.open_windows() == [plot]
print("a glued sheet keeps the diagrams of its group ok")

assert not errors, errors
root.destroy()
print("ALL OK")
