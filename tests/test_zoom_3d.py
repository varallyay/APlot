"""Headless test: the zoom to a region, the original view and the pan of the
toolbar show on a surface in space at once (1.13.2).

The axes in space take their X and Y ranges from the flat axes when the
diagram draws itself; the toolbar only drew the canvas again, so a zoom
showed after one more click on the paper, and the pan seemed to do nothing.
The windows are placed off the screen: nothing pops up over the desktop.
"""
import os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
import numpy as np
import pandas as pd
from matplotlib.backend_bases import MouseEvent
import aplot

for name in ("showinfo", "showwarning", "showerror"):
    setattr(aplot.messagebox, name, lambda *a, **k: None)
aplot.messagebox.askyesnocancel = lambda *a, **k: False

errors = []
root = tk.Tk()
root.geometry("+6000+6000")
root.report_callback_exception = lambda kind, value, tb: errors.append(value)
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))


def settle(times=4, pause=0.03):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


xs, ys = np.linspace(-3.0, 3.0, 13), np.linspace(-2.0, 2.0, 9)
gx, gy = np.meshgrid(xs, ys, indexing="ij")
app.table.set_dataframe(pd.DataFrame({
    "x": gx.ravel(), "y": gy.ravel(),
    "z": np.exp(-(gx.ravel() ** 2 + gy.ravel() ** 2) / 2.0)}), check_all=True)
settle(2)
plot = app.open_plot("surface3d")
plot.geometry("+6000+6000")
settle(8)
assert plot.ax3d is not None


def mouse(kind, fx, fy, button=1):
    box = plot.ax.bbox
    MouseEvent(kind, plot.canvas, box.x0 + fx * box.width,
               box.y0 + fy * box.height, button=button)._process()


def same():
    return (np.allclose(plot.ax3d.get_xlim(), plot.ax.get_xlim())
            and np.allclose(plot.ax3d.get_ylim(), plot.ax.get_ylim()))


start = plot.ax3d.get_xlim()
# the zoom to a region, chosen from the menu of a right click
plot.zoom_to_region()
mouse("button_release_event", 0.5, 0.5, button=3)   # that right click
mouse("button_press_event", 0.3, 0.3)
mouse("motion_notify_event", 0.6, 0.6)
mouse("button_release_event", 0.6, 0.6)
settle(3)
zoomed = plot.ax3d.get_xlim()
assert zoomed[1] - zoomed[0] < 0.6 * (start[1] - start[0]), (start, zoomed)
assert same(), "the surface follows the zoom without another click"
plot.view_original()
settle(3)
assert np.allclose(plot.ax3d.get_xlim(), start) and same()
print("the zoom to a region and the original view show at once ok")

plot.toggle_pan()
mouse("button_press_event", 0.5, 0.5)
mouse("motion_notify_event", 0.6, 0.5)
settle(2)
assert not np.allclose(plot.ax3d.get_xlim(), start) and same(), \
    "the surface follows the pan while it is dragged"
mouse("motion_notify_event", 0.7, 0.5)
mouse("button_release_event", 0.7, 0.5)
settle(3)
assert same()
plot.leave_view_modes()
print("the pan moves the surface ok")

assert not errors, errors
root.destroy()
print("ALL OK")
