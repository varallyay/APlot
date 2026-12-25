"""Headless test (1.15.0): `Origin` in `Frame and origin` - the axes cross
each other at chosen values.  `Automatic` leaves them on the edges;
`Custom` asks for two values (three for a surface in space).  The line, its
ticks, its numbers, its control points and the pointer follow the value
through a new range, a reversed and a logarithmic axis; a value outside the
range stands at the nearest end; a closed frame stays closed; the right Y
axis, Undo, the graph file and the exported program know it too.
"""
import math, os, subprocess, sys, tempfile, time

HOME = tempfile.mkdtemp()
# the font cache of matplotlib is kept: making it again takes seconds
os.environ.setdefault("MPLCONFIGDIR", os.path.expanduser("~/.matplotlib"))
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
import numpy as np
import pandas as pd
import aplot

warnings = []
aplot.messagebox.showinfo = lambda *a, **k: None
aplot.messagebox.showwarning = lambda *a, **k: warnings.append(a)
aplot.messagebox.showerror = lambda *a, **k: None
aplot.messagebox.askyesno = lambda *a, **k: True
aplot.messagebox.askyesnocancel = lambda *a, **k: False

root = tk.Tk()
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))


def settle(times=2):
    for _ in range(times):
        root.update()
        time.sleep(0.02)
        root.update()


def close(a, b, off=1e-6):
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=off)


def close_all():
    for window in app.open_windows():
        window.destroy()
    settle()


def limits(plot, which, low, high, **more):
    plot.apply_axis(which, {**plot.axis_cfg[which], "auto": False,
                            "min": low, "max": high, **more})


def origin(plot, **values):
    plot.apply_frame({**plot.frame_cfg, "origin": "custom", **values})
    plot.canvas.draw()


def pixel(plot, x, y, ax=None):
    return (ax or plot.ax).transData.transform((x, y))


def middle(box):
    return (box.x0 + box.x1) / 2.0, (box.y0 + box.y1) / 2.0


def drawn_at(spine):
    """Where a line of the frame is drawn, in pixels (its own middle; the
    window extent of matplotlib counts the ticks in)."""
    return spine.get_transform().transform(spine.get_path().vertices).mean(axis=0)


def tick_at(line):
    """The point of the axis one tick mark stands at, in pixels."""
    return line.get_transform().transform(line.get_xydata())[0]


def run_script(plot):
    """The exported program, run; the axes it made."""
    space = {"__name__": "exported"}
    source = plot.to_script().replace("plt.show()", "fig.canvas.draw()")
    import matplotlib.pyplot as plt
    plt.switch_backend("Agg")
    exec(compile(source, "exported.py", "exec"), space)
    plt.close("all")
    return space


app.table.set_dataframe(pd.DataFrame(
    {"x": [1.0, 2.0, 3.0, 4.0], "a": [1.4, 0.9, -0.7, 4.6],
     "b": [1.1, 1.3, -0.8, 1.1]}), check_all=True)
settle()
plot = app.open_plot("bar")
settle()
limits(plot, "x", 0.4, 4.6)
limits(plot, "y", -2.0, 6.0, step=2.0)

# -- 1. automatic: the edges, and nothing that can be typed -----------------
assert plot.frame_cfg["origin"] == "auto"
assert plot.origin_moves() == {} and plot.side_share("bottom") == 0.0
dialog = plot.open_axes_dialog("frame") or plot._dialogs["axes"]
settle()
page = dialog.frame_tab
assert list(page.origin_vars) == ["x", "y"], "two values on a flat diagram"
assert all(str(one.cget("state")) == "disabled"
           for one in page.origin_entries.values())

# -- 2. custom, from the dialog ---------------------------------------------
page.origin_var.set("Custom")
page._origin_chosen()
assert all(str(one.cget("state")) == "normal"
           for one in page.origin_entries.values())
assert [one.get() for one in page.origin_vars.values()] == ["0", "0"]
assert dialog.apply() is True
plot.canvas.draw()
assert plot.frame_cfg["origin"] == "custom" and plot.frame_cfg["origin_y"] == 0
line = plot.ax.spines["bottom"]
assert close(drawn_at(line)[1], pixel(plot, 0, 0)[1], 1.0), "the X line at Y = 0"
tick = plot.ax.xaxis.get_major_ticks()[0]
assert close(tick_at(tick.tick1line)[1], pixel(plot, 0, 0)[1], 1.0)
assert tick.label1.get_window_extent().y1 < pixel(plot, 0, 0)[1], "numbers below"
# X = 0 is outside 0.4 ... 4.6: the Y axis stays on the nearest end
assert plot.side_share("left") == 0.0 and not plot.side_moved("left")
page.origin_vars["y"].set("nonsense")
assert dialog.apply() is False and "Y axis" in str(warnings[-1])
page.origin_vars["y"].set("")               # empty: on the edge
assert dialog.apply() is True and plot.side_share("bottom") == 0.0
assert app.undo_step()
settle()
assert plot.frame_cfg["origin_y"] == 0 and plot.side_share("bottom") == 0.25
assert page.origin_vars["y"].get() == "0", "the open page follows Undo"
dialog.close()
print("the dialog, the line, its ticks and its numbers ok")

# -- 3. the pointer and the control points ----------------------------------
x, y = pixel(plot, 0.6, 0.0)
assert plot.frame_side_at(x, y) == "bottom" and plot.edge_axis_at(x, y) == "x"
assert plot.frame_side_at(x, plot.ax.get_window_extent().y0) is None
assert plot.axis_handle_positions("bottom") == [(0.0, 0.25), (1.0, 0.25)]
plot.canvas.draw()
tick = next(one for one in plot.ax.xaxis.get_major_ticks()
            if 0.4 <= one.get_loc() <= 4.6)
