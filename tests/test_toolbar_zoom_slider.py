"""Headless test (1.12.1): the second toolbar row and the zoom on the status line.

* the second row has no `Edit text...` and no `Snap`; `U` follows `B` and
  `I`; three alignment buttons with icons replace the `Align` box, the one
  in force pressed in; the Lock button shows a padlock, shut when locked;
* `U` underlines a title, an axis label, a legend and a text box: a line is
  really drawn under the letters, it is one Undo step, it is saved with the
  graph and comes back from the file;
* the zoom is no longer on the top toolbar: a slider on the status line,
  left of `?` - the middle is 100 %, right zooms in, left out, `-` / `+`
  step, the number opens the usual zooms; it zooms around the middle of
  the window and reaches 600 % on an A4 page;
* closing one of several diagrams of an edited graph asks Save / Don't
  save / Cancel, with a "Don't ask me again" box.
"""
import os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
import numpy as np
import pandas as pd
import aplot

for name in ("showinfo", "showwarning", "showerror"):
    setattr(aplot.messagebox, name, lambda *a, **k: None)
aplot.messagebox.askyesno = lambda *a, **k: True
aplot.messagebox.askyesnocancel = lambda *a, **k: False

errors = []
root = tk.Tk()
root.report_callback_exception = lambda kind, value, tb: errors.append(value)
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))


def settle(times=4, pause=0.03):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


x = np.linspace(0.0, 4.0, 9)
app.table.set_dataframe(pd.DataFrame({"x": x, "a": x, "b": x * x}), check_all=True)
settle(2)
plot = app.open_plot("line_symbol")
settle(8)
app.forget_undo()


def select(kind, key):
    plot.select_object(kind, key)
    plot._sync_format_toolbar()
    settle(1)


# -- 1. the second row ------------------------------------------------------------
row = plot.format_toolbar
texts = [str(w.cget("text")) for w in row.winfo_children()
         if isinstance(w, tk.Label)]
assert "Edit text..." not in texts and "Snap" not in texts and "Lock" not in texts, texts
assert not any(isinstance(w, aplot.ttk.Combobox) for w in row.winfo_children()), \
    "no Align box"
assert not hasattr(plot, "edit_text_button") and not hasattr(plot, "snap_button")
order = [w for w in row.pack_slaves()]
b, i, u = plot.bold_button, plot.italic_button, plot.underline_button
assert order.index(b) < order.index(i) < order.index(u), "B, I, U in a row"
aligns = plot.text_align_buttons
assert list(aligns) == ["left", "center", "right"]
assert order.index(u) < order.index(aligns["left"]) < order.index(aligns["right"])
for chip in aligns.values():
    assert str(chip.cget("image")), "an icon, no word"
assert str(plot.lock_button.cget("image")) == str(plot._lock_icons[False])
assert plot.snap_guides_enabled, "snapping on by default"
print("the second row: B I U, three alignment icons, a padlock, no Edit text / Snap ok")

# -- 2. the alignment buttons -------------------------------------------------------
note = plot.add_note((0.3, 0.3), text="line one\nline two")
select("note", note)
assert aligns["left"]._active and not aligns["center"]._active
aligns["center"].event_generate("<Button-1>")
settle(1)
assert plot.note_state[note]["align"] == "center"
assert aligns["center"]._active and not aligns["left"]._active
aligns["right"].event_generate("<Button-1>")
settle(1)
assert plot.note_state[note]["align"] == "right"
app.undo_step(); settle(2)
assert plot.note_state[note]["align"] == "center", "one Undo step"
select("text", "title")
assert aligns["center"]._active, "a title is centred"
select("text", "x")
assert not any(c._active for c in aligns.values()), "an axis label has none"
print("left / center / right buttons align, show the one in force, Undo ok")

# -- 3. underline -------------------------------------------------------------------
def underline_drawn(artist):
    """Dark pixels just below the letters of `artist`: is a line there?"""
    plot.canvas.draw()
    renderer = plot._renderer()
    box = artist.get_window_extent(renderer)
    picture = np.asarray(plot.canvas.buffer_rgba())
    height = picture.shape[0]
    x0, x1 = int(box.x0) + 2, int(box.x1) - 2
    # the line stands a little under the base line, inside the descent:
    # look at the bottom strip of the box and a few pixels below it
    y_low, y_high = int(box.y0) - 3, int(box.y0 + 0.22 * box.height)
    rows = picture[height - y_high:height - y_low, x0:x1, :3]
    dark = (rows.sum(axis=2) < 300).mean(axis=1)
    return bool((dark > 0.85).any())


