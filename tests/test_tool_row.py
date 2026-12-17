"""Headless test (1.12.4): the first toolbar row of a diagram window.

* the row is Save | Zoom | Text, Draw, Arrow, Picture - matplotlib's own
  Home, Back, Forward, Pan and Subplots buttons are gone;
* the buttons are chips like the ones of the second row: the same plate,
  edge and height, 16-pixel icons, pressed in (blue) while on;
* the zoom rectangle is drawn in light grey, not white;
* Zoom and the text, drawing and arrow tools let go of each other, and
  Escape switches the zoom off;
* a right click on the paper has a `Zoom` menu: Zoom to rectangle, Pan,
  Previous view, Next view, Original view.
"""
import os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
from tkinter import ttk
import numpy as np
import pandas as pd
import aplot

for name in ("showinfo", "showwarning", "showerror"):
    setattr(aplot.messagebox, name, lambda *a, **k: None)

errors = []
root = tk.Tk()
root.report_callback_exception = lambda kind, value, tb: errors.append(value)
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))


def settle(times=4, pause=0.03):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


x = np.linspace(0.0, 4.0, 21)
app.table.set_dataframe(pd.DataFrame({"x": x, "a": np.sin(x)}), check_all=True)
settle(2)
plot = app.open_plot("line_symbol")
settle(10)

# -- 1. the row: Save | Zoom | Text, Draw, Arrow, Picture --------------------
toolbar = plot.toolbar
assert isinstance(toolbar, aplot.PlotToolbar)
assert not getattr(toolbar, "_buttons", {}), "no matplotlib buttons"
left = [w for w in toolbar.pack_slaves() if w.pack_info().get("side") == "left"]
kinds = ["sep" if isinstance(w, ttk.Separator) else w for w in left]
assert kinds == [plot.save_button, "sep", plot.zoom_rect_button, "sep",
                 plot.text_button, plot.shape_button, plot.arrow_button,
                 plot.picture_button], kinds
assert not hasattr(plot, "restyle_toolbar")
print("Save | Zoom | Text, Draw, Arrow, Picture, nothing else ok")

# -- 2. the same chips as the second row -------------------------------------
for chip in (plot.save_button, plot.zoom_rect_button, plot.text_button,
             plot.picture_button):
    assert chip.cget("bg") == aplot.CHIP_BG == plot.bold_button.cget("bg")
    assert chip.cget("highlightbackground") == aplot.CHIP_EDGE
    assert chip.winfo_reqheight() == plot.bold_button.winfo_reqheight(), \
        (chip.winfo_reqheight(), plot.bold_button.winfo_reqheight())
for shape in (plot.shape_button, plot.arrow_button):
    assert shape.cget("highlightbackground") == aplot.CHIP_EDGE
    assert shape.winfo_reqheight() == plot.bold_button.winfo_reqheight()
if aplot.ImageTk is not None:
    for icon in (plot._save_icon, plot._zoom_icon, plot._text_icon,
                 plot._picture_icon):
        assert icon.width() == aplot.CHIP_ICON == 16, icon.width()
print("chips of the same look and height, 16-pixel icons ok")

# -- 3. Save calls the clean save of the figure -------------------------------
saved = []
plot.toolbar.save_figure = lambda *a: saved.append(True)
plot.save_button.event_generate("<Button-1>")
settle(1)
assert saved == [True]
print("the Save chip saves the figure ok")

# -- 4. Zoom: on and off, pressed in, the other tools let go -------------------
assert plot.view_mode() == ""
plot.zoom_rect_button.event_generate("<Button-1>")
settle(2)
assert plot.view_mode() == "zoom" and plot.zoom_rect_button._active
assert plot.zoom_rect_button.cget("bg") == aplot.CHIP_ON_BG
assert "zoom in" in plot.hint_label.cget("text"), plot.hint_label.cget("text")
plot.text_button.event_generate("<Button-1>")
settle(2)
assert plot._pending_text and plot.view_mode() == "", "text tool lets go of zoom"
assert plot.text_button._active and not plot.zoom_rect_button._active
plot.toggle_zoom_rect()
settle(2)
assert plot.view_mode() == "zoom" and not plot._pending_text, "zoom lets go of text"
plot.arm_shape_drawing(armed=True)
settle(2)
assert plot.view_mode() == "" and plot.shape_button._active
plot.arm_shape_drawing(armed=False)
assert not plot.shape_button._active
plot.toggle_zoom_rect()
plot.cancel_tools()                                     # Escape
settle(2)
assert plot.view_mode() == "" and not plot.zoom_rect_button._active
print("Zoom goes on and off, pressed in, and lets the other tools go ok")

# -- 5. the rectangle of the zoom is light grey ---------------------------------
canvas = plot.canvas
toolbar.draw_rubberband(None, 20, 20, 120, 90)
item = canvas._rubberband_rect_black
assert item and canvas._tkcanvas.itemcget(item, "outline") == aplot.RUBBERBAND_COLOR
assert not canvas._rubberband_rect_white, "no white dashed line"
toolbar.remove_rubberband()
assert not canvas._tkcanvas.find_all() or item not in canvas._tkcanvas.find_all()
print("the zoom rectangle is light grey ok")

# -- 6. the Zoom menu of a right click on the paper -----------------------------
menus = []
real_popup = tk.Menu.tk_popup
tk.Menu.tk_popup = lambda self, *a, **k: menus.append(self)
try:
    plot.show_object_menu(3, 3, 10, 10)          # the corner of the paper
finally:
    tk.Menu.tk_popup = real_popup
menu = menus[-1]
labels = [menu.entrycget(i, "label") for i in range(menu.index("end") + 1)
          if menu.type(i) not in ("separator",)]
assert "Zoom" in labels, labels
zoom = plot._zoom_context_menu


def entries(m):
    return {m.entrycget(i, "label"): i for i in range(m.index("end") + 1)
            if m.type(i) != "separator"}


found = entries(zoom)
assert list(found) == ["Zoom to rectangle", "Pan (drag the curves)",
                       "Previous view", "Next view", "Original view"], list(found)
assert zoom.entrycget(found["Previous view"], "state") == "disabled"
assert zoom.entrycget(found["Next view"], "state") == "disabled"
zoom.invoke(found["Zoom to rectangle"])
assert plot.view_mode() == "zoom"
zoom.invoke(found["Pan (drag the curves)"])
assert plot.view_mode() == "pan"
plot.leave_view_modes()
assert plot.view_mode() == ""
# a view zoomed in by hand, the way the zoom tool keeps it
start = plot.ax.get_xlim()
toolbar.push_current()
plot.ax.set_xlim(1.0, 2.0)
toolbar.push_current()
assert plot.view_steps() == (True, False)
zoom = plot.zoom_menu(root)
found = entries(zoom)
assert zoom.entrycget(found["Previous view"], "state") == "normal"
zoom.invoke(found["Previous view"])
settle(2)
assert np.allclose(plot.ax.get_xlim(), start), plot.ax.get_xlim()
assert plot.view_steps()[1], "Next view is there now"
plot.view_next()
settle(2)
assert np.allclose(plot.ax.get_xlim(), (1.0, 2.0)), plot.ax.get_xlim()
plot.view_original()
settle(2)
assert np.allclose(plot.ax.get_xlim(), start), plot.ax.get_xlim()
print("right click on the paper: Zoom with rectangle, pan and the views ok")

assert not errors, errors
print("ALL OK")