assert plot.numbers_at(*middle(tick.label1.get_window_extent())) == "x"

# -- 4. it follows the range: zoom, reversed, logarithmic -------------------
plot.ax.set_ylim(-1.0, 1.0)
plot.canvas.draw()
assert close(plot.side_share("bottom"), 0.5)
assert close(drawn_at(plot.ax.spines["bottom"])[1],
             pixel(plot, 0, 0)[1], 1.0)
plot.ax.set_ylim(2.0, 5.0)
assert plot.side_share("bottom") == 0.0, "below the range: the low end"
plot.ax.set_ylim(-5.0, -2.0)
assert plot.side_share("bottom") == 1.0, "above the range: the high end"
plot.ax.set_ylim(6.0, -2.0)
assert close(plot.side_share("bottom"), 0.75), "a reversed axis"
limits(plot, "y", 0.1, 1000.0, scale="log10")
origin(plot, origin_y=10.0)
assert close(plot.side_share("bottom"), 0.5), "a logarithmic axis"
origin(plot, origin_y=0.0)
assert plot.side_share("bottom") == 0.0, "zero has no place there"
limits(plot, "y", -2.0, 6.0, scale="linear", step=2.0)
print("the range, reversed and logarithmic axes ok")

# -- 5. a closed frame stays closed, the top X axis moves as well -----------
plot.apply_frame({**plot.frame_cfg, "style": "box", "origin_x": 2.5})
plot.canvas.draw()
box = plot.ax.get_window_extent()
for side, at in (("bottom", box.y0), ("left", box.x0)):
    edge = plot.ax.spines[aplot.EDGE_PREFIX + side]
    found = drawn_at(edge)[1 if side == "bottom" else 0]
    assert edge.get_visible() and close(found, at, 1.0), (side, found, at)
assert plot.frame_side_at(box.x0 + 40, box.y0) == "bottom"
space = run_script(plot)
assert space["ax"].spines["bottom"].get_position() == ("data", 0.0)
assert space["ax"].spines["left"].get_position() == ("data", 2.5)
plot.apply_frame({**plot.frame_cfg, "style": "none"})
assert not [one for one in plot.ax.spines if one.startswith(aplot.EDGE_PREFIX)]
plot.set_x_side("top")
assert plot.side_share("top") == 0.25 and plot.side_share("bottom") == 0.0
plot.set_x_side("bottom")
print("frames, the top X axis and the exported program ok")

# -- 6. saved and opened again; Automatic puts everything back --------------
path = os.path.join(HOME, "crossed.aplt")
assert app.save_project(path) == path
close_all()
assert app.load_project(path) is True
settle()
plot = app.open_windows()[0]
shares = plot.side_share("bottom"), plot.side_share("left")
assert close(shares[0], 0.25) and close(shares[1], 0.5), (
    shares, plot.frame_cfg, plot.ax.get_xlim(), plot.ax.get_ylim())
# the right Y axis: alone it is the one that moves and the one that is read
for name in list(plot.series):
    plot.move_series(name, "right")
plot.ax2.set_ylim(-1.0, 1.0)
plot.canvas.draw()
assert set(plot.origin_moves()) == {"bottom", "right"}
assert close(plot.side_share("bottom"), 0.5)
place = tick_at(plot.ax2.yaxis.get_major_ticks()[0].tick2line)
assert close(place[0], pixel(plot, 2.5, 0)[0], 1.0), "its ticks move with it"
run_script(plot)
plot.apply_frame({**plot.frame_cfg, "origin": "auto"})
assert plot.side_share("bottom") == 0.0 and plot.side_share("right") == 1.0
close_all()
print("the graph file and the right Y axis ok")

# -- 7. a surface in space: three values ------------------------------------
xs, ys = (one.ravel() for one in np.meshgrid(np.linspace(-3, 3, 9),
                                             np.linspace(-3, 3, 9)))
app.table.set_dataframe(pd.DataFrame(
    {"x": xs, "y": ys, "z": np.sin(xs) * np.cos(ys)}), check_all=True)
settle()
plot = app.open_plot(aplot.WIREFRAME3D)
settle()


def crossing(axes):
    """The point (1, -1, 0.5) and how far each of the axis lines is off."""
    from mpl_toolkits.mplot3d import proj3d
    here = np.array(proj3d.proj_transform(1.0, -1.0, 0.5, axes.get_proj())[:2])
    off = []
    for name in "xyz":
        first, second = np.asarray(
            getattr(axes, f"{name}axis").line.get_xydata(), float)
        along = (second - first) / np.hypot(*(second - first))
        dx, dy = here - first
        off.append(abs(dx * along[1] - dy * along[0]))
    return max(off)


plot.canvas.draw()
assert crossing(plot.ax3d) > 1e-3
plot.open_axes_dialog("frame")
page = plot._dialogs["axes"].frame_tab
assert list(page.origin_vars) == ["x", "y", "z"], "three values in space"
plot._dialogs["axes"].close()
origin(plot, origin_x=1.0, origin_y=-1.0, origin_z=0.5)
assert crossing(plot.ax3d) < 1e-6, crossing(plot.ax3d)
assert crossing(run_script(plot)["ax3d"]) < 1e-6
plot.apply_frame({**plot.frame_cfg, "origin": "auto"})
plot.canvas.draw()
assert crossing(plot.ax3d) > 1e-3
print("three axes in space through one point ok")

close_all()
root.destroy()
print("ALL OK")
