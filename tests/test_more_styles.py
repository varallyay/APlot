"""Headless test (1.16.0): seven more plot styles.

* `Tricontour Lines` and `Filled Tricontours` join the points into
  triangles, a grid of points too, with the settings of the contours;
* `Streamplot` reads x, y, u, v: an even grid as it is, an uneven one and
  scattered points laid out on an even one; the colours are the speed;
* `3D Scatter` stands on the axes in space of the 3D Surface;
* `Box Plot` and `Violin Plot` draw every column as a sample, side by side
  over the names of the columns;
* `Error Bar (Median, upper, lower limits)` reads the values where a bar
  ends, not its lengths.

Every one of them has its section in the curve window, comes back from its
file and from Undo, and is drawn the same by the exported program.
"""
import os, subprocess, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
import numpy as np
import pandas as pd
import matplotlib
import aplot

for name in ("showinfo", "showwarning", "showerror"):
    setattr(aplot.messagebox, name, lambda *a, **k: None)
aplot.messagebox.askyesno = lambda *a, **k: True
aplot.messagebox.askyesnocancel = lambda *a, **k: False

errors = []
root = tk.Tk()
root.report_callback_exception = lambda kind, value, tb: errors.append(value)
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))

NEW = ("errorbar_limits", "boxplot", "violinplot", "tricontour",
       "tricontourf", "streamplot", "scatter3d")


def settle(times=3, pause=0.02):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


def run_script(plot):
    script = plot.to_script()
    space = {"__name__": "exported"}
    backend = matplotlib.get_backend()
    import matplotlib.pyplot as plt
    try:
        matplotlib.use("Agg", force=True)
        exec(compile(script.replace("plt.show()", ""), "diagram.py", "exec"),
             space)
        space["fig"].canvas.draw()
    finally:
        plt.close("all")
        matplotlib.use(backend, force=True)
    return script, space


def opened(frame, style):
    for window in app.open_windows():
        window.destroy()
    app.table.set_dataframe(frame, check_all=True)
    settle(2)
    plot = app.open_plot(style)
    settle()
    assert plot is not None and plot.plot_style == style
    return plot


def reopened(plot):
    """The same diagram, written to a document and read again."""
    document = app.plot_document(plot)
    app.apply_plot_document(document)
    settle()
    return app.open_windows()[-1]


def shown_boxes(dialog):
    return [name for name in dialog.SECTIONS[dialog.style_code()]
            if getattr(dialog, name).winfo_manager()]


rng = np.random.default_rng(4)
gx, gy = [one.ravel() for one in np.meshgrid(
    np.linspace(-3, 3, 19), np.linspace(-2, 2, 15), indexing="ij")]
hill = lambda x, y: 10.0 * np.exp(-(x ** 2 + y ** 2) / 2.0)
grid = pd.DataFrame({"x": gx, "y": gy, "height": hill(gx, gy)})
px, py = rng.uniform(-3, 3, 80), rng.uniform(-2, 2, 80)
cloud = pd.DataFrame({"x": px, "y": py, "height": hill(px, py)})
flow = pd.DataFrame({"x": gx, "y": gy, "u": np.ones(len(gx)), "v": 0 * gx})
sample = pd.DataFrame({"control": rng.normal(5, 1, 40),
                       "drug A": np.r_[rng.normal(7, 1, 39), 30.0],
                       "drug B": np.r_[rng.normal(6, 1, 25), [np.nan] * 15]})

# -- 1. the tables know the styles ---------------------------------------------
codes = [code for _label, code, _text in aplot.PLOT_STYLES]
for code in NEW:
    assert code in codes and code in aplot.PLOT_ICON_PAINTERS, code
    assert aplot.plot_style_hint(code) is not None, code
    assert code in aplot.SeriesStyleDialog.SECTIONS, code
    assert aplot.plot_style_icon(code) is not None, code
assert len(codes) == len(set(codes)) == 24
print("the styles, their icons, hints and sections ok")

