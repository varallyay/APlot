"""Headless test (1.13.0): the toolbar rows and the status line of a diagram window.

* the first row is Export image | Undo, Redo | Text, Draw, Arrow, Picture,
  Align, Lock - and `?` in its right corner; matplotlib's own buttons and
  the magnifier (Zoom) are gone;
* the buttons are chips like the ones of the second row: the same plate and
  edge, 16-pixel icons - Export image has a wider one;
* Undo and Redo are the steps of the whole program, grey while there is
  nothing to take back or to do again;
* the status line has the messages on the left (where the pointer is, what
  was copied...) and the zoom slider in the right corner; it has no hints
  any more, and the toolbar has no message area of its own;
* a right click on the paper has a `Zoom` menu: Zoom to the selected region,
  Pan, Previous view, Next view, Original view - and the zoom to a region is
  good for one rectangle: it goes off when the button is let go, after a
  click that chose no region, after REGION_ZOOM_SECONDS, or with Escape;
* the zoom rectangle is drawn in light grey, not white.
"""
import os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
from tkinter import ttk
import numpy as np
import pandas as pd
from matplotlib.backend_bases import MouseEvent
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
app.forget_undo()
settle(2)

# -- 1. the first row -------------------------------------------------------------
toolbar = plot.toolbar
assert isinstance(toolbar, aplot.PlotToolbar)
assert not getattr(toolbar, "_buttons", {}), "no matplotlib buttons"
left = [w for w in toolbar.pack_slaves() if w.pack_info().get("side") == "left"]
kinds = ["sep" if isinstance(w, ttk.Separator) else w for w in left]
assert kinds == [plot.export_button, "sep", plot.undo_button, plot.redo_button, "sep",
                 plot.text_button, plot.shape_button, plot.arrow_button,
                 plot.picture_button, "sep", plot.front_button,
                 plot.back_button, "sep", plot.align_menu_button,
                 plot.lock_button], kinds
right = [w for w in toolbar.pack_slaves() if w.pack_info().get("side") == "right"]
assert right == [plot.shortcuts_btn] and plot.shortcuts_btn.cget("text") == "?", right
for gone in ("zoom_rect_button", "save_button", "hint_label", "toggle_zoom_rect",
             "context_hint", "update_status_hint"):
    assert not hasattr(plot, gone), gone
assert plot.align_menu_button not in plot.format_toolbar.winfo_children()
assert plot.lock_button not in plot.format_toolbar.winfo_children()
print("Export | Undo, Redo | Text, Draw, Arrow, Picture, Align, Lock ... ? ok")

# -- 2. the same chips as the second row ---------------------------------------------
for chip in (plot.export_button, plot.undo_button, plot.redo_button,
             plot.text_button, plot.picture_button, plot.align_menu_button,
             plot.lock_button, plot.shortcuts_btn):
    assert chip.cget("bg") == aplot.CHIP_BG == plot.bold_button.cget("bg")
    assert chip.cget("highlightbackground") == aplot.CHIP_EDGE
for chip in (plot.undo_button, plot.redo_button, plot.text_button,
             plot.picture_button, plot.lock_button):
    assert chip.winfo_reqheight() == plot.bold_button.winfo_reqheight(), \
        (chip.winfo_reqheight(), plot.bold_button.winfo_reqheight())
for shape in (plot.shape_button, plot.arrow_button):
    assert shape.cget("highlightbackground") == aplot.CHIP_EDGE
    assert shape.winfo_reqheight() == plot.bold_button.winfo_reqheight()
if aplot.ImageTk is not None:
    for icon in (plot._text_icon, plot._picture_icon, plot._lock_icons[False],
                 plot._undo_icons[False][True], plot._undo_icons[True][False]):
        assert icon.width() == aplot.CHIP_ICON == 16, icon.width()
    assert (plot._export_icon.width(), plot._export_icon.height()) == aplot.EXPORT_ICON_SIZE
    assert plot.export_button.winfo_reqheight() >= plot.bold_button.winfo_reqheight()
print("chips of the same look, 16-pixel icons, a wider Export icon ok")

# -- 3. Export image calls the clean save of the figure ------------------------------
saved = []
plot.toolbar.save_figure = lambda *a: saved.append(True)
plot.export_button.event_generate("<Button-1>")
settle(1)
assert saved == [True]
print("the Export chip exports the figure ok")

