"""Headless test (1.9.2): every legend box stays in the plot area.

The boxes the program places itself are stacked from the chosen corner by
their real size, and a column that would leave the plot area goes on in a
new column beside it - so 48 curves give 48 boxes inside the plot area.
When curves are taken away (`Update` with fewer columns ticked) the boxes
still at their automatic places close up; a box moved by hand stays where
it was put, and a slot it covers is skipped.  A box lying wholly off the
page is brought back when the diagram is drawn.  The file keeps which box
is automatic (`legend_auto`); for an older file a box exactly on the old
stack counts as automatic.
"""
import json, os, sys, tempfile, time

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


def boxes(plot):
    renderer = plot._renderer()
    return {column: legend.get_window_extent(renderer)
            for column, legend in plot.legends.items()}


def plot_area(plot):
    a = plot.ax.transAxes.transform((0.0, 0.0))
    b = plot.ax.transAxes.transform((1.0, 1.0))
    return aplot.Bbox([[a[0], a[1]], [b[0], b[1]]])


def inside(box, area, slack=1.5):
    return (box.x0 >= area.x0 - slack and box.x1 <= area.x1 + slack
            and box.y0 >= area.y0 - slack and box.y1 <= area.y1 + slack)


def overlapping(found):
    items = list(found.values())
    for i, one in enumerate(items):
        for other in items[i + 1:]:
            width = min(one.x1, other.x1) - max(one.x0, other.x0)
            height = min(one.y1, other.y1) - max(one.y0, other.y0)
            if width > 1 and height > 1:
                return True
    return False


def words_overlap(plot):
    plot.canvas.draw()             # the words have their places once drawn
    renderer = plot._renderer()
    found = {}
    for column, legend in plot.legends.items():
        found[column] = aplot.Bbox.union(
            [one.get_window_extent(renderer) for one in legend.get_texts()])
    return overlapping(found)


x = np.linspace(1260.0, 1360.0, 200)
frame = pd.DataFrame({"X": x, **{f"Y{i}": np.sin(x / (5 + i)) + i
                                 for i in range(1, 49)}})
app.table.set_dataframe(frame, check_all=True)
settle(4)

# -- 1. 48 curves: every box on the page, in columns, no words on others -------
plot = app.open_plot("line")
settle(10)
assert len(plot.legends) == 48, len(plot.legends)
found, area = boxes(plot), plot_area(plot)
page = plot.fig.bbox
assert all(inside(box, page) for box in found.values()), "all on the page"
assert not words_overlap(plot)
assert len({round(box.x1) for box in found.values()}) > 1, "in columns"
first = found["Y1"]
corner = plot.ax.transAxes.transform((0.98, 0.98))
assert abs(first.x1 - corner[0]) < 2 and abs(first.y1 - corner[1]) < 2
assert all(plot.legend_is_auto(state) for state in plot.legend_state.values())
# a smaller font: all 48 in the plot area
for state in plot.legend_state.values():
    state["size"] = 8
plot.refresh_legend()
found, area = boxes(plot), plot_area(plot)
outside = [c for c, box in found.items() if not inside(box, area)]
assert not outside, outside
assert not words_overlap(plot)
print("48 boxes on the page - in the plot area when they fit - in columns ok")

# -- 2. fewer columns: the automatic boxes close up; a moved box stays ---------
table = app.table
moved_to = (0.35, 0.40)
state = plot.legend_state["Y5"]
plot._move_object("legend", "Y5", -400, -150)        # by hand, as the arrows do
moved = tuple(state["pos"])
assert not plot.legend_is_auto(state)
for i in range(1, 49):
    if i % 4 != 1:                                   # keep Y1, Y5, Y9 ... Y45
        table.set_plot_column(f"Y{i}", False)
app.update_plot()
settle(10)
plot = app.open_windows()[-1]
assert sorted(plot.legends, key=lambda c: int(c[1:])) == \
    [f"Y{i}" for i in range(1, 49, 4)], list(plot.legends)