# the list of the Plot button: on a low screen its lines stand closer
heights, usable = [], aplot.usable_screen
for room in (2000, 600):
    aplot.usable_screen = lambda *_a, room=room: (0, 0, 1366, room)
    popup = aplot.IconListPopup(root, [
        (label, aplot.plot_style_icon(code), None)
        for label, code, _text in aplot.PLOT_STYLES], None)
    root.update_idletasks()
    heights.append(popup.window.winfo_reqheight())
    popup.close()
aplot.usable_screen = usable
assert heights[1] <= heights[0] - 4 * len(codes), heights
print("the list of the styles is lower on a low screen ok")

# -- 2. tricontours: triangles even over a grid ----------------------------------
for style, call in (("tricontour", ".tricontour("),
                    ("tricontourf", ".tricontourf(")):
    for frame in (grid, cloud):
        plot = opened(frame, style)
        plan = plot.surface_plan("y")
        assert plan["grid"] is None and len(plan["levels"]) >= 8
        assert plot.surface_artists["y"] and "y" in plot.hist2d_bars
        assert plot.frame_cfg["style"] == aplot.FLAT_SURFACE_FRAME
        assert np.allclose(plot.ax.get_xlim(), (-3, 3))
        script, space = run_script(plot)
        assert call in script and "pcolormesh" not in script
dialog = plot.open_series_dialog(plot.series["y"])
settle()
assert shown_boxes(dialog) == ["surface_box", "contour_box"]
assert dialog.sf_triangles_check.winfo_manager()
before = len(plot.surface_artists["y"])
dialog.sf_edges_var.set(True)
dialog.sf_outline_var.set(True)
dialog.sf_levels_var.set("5")
dialog.sf_cmap_var.set("Plasma")
dialog._apply()
settle()
assert plot.surface_plan("y")["cmap"] == "plasma"
assert len(plot.surface_artists["y"]) == before + 2, "the lines and the net"
script, space = run_script(plot)
assert "Triangulation(" in script and ".add_collection(net_" in script
dialog.plot_style_var.set(aplot.name_of(aplot.PLOT_STYLES, "contourf", ""))
dialog._on_style_changed()
settle()
assert not dialog.sf_triangles_check.winfo_manager()
dialog.close()
print("tricontours over a grid and over scattered points ok")

# -- 3. a streamplot: x, y, u, v --------------------------------------------------
plot = opened(flow, "streamplot")
assert list(plot.series) == ["y"], "x, y, u, v is one curve"
assert plot.surface_z_column("y") == "u" and plot.stream_v_column("y") == "v"
assert plot.stream_field("y")["mode"] == "grid"
assert np.allclose(plot.surface_points("y")[2], 1.0), "the speed"
patches = len(plot.ax.patches)
assert patches > 5, "the arrows"
plot.refresh_series_visuals("y")
assert len(plot.ax.patches) == patches, "the old arrows went away"
lines = plot.surface_artists["y"][0]
assert type(lines).__name__ == "LineCollection"
assert all(np.ptp(one[:, 1]) < 1e-9 for one in lines.get_segments()), "level"
# turned round: what ran across runs up
plot.surface_cfg["y"]["swap"] = True
plot.refresh_series_visuals("y")
assert all(np.ptp(one[:, 0]) < 1e-9
           for one in plot.surface_artists["y"][0].get_segments())
run_script(plot)
plot.surface_cfg["y"]["swap"] = False
plot.refresh_series_visuals("y")
dialog = plot.open_series_dialog(plot.series["y"])
settle()
assert shown_boxes(dialog) == ["surface_box", "stream_box"]
assert "speed" in dialog.surface_box.cget("text")
dialog.sf_st_density_var.set("0.5")
dialog.sf_st_width_var.set("2")
dialog.sf_st_onecolor_var.set(True)
dialog.sf_st_color.set_color("#aa2200")
dialog.sf_st_vary_var.set(True)
dialog.sf_alpha_var.set("0.6")
dialog._apply()
settle()
assert 0 < len(plot.ax.patches) < patches, "fewer lines"
assert "y" not in plot.hist2d_bars, "one colour needs no colour bar"
plot = reopened(plot)
assert plot.surface_cfg["y"]["st_color"] == "#aa2200"
script, space = run_script(plot)
assert "density=0.5" in script and "color='#aa2200'" in script
assert len(space["ax"].patches) == len(plot.ax.patches)
# scattered points, and a grid of uneven steps
spin = pd.DataFrame({"x": px, "y": py, "u": -py, "v": px})
plot = opened(spin, "streamplot")
assert plot.stream_field("y")["mode"] == "scattered"
run_script(plot)
ux, uy = [one.ravel() for one in np.meshgrid(
    np.array([0, 1, 2, 4, 8, 9.0]), np.array([0, 1, 3, 4.0]), indexing="ij")]