# -- 4. Undo and Redo -------------------------------------------------------------
def buttons_follow(window):
    """The two buttons are grey exactly while there is nothing to do."""
    assert window.undo_button._enabled == app.undo.can_undo()
    assert window.redo_button._enabled == app.undo.can_redo()
    for chip, way in ((window.undo_button, False), (window.redo_button, True)):
        assert str(chip.cget("image")) == str(window._undo_icons[way][chip._enabled])


assert not plot.undo_button._enabled and not plot.redo_button._enabled
assert str(plot.undo_button.cget("image")) == str(plot._undo_icons[False][False]), "grey"
before = app.plot_document(plot)
plot.add_note((0.4, 0.4), text="taken back")
app.record_plot(plot, "the text", before)
settle(2)
assert plot.undo_button._enabled and not plot.redo_button._enabled
buttons_follow(plot)
plot.undo_button.event_generate("<Button-1>")
settle(4)
plot = app.open_windows()[0]
assert not any(st.get("text") == "taken back" for st in plot.note_state.values())
assert plot.redo_button._enabled
buttons_follow(plot)
plot.redo_button.event_generate("<Button-1>")
settle(4)
plot = app.open_windows()[0]
assert any(st.get("text") == "taken back" for st in plot.note_state.values())
assert not plot.redo_button._enabled
buttons_follow(plot)
print("Undo and Redo take the step back and do it again, grey when there is none ok")

# -- 5. the status line: the messages left, the zoom slider right --------------------
status = plot._status_bar
assert plot.zoom_slider.master is status and plot.message_label.master is status
assert plot.zoom_slider.pack_info()["side"] == "right"
assert plot.message_label.pack_info()["side"] == "left"
assert [w for w in status.pack_slaves()] == [plot.zoom_slider, plot.message_label]
assert plot.toolbar._message_label.winfo_manager() == "", "no message area on the toolbar"
plot.flash("Copied: the text box")
settle(1)
assert plot.message_label.cget("text") == "Copied: the text box"
plot.toolbar.set_message("x=1.25  y=0.5\n[0.75]")              # two lines: on one
settle(1)
assert plot.message_label.cget("text") == "x=1.25  y=0.5   [0.75]"
settle(2)
assert plot.zoom_slider.winfo_rootx() + plot.zoom_slider.winfo_width() \
    >= status.winfo_rootx() + status.winfo_width() - 12, "in the right corner"
print("messages at the bottom left, the zoom slider in the right corner ok")

# -- 6. the zoom rectangle is light grey ---------------------------------------------
toolbar = plot.toolbar
canvas = plot.canvas
toolbar.draw_rubberband(None, 20, 20, 120, 90)
item = canvas._rubberband_rect_black
assert item and canvas._tkcanvas.itemcget(item, "outline") == aplot.RUBBERBAND_COLOR
assert not canvas._rubberband_rect_white, "no white dashed line"
toolbar.remove_rubberband()
assert not canvas._tkcanvas.find_all() or item not in canvas._tkcanvas.find_all()
print("the zoom rectangle is light grey ok")

# -- 7. the Zoom menu of a right click on the paper -----------------------------------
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
assert list(found) == ["Zoom to the selected region", "Pan (drag the curves)",
                       "Previous view", "Next view", "Original view"], list(found)
assert zoom.type(found["Zoom to the selected region"]) == "command", "no tick: once"
assert zoom.entrycget(found["Previous view"], "state") == "disabled"
assert zoom.entrycget(found["Next view"], "state") == "disabled"
zoom.invoke(found["Pan (drag the curves)"])
assert plot.view_mode() == "pan"
plot.leave_view_modes()
assert plot.view_mode() == ""


def mouse(kind, fx, fy):
    """A press, a move or a release at a place given as a share of the axes."""
    box = plot.ax.bbox
    MouseEvent(kind, canvas, box.x0 + fx * box.width, box.y0 + fy * box.height,
               button=1)._process()