select("text", "title")
title_artist = plot.ax.title
assert not underline_drawn(title_artist), "plain at first"
u.event_generate("<Button-1>")
settle(2)
assert plot.fonts["title_underline"] and u._active
assert plot.is_underlined_artist(title_artist)
assert underline_drawn(title_artist), "a line under the title"
app.undo_step(); settle(2)
assert not plot.fonts.get("title_underline") and not underline_drawn(plot.ax.title)
app.redo_step(); settle(2)
assert plot.fonts["title_underline"]
select("text", "x")
assert not u._active
assert plot.toggle_selected_underline()
assert plot.axis_cfg["x"]["label_underline"] and u._active
assert underline_drawn(plot.ax.xaxis.label)
select("legend", "a")
assert plot.toggle_selected_underline()
assert all(plot.is_underlined_artist(t) for t in plot.legends["a"].get_texts())
assert not any(plot.is_underlined_artist(t) for t in plot.legends["b"].get_texts())
select("note", note)
assert plot.toggle_selected_underline()
assert plot.note_state[note]["underline"]
assert plot.is_underlined_artist(plot.notes[note])
# an axis dialog's Apply keeps it (it gives no underline of its own)
cfg = {k: v for k, v in plot.axis_cfg["x"].items() if k != "label_underline"}
plot.apply_axis("x", cfg)
assert plot.axis_cfg["x"]["label_underline"], "kept by Apply"
# writing in place shows it in the editor
plot.begin_inline_edit("note", note)
settle(2)
assert int(plot._inline["font"].actual("underline")) == 1
plot.commit_inline_edit()
settle(2)
assert plot.note_state[note]["underline"]
plot.selection = None
assert plot.toggle_selected_underline() is False, "nothing selected: no change"
print("U underlines title, axis label, legend and text box, drawn, one Undo step ok")

state = plot.to_state()
assert state["title"]["underline"] and state["axes"]["x"]["label_underline"]
assert not state["axes"]["y"]["label_underline"]
entry = next(s for s in state["series"] if s["column"] == "a")
assert entry["legend_underline"]
saved_note = next(n for n in state["notes"] if n["name"] == str(note))
assert saved_note["underline"]
path = os.path.join(HOME, "underlined.aplt")
app.save_project(path, quiet=True)
app.new_graph()
settle(4)
assert app.load_project(path)
settle(10)
again = app.open_windows()[-1]
assert again.fonts["title_underline"] and again.axis_cfg["x"]["label_underline"]
assert again.legend_state["a"]["underline"] and not again.legend_state["b"].get("underline")
assert again.note_state[note]["underline"]
assert again.is_underlined_artist(again.ax.title)
# a picture of it carries the lines too
picture = os.path.join(HOME, "underlined.png")
again.fig.savefig(picture)
assert os.path.getsize(picture) > 0
print("underline saved, opened again, in a picture ok")
plot = again

# -- 4. the zoom slider ----------------------------------------------------------
slider = plot.zoom_slider
assert slider.master is plot._status_bar, "on the status line"
assert plot.zoom_in_button.master is slider and plot.zoom_label.master is slider
assert all(not isinstance(w, aplot.ZoomSlider) for w in plot.toolbar.winfo_children())
assert str(plot.zoom_in_button) not in [str(w) for w in plot.toolbar.winfo_children()], \
    "no zoom on the top toolbar"
status_order = plot._status_bar.pack_slaves()
assert status_order.index(plot.shortcuts_btn) < status_order.index(slider), \
    "packed from the right: the slider stands left of ?"