assert tuple(plot.legend_state["Y5"]["pos"]) == moved, "the moved box stays"
found, area = boxes(plot), plot_area(plot)
autos = [c for c in plot.legends if c != "Y5"]
assert all(plot.legend_is_auto(plot.legend_state[c]) for c in autos)
assert len({round(found[c].x1) for c in autos}) == 1, "one column again"
ys = [found[c].y1 for c in autos]
assert ys == sorted(ys, reverse=True)
steps = np.diff(ys)
assert np.all(np.abs(steps + found["Y1"].height + aplot.LEGEND_GAP_PX) < 1.5), steps
assert not overlapping(found)
print("fewer curves: the boxes close up, the moved one stays ok")

# -- 3. a box in the way is skipped; a new curve finds a free slot -------------
second = plot.legend_state["Y9"]["pos"]
# Y5 is put by hand where the second box of the stack stood
plot.legend_state["Y5"]["pos"] = tuple(second)
plot.refresh_legend(relayout=True)
found = boxes(plot)
assert not plot.legend_is_auto(plot.legend_state["Y5"])
assert not overlapping(found), "the slot under the moved box is skipped"
table.set_plot_column("Y2", True)
app.update_plot()
settle(8)
plot = app.open_windows()[-1]
assert "Y2" in plot.legends and plot.legend_is_auto(plot.legend_state["Y2"])
assert not overlapping(boxes(plot))
print("a box in the way is skipped, a new curve finds a free slot ok")

# -- 4. a box off the page comes back; nothing moves without a reason ----------
plot.legend_state["Y13"]["pos"] = (0.98, -3.0)       # far below the page
plot.refresh_legend()
found = boxes(plot)
assert found["Y13"].overlaps(plot.fig.bbox), "brought back onto the page"
assert inside(found["Y13"], plot_area(plot))
assert plot.legend_is_auto(plot.legend_state["Y13"])
# a box beside the plot area, on the page, is the user's and stays there
plot.legend_state["Y17"]["pos"] = (1.25, 0.5)
plot.refresh_legend()
assert tuple(plot.legend_state["Y17"]["pos"]) == (1.25, 0.5)
before = {c: tuple(s["pos"]) for c, s in plot.legend_state.items()}
plot.refresh_legend()
assert before == {c: tuple(s["pos"]) for c, s in plot.legend_state.items()}
print("a box off the page comes back, one beside the plot stays ok")

# -- 5. the file; Undo; an older file; Reset positions; another corner ---------
document = plot.to_state()
flags = {entry["column"]: entry["legend_auto"] for entry in document["series"]}
assert flags["Y5"] is False and flags["Y17"] is False and flags["Y1"] is True
path = os.path.join(HOME, "legends.aplt")
assert app.save_project(path, quiet=True)
saved = {c: tuple(s["pos"]) for c, s in plot.legend_state.items()}
assert app.load_project(path)
settle(10)
plot = app.open_windows()[-1]
again = {c: tuple(s["pos"]) for c, s in plot.legend_state.items()}
assert all(np.allclose(again[c], saved[c]) for c in saved), "opened as saved"
assert not plot.legend_is_auto(plot.legend_state["Y5"])
# an older file: no legend_auto - a box on the old stack is automatic
old = plot.to_state()
x0, y0, _loc = aplot.LEGEND_ANCHORS["upper right"]
for index, entry in enumerate(old["series"]):
    entry.pop("legend_auto", None)
    if entry["column"] not in ("Y5", "Y17"):
        entry["legend_pos"] = [x0, y0 - (index + 30) * aplot.LEGEND_STACK_STEP]
        entry["legend_loc"] = "upper right"
plot.apply_state(old)
settle(6)
found, area = boxes(plot), plot_area(plot)
assert not plot.legend_is_auto(plot.legend_state["Y5"])
assert all(inside(found[c], area) for c in plot.legends
           if c not in ("Y5", "Y17")), "the old stack below the plot came back"
# Reset positions: every box stacked again
plot.reset_legend_positions()
assert all(plot.legend_is_auto(s) for s in plot.legend_state.values())
assert not overlapping(boxes(plot))
# another corner: from the lower left, upwards and to the right
plot.legend_loc = "lower left"
plot.reset_legend_positions()
found, area = boxes(plot), plot_area(plot)
first = found[next(iter(plot.legends))]
corner = plot.ax.transAxes.transform((0.02, 0.02))
assert abs(first.x0 - corner[0]) < 2 and abs(first.y0 - corner[1]) < 2
assert all(inside(box, area) for box in found.values())
print("the file, an older file, Reset positions, another corner ok")

assert not errors, errors
print("ALL OK")