# one rectangle: the view zooms in, and the zoom is over
start = plot.ax.get_xlim()
zoom.invoke(found["Zoom to the selected region"])
assert plot.view_mode() == "zoom" and plot._region_zoom
assert "Drag a rectangle" in plot.message_label.cget("text")
mouse("button_press_event", 0.25, 0.25)
mouse("motion_notify_event", 0.5, 0.75)
mouse("button_release_event", 0.5, 0.75)
settle(3)
zoomed = plot.ax.get_xlim()
assert zoomed[1] - zoomed[0] < 0.5 * (start[1] - start[0]), (start, zoomed)
assert plot.view_mode() == "" and not plot._region_zoom, "the zoom went off"
mouse("button_press_event", 0.1, 0.1)                # a later drag does nothing
mouse("motion_notify_event", 0.3, 0.3)
mouse("button_release_event", 0.3, 0.3)
settle(2)
assert np.allclose(plot.ax.get_xlim(), zoomed), "no zoom by surprise"
print("Zoom to the selected region: one rectangle, then off ok")

# the right button that opened the menu is let go after the menu closed
# (Ctrl+click on a Mac: the left one): that release is not the end of
# the rectangle - before, it switched the zoom off at once
plot.view_original()
settle(2)
start = plot.ax.get_xlim()
for button in (3, 1):
    plot.zoom_to_region()
    box = plot.ax.bbox
    MouseEvent("button_release_event", canvas, box.x0 + 0.5 * box.width,
               box.y0 + 0.5 * box.height, button=button)._process()
    settle(3)
    assert plot.view_mode() == "zoom" and plot._region_zoom, button
    plot.cancel_tools()
    settle(2)
# ...and a rectangle started on a drawing zooms: the drawing stays put
plot.zoom_to_region()
MouseEvent("button_release_event", canvas, 5, 5, button=3)._process()
key = plot.add_shape("rect", (0.3, 0.3), (0.2, 0.2))
settle(2)
place = dict(plot.shape_state[key])
mouse("button_press_event", 0.4, 0.4)              # inside the drawing
mouse("motion_notify_event", 0.6, 0.6)
mouse("button_release_event", 0.7, 0.7)
settle(3)
zoomed = plot.ax.get_xlim()
assert zoomed[1] - zoomed[0] < 0.5 * (start[1] - start[0]), (start, zoomed)
assert plot.view_mode() == "" and not plot._region_zoom
assert (plot.shape_state[key]["x"], plot.shape_state[key]["y"]) \
    == (place["x"], place["y"]), "the drawing was not dragged"
plot.remove_shape(key)
plot.view_original()
settle(2)
print("the release of the right click that chose the zoom does not end it ok")

# a click that chose no region ends it as well, and so does Escape
plot.zoom_to_region()
mouse("button_press_event", 0.4, 0.4)
mouse("button_release_event", 0.4, 0.4)
settle(3)
assert plot.view_mode() == "" and not plot._region_zoom
plot.zoom_to_region()
plot.cancel_tools()                                     # Escape
settle(2)
assert plot.view_mode() == "" and not plot._region_zoom
assert plot._region_zoom_job is None, "its timer goes with it"
# ... and the time running out
real_seconds = aplot.REGION_ZOOM_SECONDS
aplot.REGION_ZOOM_SECONDS = 0.2
try:
    plot.zoom_to_region()
    settle(2)
    time.sleep(0.35)
    settle(3)
finally:
    aplot.REGION_ZOOM_SECONDS = real_seconds
assert plot.view_mode() == "" and not plot._region_zoom
assert "stopped" in plot.message_label.cget("text"), plot.message_label.cget("text")
# the text tool lets go of it too
plot.zoom_to_region()
plot.text_button.event_generate("<Button-1>")
settle(2)
assert plot._pending_text and plot.view_mode() == "" and not plot._region_zoom
plot.arm_text_placement(False)
print("a plain click, Escape, the time running out and another tool end it ok")

# the views
plot.view_original()
settle(2)
start = plot.ax.get_xlim()
toolbar.push_current()
plot.ax.set_xlim(1.0, 2.0)
toolbar.push_current()
assert plot.view_steps()[0]
zoom = plot.zoom_menu(root)
found = entries(zoom)
assert zoom.entrycget(found["Previous view"], "state") == "normal"
zoom.invoke(found["Previous view"])
settle(2)
assert np.allclose(plot.ax.get_xlim(), start), plot.ax.get_xlim()
plot.view_next()
settle(2)
assert np.allclose(plot.ax.get_xlim(), (1.0, 2.0)), plot.ax.get_xlim()
plot.view_original()
settle(2)
print("right click on the paper: Zoom to a region, pan and the views ok")

assert not errors, errors
print("ALL OK")