plot = opened(pd.DataFrame({"x": ux, "y": uy, "u": ux, "v": uy}), "streamplot")
field = plot.stream_field("y")
assert field["mode"] == "uneven" and field["u"].shape == (5, 10)
assert np.allclose(field["u"], np.tile(field["x"], (5, 1)))
assert np.allclose(field["v"].T, np.tile(field["y"], (10, 1)))
script, space = run_script(plot)
assert np.allclose(space["gu_s1"], field["u"])
assert np.allclose(space["gv_s1"], field["v"])
plot.set_color_range("y", 1.0, None, log=True)
run_script(plot)
print("streamlines of a grid, an uneven grid and scattered points ok")

# -- 4. points in space --------------------------------------------------------------
plot = opened(cloud, "scatter3d")
assert plot.is_3d() and plot.frame_cfg["style"] == aplot.SURFACE3D_FRAME
main = plot.surface_artists["y"][0]
assert type(main).__name__ == "Path3DCollection" and main.axes is plot.ax3d
assert len(main._offsets3d[0]) == 80 and "y" not in plot.hist2d_bars
low, high = plot.z_limits()
assert low <= cloud["height"].min() and high >= cloud["height"].max()
dialog = plot.open_series_dialog(plot.series["y"])
settle()
box = dialog.surface3d_box
assert shown_boxes(dialog) == ["surface_box", "surface3d_box"]
assert "scatter" in box.cget("text")
shown = lambda rows: [bool(box.grid_slaves(row=row)) for row in rows]
assert all(shown(dialog.POINT3D_ROWS))
assert not any(shown(dialog.PAINT3D_ROWS + dialog.WIRE3D_ROWS))
dialog.sf_pt_size_var.set("9")
dialog.sf_pt_marker_var.set("Diamond")
dialog.sf_bar_var.set(True)
dialog.v3_azim_var.set("20")
dialog._apply()
settle()
assert "y" in plot.hist2d_bars and plot.view3d["azim"] == 20.0
assert np.allclose(plot.surface_artists["y"][0].get_sizes(), 81.0)
plot = reopened(plot)
assert plot.is_3d() and plot.surface_cfg["y"]["pt_marker"] == "D"
script, space = run_script(plot)
assert "ax3d.scatter(" in script and "marker='D'" in script
for marker in ("+", "x", ".", "*"):
    for one in (True, False):
        plot.surface_cfg["y"].update(pt_marker=marker, pt_onecolor=one)
        plot.refresh_series_visuals("y")
        run_script(plot)
# a range smaller than the data leaves the points outside it away
plot.apply_axis("z", {**plot.axis_cfg["z"], "auto": False, "min": 5.0,
                      "max": 10.0})
plot.draw()
settle()
inside = int((cloud["height"] >= 5.0).sum())
assert len(plot.surface_artists["y"][0]._offsets3d[0]) == inside
plot.apply_axis("z", {**plot.axis_cfg["z"], "auto": False, "min": 50.0,
                      "max": 60.0})
plot.draw()                                      # nothing is left: no crash
settle()
plot.apply_axis("z", {**plot.axis_cfg["z"], "auto": True, "scale": "log"})
plot.draw()
settle()
run_script(plot)
plot = opened(pd.DataFrame({"x": [1.0], "y": [2.0], "z": [3.0]}), "scatter3d")
assert len(plot.surface_artists["y"]) == 1, "one point is a cloud already"
print("a cloud of points in space ok")

