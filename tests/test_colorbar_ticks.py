"""Headless test (1.10.1): a colour bar begins and ends on a major tick,
a logarithmic one keeps every decade and its minor ticks whatever range is
typed in, the label of a bar is coloured from the `Colour bar` window and
from `Curve properties`, and a big colour surface is found under the
pointer by the box of its cells (fast) - and still only inside it.
"""
import math, os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
import numpy as np
import pandas as pd
import aplot
from matplotlib.backend_bases import MouseEvent

aplot.messagebox.showinfo = lambda *a, **k: None
aplot.messagebox.showwarning = lambda *a, **k: None
aplot.messagebox.showerror = lambda *a, **k: None
aplot.messagebox.askyesno = lambda *a, **k: True
aplot.messagebox.askyesnocancel = lambda *a, **k: False

root = tk.Tk()
root.withdraw()
app = aplot.App(root, check_updates=False)


def settle(times=4, pause=0.03):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


def near(a, b, tol=1e-6):
    return all(math.isclose(p, q, rel_tol=tol, abs_tol=tol)
               for p, q in zip(a, b))


def bar_ticks(plot, column="y"):
    plot.canvas.draw()
    bar = plot.hist2d_bars[column]
    low, high = bar.norm.vmin, bar.norm.vmax
    axis = bar.long_axis
    slack = 1e-9 * max(abs(low), abs(high)) + 1e-300
    inside = lambda values: [float(v) for v in values
                             if low - slack - 1e-9 * abs(low) <= v
                             <= high + slack]
    return (low, high, inside(axis.get_majorticklocs()),
            inside(axis.get_minorticklocs()))


# a 200 x 200 grid, Z from a little below 0 to a little above 20000 (as a
# measured trace with its noise)
xs, ys = np.linspace(350.0, 650.0, 200), np.linspace(-4.0, 5.0, 200)
gx, gy = np.meshgrid(xs, ys, indexing="ij")
zs = 20254.2 * np.exp(-((gx - 500) / 40) ** 2 - (gy / 0.5) ** 2) - 65.0
grid = pd.DataFrame({"x": gx.ravel(), "y": gy.ravel(), "z": zs.ravel()})

# -- 1. the automatic ends lie on the major ticks of the bar -------------------
app.table.set_dataframe(grid, check_all=True)
settle(2)
plot = app.open_plot("pcolor")
settle(6)
low, high, major, _minor = bar_ticks(plot)
assert near((low, high), (-5000.0, 25000.0)), (low, high)
assert near((major[0], major[-1]), (low, high)), major
assert near(np.diff(major), [5000.0] * (len(major) - 1)), major
assert "MultipleLocator(5000.0)" in plot.to_script()
# one end typed: the other one is still rounded out to a tick
plot.set_color_range("y", 0.0, None)
low, high, major, _minor = bar_ticks(plot)
assert near((low, high), (0.0, 25000.0)), (low, high)
assert near((major[0], major[-1]), (low, high)), major
# both typed: the range is taken as it is
plot.set_color_range("y", 0.0, 20000.0)
low, high, major, _minor = bar_ticks(plot)
assert near((low, high), (0.0, 20000.0)), (low, high)
print("the automatic ends of a linear bar are major ticks ok")

# -- 2. a logarithmic bar keeps its decades and its minor ticks ----------------
plot.set_color_range("y", None, None, True)
for typed in ((1e-5, 1.0), (1e-6, 1.0), (3e-5, 0.5)):
    plot.set_color_range("y", *typed, True)
    low, high, major, minor = bar_ticks(plot)
    decades = [10.0 ** k for k in range(math.ceil(math.log10(low) - 1e-9),
                                         math.floor(math.log10(high) + 1e-9) + 1)]
    assert near(major, decades), (typed, major)
    assert len(minor) >= 8 * (len(decades) - 1), (typed, len(minor))
script = plot.to_script()
assert "minorlocator = LogLocator" in script
compile(script, "exported", "exec")
print("a logarithmic bar keeps every decade and its minor ticks ok")

# -- 3. the colour of the label: the bar window and the curve dialog -----------
plot.set_color_range("y", None, None, False)
plot.set_bar_label("y", "SHG counts")
settle(2)
window = plot.edit_color_bar("y")
settle(2)
window.label_color.set_color("#ff0000", notify=True)
settle(2)
assert plot.bar_label_artist("y").get_color() == "#ff0000"
assert plot.surface_cfg["y"]["bar_label_color"] == "#ff0000"
assert plot.surface_cfg["y"]["vmin"] is None, "the range is left alone"
dialog = plot.open_series_dialog(plot.series["y"])
settle(2)
assert dialog.sf_bar_label_color.color == "#ff0000"
dialog.sf_bar_label_color.set_color("#0000ff", notify=True)
settle(2)
assert plot.bar_label_artist("y").get_color() == "#0000ff"
window.mirror()
assert window.label_color.color == "#0000ff", "the bar window follows"
assert "color='#0000ff'" in plot.to_script()
dialog.close()
window.close()
settle(2)
print("the label of the bar is coloured from both windows ok")

# -- 4. the surface is found under the pointer by the box of its cells ---------
plot.canvas.draw()
box = plot.ax.get_window_extent()
middle = MouseEvent("motion_notify_event", plot.canvas,
                    (box.x0 + box.x1) / 2, (box.y0 + box.y1) / 2)
start = time.perf_counter()
for _ in range(20):
    assert plot.series_at(middle) == "y"
assert time.perf_counter() - start < 0.5, "40000 cells: a box, not every cell"
outside = MouseEvent("motion_notify_event", plot.canvas, box.x0 - 30,
                     (box.y0 + box.y1) / 2)
assert plot.series_at(outside) is None
print("a big surface is found under the pointer at once ok")

print("ALL OK")
root.destroy()
