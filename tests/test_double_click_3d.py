"""Real-input test (1.11.0): one double click opens the label window of an
axis of a graph in space - the x, y and z label alike.

Each drawing set the labels of the axes in space with set_xlabel /
set_ylabel, which also moved the label to the middle of a flat axis
(x or y = 0.5) until the drawing was painted: the second click of a double
click then found nothing under it, and a third click started the editor in
place - "many fast clicks" were needed (the z label, set with set_zlabel,
had no such trouble).  Also: when the hand moves a few pixels between the
two clicks Tk counts two single clicks; APlot counts them as one double.

Run:  xvfb-run -a python3 tests/test_double_click_3d.py
"""
import os, sys, tempfile, time, subprocess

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

aplot.messagebox.showinfo = lambda *a, **k: None
aplot.messagebox.showwarning = lambda *a, **k: None

root = tk.Tk()
root.geometry("300x200+40+40")
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))
keys = Keys(root)
if not keys.real:
    print("SKIP: needs real input (xdotool and a window manager)")
    keys.close()
    sys.exit(0)

xs, ys = np.linspace(-3.0, 3.0, 25), np.linspace(-2.0, 2.0, 17)
gx, gy = np.meshgrid(xs, ys, indexing="ij")
zs = 10.0 * np.exp(-(gx.ravel() ** 2 + gy.ravel() ** 2) / 2.0)
app.table.set_dataframe(pd.DataFrame({"x": gx.ravel(), "y": gy.ravel(),
                                      "height": zs}), check_all=True)
keys.settle(4)
plot = app.open_plot("surface3d")
keys.settle(14)
assert plot.is_3d()
for name, text in (("x", "Position x\n[μm]"), ("y", "Position y [μm]"),
                   ("z", "Height")):
    cfg = dict(plot.axis_cfg[name])
    cfg["label"] = text
    plot.apply_axis(name, cfg)
keys.settle(6)
widget = plot.canvas.get_tk_widget()
plot.geometry(f"{root.winfo_screenwidth() - 10}x{root.winfo_screenheight() - 40}+0+0")
keys.settle(20)
plot.zoom_to_fit()                       # the whole page in the window
keys.settle(20)


def close_windows():
    for window in list(plot._dialogs.values()):
        try:
            window.destroy()
        except tk.TclError:
            pass
    plot._dialogs.clear()
    if plot.is_editing_inline():
        plot.cancel_inline_edit()
    plot.select_object(None, None)
    plot.draw()
    keys.settle(6)
    keys.activate(plot)
    keys.settle(4)


def label_spot(name):
    plot.fig.canvas.draw()
    box = plot.text_artist(name).get_window_extent(plot._renderer())
    x, y = 0.5 * (box.x0 + box.x1), 0.5 * (box.y0 + box.y1)
    return (widget.winfo_rootx() + int(round(x)),
            widget.winfo_rooty() + int(round(plot.fig.bbox.height - y)))


def on_screen(rx, ry):
    """The spot is in the part of the drawing that the window shows."""
    shown = (plot.winfo_rootx(), plot.winfo_rooty(),
             plot.winfo_rootx() + plot.winfo_width(),
             plot.winfo_rooty() + plot.winfo_height())
    return (shown[0] + 5 < rx < shown[2] - 5 and shown[1] + 5 < ry < shown[3] - 30
            and plot.winfo_containing(rx, ry) is widget)


def double_click(rx, ry, gap, shake=0):
    """Two presses `gap` ms apart; the hand moves `shake` px in between.
    The clicks run on their own, so that the window keeps working."""
    subprocess.run(["xdotool", "mousemove", str(rx), str(ry)])
    keys.settle(3)
    script = (f"xdotool mousedown 1; sleep 0.03; "
              f"xdotool mousemove {rx + shake} {ry}; xdotool mouseup 1; "
              f"sleep {gap / 1000}; xdotool click 1")
    hand = subprocess.Popen(["sh", "-c", script])
    while hand.poll() is None:
        root.update()
        time.sleep(0.005)
    keys.settle(16)


# -- 1. the label stays where it is drawn while a click is handled ---------
for name in ("x", "y", "z"):
    plot.fig.canvas.draw()
    before = plot.text_artist(name).get_window_extent(plot._renderer())
    plot.select_object("text", name)
    plot.draw()                          # what a click does (no painting yet)
    after = plot.text_artist(name).get_window_extent(plot._renderer())
    assert abs(after.y0 - before.y0) < 1 and abs(after.x0 - before.x0) < 1, \
        (name, before, after)
    plot.select_object(None, None)
print("the labels in space stay put until the drawing comes ok")

# -- 2. one real double click opens the label window -----------------------
for gap, shake in ((90, 0), (300, 0), (150, 3), (150, 6)):
    for name in ("x", "y", "z"):
        close_windows()
        spot = label_spot(name)
        assert on_screen(*spot), (name, spot, plot.winfo_geometry())
        double_click(*spot, gap=gap, shake=shake)
        assert f"label-{name}" in plot._dialogs, \
            (gap, shake, name, list(plot._dialogs), plot.selection)
        assert not plot.is_editing_inline(), (gap, shake, name)
print("one double click opens the x, y and z label windows ok")

# -- 3. two slow clicks are no double click: the label is written in place -
close_windows()
spot = label_spot("y")
double_click(*spot, gap=900)
assert "label-y" not in plot._dialogs, list(plot._dialogs)
assert plot.is_editing_inline(), "a second, slower click writes in place"
plot.cancel_inline_edit()
# ... and two quick clicks far apart are no double click either
close_windows()
double_click(*spot, gap=120, shake=40)
assert "label-y" not in plot._dialogs, list(plot._dialogs)
close_windows()
print("slow clicks and clicks far apart stay single ok")

keys.close()
print("ALL OK")