# -- 5. boxes and violins --------------------------------------------------------------
for style in ("boxplot", "violinplot"):
    plot = opened(sample, style)
    assert list(plot.series) == ["control", "drug A", "drug B"]
    ticks = [one.get_text() for one in plot.ax.get_xticklabels()]
    assert ticks == ["control", "drug A", "drug B"], ticks
    assert np.allclose(plot.ax.get_xlim(), (0.5, 3.5)), plot.ax.get_xlim()
    assert plot.ax.get_ylim()[1] >= 30.0
    assert plot.ax.get_xlabel() == "" and "vs" not in plot.ax.get_title()
    script, space = run_script(plot)
    assert f".{style}(" in script
    assert np.allclose(space["ax"].get_xlim(), (0.5, 3.5))
    dialog = plot.open_series_dialog(plot.series["drug A"])
    settle()
    assert shown_boxes(dialog) == ["sample_box"]
    assert bool(dialog.sample_box.grid_slaves(row=5)) == (style == "boxplot")
    assert bool(dialog.sample_box.grid_slaves(row=9)) == (style != "boxplot")
    dialog.sm_color.set_color("#00aa55")
    dialog.sm_width_var.set("0.4")
    dialog.sm_mean_var.set(True)
    dialog.sm_quartiles_var.set(True)
    dialog.sm_outliers_var.set(False)
    dialog._apply()
    settle()
    top = plot.ax.get_ylim()[1]
    assert (top < 20.0) == (style == "boxplot"), "without its outlier"
    face = matplotlib.colors.to_hex(
        np.ravel(plot.sample_parts["drug A"][0].get_facecolor())[:3])
    assert face == "#00aa55"
    dialog.close()
    plot = reopened(plot)
    assert plot.sample_cfg["drug A"]["width"] == 0.4
    assert [one.get_text() for one in plot.ax.get_xticklabels()] == ticks
    run_script(plot)

# the median of the box is the median of the column
plot = opened(sample, "boxplot")
stats = plot.sample_parts["control"]
medians = [one for one in stats if len(one.get_xdata()) == 2
           and np.allclose(one.get_ydata(), sample["control"].median())] \
    if all(hasattr(one, "get_xdata") for one in stats) else \
    [one for one in stats[1:] if np.allclose(one.get_ydata(),
                                             sample["control"].median())]
assert medians, "a line at the median"
# whiskers over everything: no outlier is left
plot.sample_cfg["drug A"]["whiskers"] = "range"
plot.refresh_series_visuals("drug A")
assert max(np.max(one.get_ydata()) for one in plot.sample_parts["drug A"][1:]
           if len(one.get_ydata())) == 30.0
# a column renamed, taken away and given another style
plot.rename_series("drug A", "drug X")
settle()
assert [one.get_text() for one in plot.ax.get_xticklabels()][1] == "drug X"
plot.update_data(sample[["control", "drug B"]])
settle()
assert plot.sample_places == {"control": 1.0, "drug B": 2.0}
assert np.allclose(plot.ax.get_xlim(), (0.5, 2.5))
dialog = plot.open_series_dialog(plot.series["control"])
settle()
for style in codes:                     # from every style to every next one
    dialog.plot_style_var.set(aplot.name_of(aplot.PLOT_STYLES, style, ""))
    dialog._on_style_changed()
    settle(1)
    assert plot.series_style["control"] == style
    plot.to_script()
assert "control" not in plot.sample_parts, "the box is gone with its style"
assert plot.sample_places == {"drug B": 1.0}, "the other one closed up"
for name in list(plot.series):
    dialog = plot.open_series_dialog(plot.series[name])
    dialog.plot_style_var.set("Line")
    dialog._on_style_changed()
settle()
plot.draw()
assert plot.ax.get_xlabel() == "control", plot.ax.get_xlabel()
assert "drug B" not in [one.get_text() for one in plot.ax.get_xticklabels()]
# the right hand scale
plot = opened(sample, "boxplot")
for name in plot.series:
    plot.move_series(name, "right")
settle()
assert np.allclose(plot.ax.get_xlim(), (0.5, 3.5)), plot.ax.get_xlim()
run_script(plot)
# odd samples: one value, all the same
odd = pd.DataFrame({"one": [3.0, np.nan, np.nan], "same": [2.0, 2.0, 2.0],
                    "two": [1.0, 2.0, np.nan]})
for style in ("boxplot", "violinplot"):
    plot = opened(odd, style)
    assert len(plot.sample_parts) == 3, plot.sample_parts
    run_script(plot)