settle(2)
assert slider.winfo_rootx() + slider.winfo_width() <= plot.shortcuts_btn.winfo_rootx() + 1
assert abs(slider.zoom_of(0.5) - 1.0) < 1e-9
assert abs(slider.fraction_of(1.0) - 0.5) < 1e-9
assert slider.zoom_of(1.0) == aplot.ZOOM_MAX and abs(slider.zoom_of(0.0) - aplot.ZOOM_MIN) < 1e-9
for z in (0.2, 0.5, 1.7, 3.0):
    assert abs(slider.zoom_of(slider.fraction_of(z)) - z) < 1e-9
plot.set_zoom(1.0)
settle(2)
left = slider._pad
middle = slider._pad + slider.LENGTH / 2.0


class Slide:
    def __init__(self, x):
        self.x, self.y = x, slider.HEIGHT // 2


# a press right of the middle zooms in, the knob follows the hand
slider._press(Slide(middle + slider.LENGTH * 0.25))
assert slider.dragging
plot.zoom_settled()
settle(2)
wanted = slider.zoom_of(0.75)
assert abs(plot.zoom - min(wanted, plot.zoom_ceiling())) < 1e-3, (plot.zoom, wanted)
assert plot.zoom > 1.0
slider._slide(Slide(middle + 2))           # caught by the middle
plot.zoom_settled()
assert abs(plot.zoom - 1.0) < 1e-9, "the middle holds 100 %"
slider._slide(Slide(left + slider.LENGTH * 0.1))
slider._release()
plot.zoom_settled()
settle(2)
assert plot.zoom < 1.0 and not slider.dragging
x_knob = slider.track.coords(slider._knob)
assert abs((x_knob[0] + x_knob[2]) / 2 - (left + slider.fraction_of(plot.zoom) * slider.LENGTH)) < 0.6
assert slider.percent.cget("text") == f"{plot.zoom * 100:.0f}%"
# - and + step
before = plot.zoom
plot.zoom_in_button.event_generate("<Button-1>")
plot.zoom_settled()
settle(1)
assert abs(plot.zoom - before * aplot.ZOOM_BUTTON_STEP) < 1e-6
plot.zoom_out_button.event_generate("<Button-1>")
plot.zoom_settled()
settle(1)
assert abs(plot.zoom - before) < 1e-6
# Cmd/Ctrl+0 brings it back, the knob in the middle
plot.reset_zoom()
settle(1)
x_knob = slider.track.coords(slider._knob)
assert abs((x_knob[0] + x_knob[2]) / 2 - middle) < 0.6
assert slider.percent.cget("text") == "100%"
menu = plot.show_zoom_menu()
if menu is not None:
    menu.unpost()
print("the zoom slider on the status line: 100% in the middle, slides, steps ok")

# -- 5. the zoom keeps the middle of the window, and reaches 600 % ---------------
plot.set_zoom(1.0)
settle(2)
assert plot.zoom_ceiling() == aplot.ZOOM_MAX, "an A4 page goes all the way"
plot.show_view_center((0.3, 0.6))
settle(1)
middle_before = plot.view_center()
slider._press(Slide(slider._pad + slider.LENGTH * 0.8))
slider._release()
plot.zoom_settled()
settle(2)
assert plot.zoom > 2.0
middle_after = plot.view_center()
assert abs(middle_after[0] - middle_before[0]) < 0.01 and \
    abs(middle_after[1] - middle_before[1]) < 0.01, (middle_before, middle_after)
before = plot.view_center()
plot.zoom_in_button.event_generate("<Button-1>")
plot.zoom_settled()
settle(1)
after = plot.view_center()
assert abs(after[0] - before[0]) < 0.01 and abs(after[1] - before[1]) < 0.01, \
    "+ keeps the middle too"
slider._press(Slide(slider._pad + slider.LENGTH + 20))       # past the end
slider._release()
plot.zoom_settled()
settle(2)
assert abs(plot.zoom - aplot.ZOOM_MAX) < 1e-9, plot.zoom
assert slider.percent.cget("text") == "600%"
plot.set_zoom(1.0)
settle(2)
print("the zoom keeps the middle of the window and reaches 600% ok")

# -- 6. closing one of several diagrams asks about saving --------------------------
asked = []


def answer(value):
    def ask(title, message, **_kw):
        asked.append(message)
        return value
    return ask


