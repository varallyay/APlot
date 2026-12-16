"""Headless test (1.10.2): the opacity of a smooth colour surface.

With `Shading` set to `Smooth (colours blended)` (gouraud), a grid whose
cells are smaller than a point of the screen - a measured 512 x 512 SHG
d-scan trace - stayed solid however low `Opacity` was set; only the colour
bar grew paler.  The edges of the smooth triangles overlap and the opacity
piled up there.  Now:

* the surface on the screen has the opacity that is set, as flat cells do;
* the colour bar has it too;
* the saved PDF has it as well (the surface goes into it as a picture);
* the exported matplotlib program draws it the same way.
"""
import os, sys, tempfile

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

root = tk.Tk()
root.geometry("900x500+0+0")
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))


def settle(times=4):
    for _ in range(times):
        root.update()


# a dense grid of one value: every point of the surface has one colour
n = 300
grid = np.linspace(0.0, 1.0, n)
X, Y = np.meshgrid(grid, grid)
app.table.set_dataframe(pd.DataFrame({"x": X.ravel(), "y": Y.ravel(),
                                      "z": np.full(n * n, 0.5)}), check_all=True)
settle(4)
plot = app.open_plot("pcolor")
settle(10)
column = next(iter(plot.series))
plot.fig.patch.set_alpha(0.0)          # what lies under the surface: nothing
plot.ax.patch.set_alpha(0.0)


def opacity(shading, alpha):
    cfg = dict(plot.surface_cfg[column])
    cfg.update(shading=shading, alpha=alpha, cmap="viridis", vmin=0.0, vmax=1.0,
               colorbar=True)
    plot.surface_cfg[column] = cfg
    plot.refresh_series_visuals(column)
    plot.draw()
    settle(6)
    plot.canvas.draw()
    image = np.asarray(plot.canvas.buffer_rgba())
    mesh = plot.surface_artists[column][0]
    box = mesh.get_window_extent()
    h = image.shape[0]
    cx, cy = int((box.x0 + box.x1) / 2), int(h - (box.y0 + box.y1) / 2)
    return image[cy - 5:cy + 5, cx - 5:cx + 5, 3].mean() / 255.0, mesh


for alpha in (1.0, 0.5, 0.2):
    flat, _mesh = opacity("flat", alpha)
    smooth, mesh = opacity("smooth", alpha)
    assert abs(flat - alpha) < 0.02, ("flat cells", alpha, flat)
    assert abs(smooth - alpha) < 0.02, ("smooth cells", alpha, smooth)
    bar = plot.hist2d_bars.get(column)
    assert bar is not None and abs((bar.solids.get_alpha() or 1.0) - alpha) < 1e-9
print("a smooth surface and its colour bar take the opacity on the screen ok")

# the PDF: drawn opaque by matplotlib before, now a picture with the opacity
smooth, mesh = opacity("smooth", 0.2)
assert mesh.get_rasterized() and mesh.get_agg_filter() is not None
path = os.path.join(HOME, "surface.pdf")
plot.fig.savefig(path)
assert os.path.getsize(path) > 0
print("the PDF takes the surface as a picture ok")

# the exported program
code = plot.to_script()
assert "set_agg_filter" in code and "set_rasterized(True)" in code, "the program fades it too"
opacity("smooth", 1.0)
assert "set_agg_filter" not in plot.to_script(), "an opaque surface stays as it was"
assert mesh is not None
opaque = plot.surface_artists[column][0]
assert opaque.get_agg_filter() is None and not opaque.get_rasterized()
print("the exported program draws it the same way ok")

root.destroy()
print("ALL OK")
