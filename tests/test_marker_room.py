"""Headless test (1.10.1): markers on the ends of the automatic range.

The automatic range is rounded out to the ticks around the points - and
when the first or the last point lies on a tick, the frame cut its marker
in half (in quarters in a corner).  Now the range takes in the markers as
they are drawn: such an end moves out to the next tick.  A curve without
markers keeps the range of its points, and a range typed in is left alone.
"""
import math, os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
import numpy as np
import pandas as pd
import aplot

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


def near(a, b, tol=1e-9):
    return all(math.isclose(p, q, rel_tol=tol, abs_tol=tol)
               for p, q in zip(a, b))


def cut(plot, column="y"):
    """How many pixels of the outermost markers the frame cuts away."""
    plot.canvas.draw()
    line = plot.series[column]
    ax = line.axes
    radius = ((line.get_markersize() + line.get_markeredgewidth()) / 2.0
              * plot.fig.dpi / 72.0)
    points = ax.transData.transform(np.column_stack(line.get_data()))
    box = ax.get_window_extent()
    return max(0.0, box.x0 - (points[:, 0] - radius).min(),
               (points[:, 0] + radius).max() - box.x1,
               box.y0 - (points[:, 1] - radius).min(),
               (points[:, 1] + radius).max() - box.y1)


def is_tick(plot, value, which):
    axis = plot.ax.xaxis if which == "x" else plot.ax.yaxis
    return any(math.isclose(value, tick, abs_tol=1e-9)
               for tick in axis.get_majorticklocs())


x = np.arange(0.0, 11.0)
app.table.set_dataframe(pd.DataFrame({"x": x, "y": x ** 2}), check_all=True)
settle(2)

# -- 1. markers on the ends: the range moves out to the next tick --------------
plot = app.open_plot("line_symbol")
settle(6)
assert cut(plot) <= 0.5, f"the frame cuts {cut(plot):.1f} px of a marker"
xlim, ylim = plot.ax.get_xlim(), plot.ax.get_ylim()
assert xlim[0] < 0.0 and xlim[1] > 10.0, xlim
assert ylim[0] < 0.0 and ylim[1] > 100.0, ylim
for low, high, which in ((*xlim, "x"), (*ylim, "y")):
    assert is_tick(plot, low, which) and is_tick(plot, high, which), \
        (which, low, high, "the ends are still ticks")
script = plot.to_script()
assert f"set_xlim({float(xlim[0])!r}" in script or str(xlim[0]) in script
print("markers on the ends: the range ends on the next tick ok")

# -- 2. no markers: the range of the points, as before -------------------------
plot = app.open_plot("line")
settle(6)
assert near(plot.ax.get_xlim(), (0.0, 10.0)), plot.ax.get_xlim()
assert near(plot.ax.get_ylim(), (0.0, 100.0)), plot.ax.get_ylim()
print("a line without markers keeps the range of its points ok")

# -- 3. points inside the ticks are not moved ----------------------------------
inside = pd.DataFrame({"x": np.linspace(0.5, 9.5, 10),
                       "y": np.linspace(3.0, 97.0, 10)})
app.table.set_dataframe(inside, check_all=True)
settle(2)
plot = app.open_plot("line_symbol")
settle(6)
assert near(plot.ax.get_xlim(), (0.0, 10.0)), plot.ax.get_xlim()
assert near(plot.ax.get_ylim(), (0.0, 100.0)), plot.ax.get_ylim()
assert cut(plot) <= 0.5
print("markers clear of the frame leave the range alone ok")

# -- 4. a range typed in is not touched ---------------------------------------
app.table.set_dataframe(pd.DataFrame({"x": x, "y": x ** 2}), check_all=True)
settle(2)
plot = app.open_plot("line_symbol")
settle(6)
plot.apply_axis("x", {**plot.axis_cfg["x"], "auto": False,
                      "min": 0.0, "max": 10.0})
settle(4)
plot._rescale()
settle(2)
assert near(plot.ax.get_xlim(), (0.0, 10.0)), plot.ax.get_xlim()
assert plot.ax.get_ylim()[1] > 100.0, "the automatic Y axis still grows"
print("a range typed in stays as it is ok")

# -- 5. a logarithmic axis: the next power ------------------------------------
powers = pd.DataFrame({"x": np.arange(1.0, 6.0),
                       "y": 10.0 ** np.arange(0.0, 5.0)})
app.table.set_dataframe(powers, check_all=True)
settle(2)
plot = app.open_plot("line_symbol")
settle(6)
plot.apply_axis("y", {**plot.axis_cfg["y"], "scale": "log10"})
settle(4)
ylim = plot.ax.get_ylim()
assert ylim[0] < 1.0 and ylim[1] > 1e4, ylim
assert cut(plot) <= 0.5, f"the frame cuts {cut(plot):.1f} px of a marker"
print("a logarithmic axis takes in the markers too ok")

print("ALL OK")
root.destroy()
