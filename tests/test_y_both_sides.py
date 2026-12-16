"""Headless test (1.9.5): the left Y scale on both sides of the plot area.

As the X column may tick `x_B` and `x_T`, a Y column may now tick `y_L`
and `y_R`: the curve is drawn against the left scale, and that scale is
drawn on the right side too - tick marks and numbers, the label stays on
the left.  A curve with only `y_R` ticked has a scale of its own, and the
right side is its own then.  `No frame` draws both lines, a double click
on the right numbers opens the left Y axis page, and the exported program,
the `.aplt` file and Undo keep it; sheets drawn together share it.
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


def right_numbers(window):
    ticks = window.ax.yaxis.get_major_ticks()
    return any(tick.label2.get_visible() for tick in ticks) and \
        any(tick.tick2line.get_visible() for tick in ticks)


x = np.linspace(0.0, 10.0, 21)
app.table.set_dataframe(pd.DataFrame({"X": x, "Y": x ** 2, "Z": 100 - x}),
                        check_all=True)
settle(6)
table = app.table

# -- 1. the check buttons: both, one, both again --------------------------------
assert table.column_axis("Y") == "L"
table.axis_check("Y", "R").invoke()
settle(2)
assert table.column_axis("Y") == "LR", table.column_axis("Y")
layout = table.plot_layout()
assert layout["y"]["Y"] == "left" and layout["y_both"] is True, layout
assert "Y" in table.plot_columns()
table.axis_check("Y", "L").invoke()                 # y_L off: the right scale
settle(2)
assert table.column_axis("Y") == "R"
assert table.plot_layout()["y_both"] is False
table.axis_check("Y", "R").invoke()                 # neither: not plotted
settle(2)
assert table.column_axis("Y") is None and "Y" not in table.plot_columns()
assert table.set_column_axis("Y", "LR") is True
assert table.column_axis("Y") == "LR"
print("the two y boxes of a column are switches of their own ok")

# -- 2. the diagram: the left scale on both sides --------------------------------
window = app.open_plot("line")
settle(8)
assert window.y_both and window.y_mirrored()
assert window.series_side("Y") == "left" if hasattr(window, "series_side") else True
assert window.ax2 is None or not window.right_axis_active()
assert right_numbers(window), "numbers on the right as well"
assert any(t.label1.get_visible() for t in window.ax.yaxis.get_major_ticks())
assert window.ax.yaxis.get_label_position() == "left"
assert set(window.used_sides()) >= {"left", "right"}
window.canvas.draw()
box = window.ax.get_window_extent()
assert window.edge_axis_at(box.x1, box.y0 + 20) == "y"
event = type("E", (), {"x": box.x1 + 25, "y": (box.y0 + box.y1) / 2})()
assert window._axis_hit(event) == "y", "the right numbers open the left page"
script = window.to_script()
assert "labelleft=True, labelright=True" in script, "labelright missing"
compile(script, "graph.py", "exec")
print("the left scale drawn on both sides ok")

# -- 3. a curve on the right scale has the right side for itself ----------------
table.set_column_axis("Z", "R")
app.update_plot()
settle(8)
window = app.open_windows()[-1]
assert window.right_axis_active()
assert not window.y_mirrored(), "the right side carries the right scale"
assert not any(t.label2.get_visible() for t in window.ax.yaxis.get_major_ticks())
assert window.ax2 is not None and \
    any(t.label2.get_visible() for t in window.ax2.yaxis.get_major_ticks())
table.set_column_axis("Z", "L")
app.update_plot()
settle(8)
window = app.open_windows()[-1]
assert window.y_mirrored() and right_numbers(window)
# both boxes of the Y column off again: the right side goes
table.set_column_axis("Y", "L")
app.update_plot()
settle(6)
window = app.open_windows()[-1]
assert not window.y_both and not window.y_mirrored()
assert not right_numbers(window)
table.set_column_axis("Y", "LR")
app.update_plot()
settle(6)
window = app.open_windows()[-1]
assert right_numbers(window)
print("a curve on the right scale takes the right side ok")

# -- 4. the file, Undo, sheets drawn together ------------------------------------
document = app.project_document()
assert document["plots"][0]["y_both"] is True
assert document["tabs"][0]["axes"]["Y"] == "LR"
app.load_document(document)
settle(8)
assert app.table.column_axis("Y") == "LR"
window = app.open_windows()[0]
assert window.y_both and right_numbers(window)
state = window.to_state()
state["y_both"] = False
window.apply_state(state)
settle(4)
assert not right_numbers(window)
state["y_both"] = True
window.apply_state(state)
settle(4)
assert right_numbers(window)
# an older file has no y_both: one side, as it was
state.pop("y_both")
window.y_both = False
window.apply_state(state)
settle(2)
assert not window.y_both
# a second sheet glued to the first shares it
app.add_tab("Data 2")
settle(4)
second = app.tables[-1]
second.set_dataframe(pd.DataFrame({"X": x + 0.5, "W": x}), check_all=True)
app.notebook.select(len(app.tables) - 1)
settle(4)
second.plot_with_previous_var.set(True)
app._plot_with_previous_changed()
settle(4)
merged = app.plot_layout(index=len(app.tables) - 1)
assert merged["y_both"] is True, merged
print("the file, Undo and sheets drawn together keep it ok")

assert not errors, errors
print("ALL OK")
