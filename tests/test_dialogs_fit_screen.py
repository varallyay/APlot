"""Headless test (1.10.2): every property window fits a 1280 x 800 screen.

`Curve properties` of most plot styles, `Axes properties` and the settings
were taller than such a screen, and their buttons were out of reach below
its edge.  Now the buttons stay at the bottom of the window and what is
above them scrolls when the whole window would not fit:

* every window, of every plot style, is no taller than the usable screen,
  and its buttons are on it;
* a window that fits does not scroll (it looks as before);
* Tab to a field out of sight scrolls it into view, the wheel scrolls.

Run it at 1280x800 (runall.sh 1280x800); on a larger screen the windows
simply fit and the checks of scrolling are skipped.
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
aplot.messagebox.askyesno = lambda *a, **k: True

root = tk.Tk()
root.geometry("900x500+0+0")
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))


def settle(times=4):
    for _ in range(times):
        root.update()


left, top, right, bottom = aplot.usable_screen(root)


def fits(window, label):
    """The whole window and its buttons on the usable part of the screen."""
    settle(30)                       # it is looked at again after 250 ms
    room = bottom - top - aplot.title_bar(window)
    assert window.winfo_reqheight() <= room, (label, window.winfo_reqheight(), room)
    y0 = window.winfo_rooty()
    y1 = y0 + window.winfo_height()
    assert y0 >= top and y1 <= bottom, (label, y0, y1, top, bottom)
    edge = window.footer.winfo_rooty() + window.footer.winfo_height()
    assert window.footer.winfo_ismapped() and edge <= bottom, (label, edge, bottom)
    full = window.body.winfo_reqheight()
    others = window.winfo_reqheight() - int(float(window.scroller.canvas.cget("height")))
    if others + full <= room:
        assert not window.scroller.scrolls(), (label, "fits: no scrolling")
    else:
        assert window.scroller.scrolls() and window.scroller.bar.winfo_ismapped(), label
    return window.scroller.scrolls()


grid = np.linspace(0.0, 4.0, 6)
X, Y = np.meshgrid(grid, grid)
app.table.set_dataframe(pd.DataFrame({"x": X.ravel(), "y": Y.ravel(),
                                      "z": (X * Y).ravel(),
                                      "w": (X + Y).ravel()}), check_all=True)
settle(4)

scrolled = []
for code in [one[1] for one in aplot.PLOT_STYLES]:
    window = app.open_plot(code)
    settle(10)
    dialog = window.open_series_dialog(window.series[next(iter(window.series))])
    if fits(dialog, f"{code}: Curve properties"):
        scrolled.append(dialog)
    else:
        dialog.close()
    if code == "line_symbol":
        axes = window.open_axes_dialog("x")
        fits(axes, "Axes properties")
        axes.close()
print("Curve properties of every plot style and Axes properties fit the screen ok")

settings = app.open_settings()
fits(settings, "settings")
settings.close()
settle(4)
print("the settings fit the screen ok")

if scrolled:
    dialog = scrolled[0]
    dialog.lift()
    dialog.focus_force()
    settle(6)
    canvas = dialog.scroller.canvas
    canvas.yview_moveto(0.0)
    settle(4)
    # the last field of the window: Tab (focus) brings it into view
    fields = []
    stack = [dialog.body]
    while stack:
        widget = stack.pop()
        if widget.winfo_class() in ("TEntry", "TSpinbox", "TCombobox"):
            fields.append(widget)
        stack.extend(widget.winfo_children())
    fields = [one for one in fields if one.winfo_ismapped()]
    last = max(fields, key=lambda one: one.winfo_rooty())
    last.focus_force()
    settle(10)
    seen_top = canvas.winfo_rooty()
    seen_bottom = seen_top + canvas.winfo_height()
    assert seen_top <= last.winfo_rooty() and \
        last.winfo_rooty() + last.winfo_height() <= seen_bottom + 1, \
        (last.winfo_rooty(), seen_top, seen_bottom)
    print("a field reached with the keyboard is scrolled into view ok")
    # the wheel scrolls the window back up
    first = canvas.yview()[0]
    assert first > 0.0, canvas.yview()
    for _ in range(40):
        if root._windowingsystem == "x11":
            dialog.body.event_generate("<Button-4>")
        else:
            dialog.body.event_generate("<MouseWheel>", delta=120)
        settle(1)
    assert canvas.yview()[0] == 0.0, canvas.yview()
    print("the wheel scrolls the window ok")
else:
    print("(every window fits this screen: nothing to scroll)")

root.destroy()
print("ALL OK")