second = app.open_plot("scatter")
settle(8)
assert app.is_modified()
aplot.messagebox.askyesnocancel = answer(None)             # Cancel
assert second.close_window() is False and second.winfo_exists(), "Cancel keeps it"
assert len(asked) == 1 and "Save it" in asked[0]
aplot.messagebox.askyesnocancel = answer(False)            # Don't save
assert second.close_window() and not second.winfo_exists()
assert len(asked) == 2, "asked again - Cancel did not switch it off"
settle(2)
# Save: the graph is written with the diagram in it, then it closes
third = app.open_plot("bar")
settle(8)
path2 = os.path.join(HOME, "with_third.aplt")
app.project_path = path2
aplot.messagebox.askyesnocancel = answer(True)
assert third.close_window() and not third.winfo_exists()
assert len(asked) == 3 and os.path.exists(path2) and not app.is_modified()
# nothing edited: no question
fourth = app.open_plot("line")
settle(8)
app.save_project(path2, quiet=True)
settle(2)
assert fourth.close_window() and len(asked) == 3, "saved: closes at once"
settle(2)
# the real window: "Don't ask me again" ticked, then "Don't save"
aplot.messagebox.askyesnocancel = aplot._TK_ASKYESNOCANCEL
fifth = app.open_plot("line")
settle(8)
seen = {}


def answer_window():
    tops = [w for w in fifth.winfo_children() + root.winfo_children()
            if isinstance(w, tk.Toplevel) and w.title() == "Close the diagram"]
    if not tops:
        root.after(100, answer_window)
        return
    top = tops[0]
    seen["window"] = True

    def walk(widget):
        yield widget
        for child in widget.winfo_children():
            yield from walk(child)
    for widget in walk(top):
        if isinstance(widget, aplot.ttk.Checkbutton):
            widget.invoke()
    for widget in walk(top):
        if isinstance(widget, aplot.ttk.Button) and widget.cget("text") == "Don't save":
            widget.invoke()
            return


root.after(200, answer_window)
assert fifth.close_window() and not fifth.winfo_exists()
assert seen.get("window"), "the question window came"
assert app.settings.get("confirm", "close_diagram") is False, "switched off"
sixth = app.open_plot("line")
settle(8)
aplot.messagebox.askyesnocancel = answer(None)
assert app.is_modified()
assert sixth.close_window() and len(asked) == 3, "switched off: no question"
app.settings.set("confirm", "close_diagram", True)
print("closing one of several diagrams: Save / Don't save / Cancel, "
      "Don't ask me again ok")

# -- 7. a graph saved zoomed in opens with the slider at its zoom -------------------
plot = app.open_windows()[0]
plot.set_zoom(1.33)
settle(2)
path3 = os.path.join(HOME, "zoomed.aplt")
app.save_project(path3, quiet=True)
app.new_graph()
settle(4)
assert app.load_project(path3)
settle(10)
opened = app.open_windows()[-1]
slider = opened.zoom_slider
assert abs(opened.zoom - 1.33) < 1e-6, opened.zoom
assert abs(slider.value - 1.33) < 1e-6, slider.value
assert slider.percent.cget("text") == "133%", slider.percent.cget("text")
here = slider.knob_x()
coords = slider.track.coords(slider._knob)
assert abs((coords[0] + coords[2]) / 2 - here) < 0.6, "the knob stands at 133%"
assert here > slider._pad + slider.LENGTH / 2.0 + 5, "right of the middle"


class At:
    def __init__(self, x):
        self.x, self.y = x, slider.HEIGHT // 2


# a press on the knob takes hold of it: the zoom stays as it was
slider._press(At(here + 3))
opened.zoom_settled()
settle(2)
assert abs(opened.zoom - 1.33) < 1e-6, ("a press on the knob zoomed", opened.zoom)
# moved by the hand, it zooms from there - not from 100 %
slider._slide(At(here + 3 + 10))
opened.zoom_settled()
settle(2)
assert opened.zoom > 1.33, opened.zoom
assert abs(opened.zoom - slider.zoom_of((here + 10 - slider._pad) / slider.LENGTH)) < 1e-6
slider._release()
settle(2)
print("a graph saved at 133% opens with the slider at 133%, a press on the knob keeps it ok")

assert not errors, errors
print("ALL OK")
root.destroy()