print("boxes and violins: names, range, settings, styles, odd samples ok")

# -- 6. an error bar between two limits ------------------------------------------------
frame = pd.DataFrame({"t": [1.0, 2, 3, 4], "med": [-4.0, 5, 6, 3],
                      "max": [-3.0, 5.5, 6.0, np.nan],
                      "min": [-6.0, 4.0, 5.5, np.nan],
                      "med2": [1.0, 2, 3, 4], "max2": [2.0, 3, 4, 5],
                      "min2": [0.0, 1, 2, 3]})
plot = opened(frame, "errorbar_limits")
assert list(plot.series) == ["med", "med2"]
bars = plot.errorbar_containers["med"].lines[2][0].get_segments()
ends = [tuple(sorted(one[:, 1])) for one in bars if len(one)
        and np.isfinite(one).all()]
assert ends == [(-6.0, -3.0), (4.0, 5.5), (5.5, 6.0)], ends
script, space = run_script(plot)
drawn = space["curves"]["med"].lines[2][0].get_segments()
assert [tuple(sorted(one[:, 1])) for one in drawn if len(one)
        and np.isfinite(one).all()] == ends
# the two columns in the other order mean the same
lengths = plot.limit_lengths([5.0, 5.0], [4.0, 6.0], [7.0, np.nan])
assert np.allclose(lengths, [[1.0, 0.0], [2.0, 1.0]]), lengths
dialog = plot.open_series_dialog(plot.series["med"])
settle()
assert shown_boxes(dialog) == ["marker_box", "line_box", "error_box"]
dialog.close()
print("an error bar between two limits ok")

# -- 7. Undo, a palette, and a graph made by a program ------------------------------------
for frame, style in ((sample, "boxplot"), (flow, "streamplot"),
                     (cloud, "scatter3d"), (cloud, "tricontour")):
    plot = opened(frame, style)
    name = list(plot.series)[0]
    dialog = plot.open_series_dialog(plot.series[name])
    settle()
    was = plot.to_state()["series"][0]
    holder = "sample_cfg" if style == "boxplot" else "surface_cfg"
    if style == "boxplot":
        dialog.sm_width_var.set("0.25")
    else:
        dialog.sf_alpha_var.set("0.25")
    settle()
    changed = plot.to_state()["series"][0]
    assert 0.25 in changed[holder].values(), (style, changed[holder])
    assert app.undo_step()
    settle()
    now = plot.to_state()["series"][0]
    key = "width" if style == "boxplot" else "alpha"
    assert now[holder][key] == was[holder][key], style
    plot.apply_color_palette(aplot.COLOR_PALETTES[1][0])
    settle(1)

# (a program of its own: `Graph` cannot start beside an open APlot)
PROGRAM = """
import os, sys
sys.path.insert(0, sys.argv[1])
import numpy as np, pandas as pd, aplot
x, y = [one.ravel() for one in np.meshgrid(np.arange(6.0), np.arange(5.0))]
table = pd.DataFrame({"x": x, "y": y, "u": y - 2.0, "v": 2.5 - x})
graph = aplot.Graph(table, style="streamplot")
assert graph.drawn_columns() == ["y", "u", "v"], graph.drawn_columns()
graph.diagram().surface("y", cmap="plasma", color="#112233")
graph.export(os.path.join(sys.argv[2], "streamplot.png"))
assert graph.diagram().state["series"][0]["surface_cfg"]["st_onecolor"]
for style in ("violinplot", "scatter3d", "tricontourf"):
    aplot.Graph(table, style=style).export(
        os.path.join(sys.argv[2], style + ".png"))
"""
done = subprocess.run([sys.executable, "-c", PROGRAM,
                       os.path.dirname(os.path.abspath(aplot.__file__)), HOME],
                      capture_output=True, text=True, timeout=120)
assert done.returncode == 0, done.stderr
for style in ("streamplot", "violinplot", "scatter3d", "tricontourf"):
    assert os.path.getsize(os.path.join(HOME, style + ".png")) > 2000, style
print("Undo, a palette and graphs made by a program ok")

assert not errors, errors
print("ALL OK")
