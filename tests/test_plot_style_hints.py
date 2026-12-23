"""Headless test: the list of the Plot button shows, beside the
style the pointer rests on, the columns that style reads.

* every plot style has a hint: its name, its columns, what they mean and a
  small example table;
* the list is drawn by the program (a menu of the system cannot show a hint
  beside a line): a line under the pointer lights up and its hint comes out
  beside the list, and the next line's hint follows at once;
* a click on a line closes the list and opens a diagram in that style; a
  click outside closes it without one, so does Esc; Up / Down / Return
  choose with the keys; the release of the click that opened it chooses
  nothing.
"""
import os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
import aplot

for name in ("showinfo", "showwarning", "showerror"):
    setattr(aplot.messagebox, name, lambda *a, **k: None)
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


settle(6)

# -- 1. every style has its hint -----------------------------------------------
codes = [code for _label, code, _desc in aplot.PLOT_STYLES]
for code in codes:
    hint = aplot.plot_style_hint(code)
    assert hint is not None, code
    title, columns, explanation, example = hint
    assert title and columns and explanation and example, code
    assert all(len(row) == len(example[0]) for row in example), code
assert aplot.plot_style_hint("errorbar")[1].startswith("x | mean1 | sd1")
assert "threes" in aplot.plot_style_hint("errorbar_pm")[2]
assert aplot.plot_style_hint("pcolor")[3][0] == ("x", "y", "z")
assert aplot.plot_style_hint("pie")[0] == "Pie Chart"
print("every plot style has its columns, an explanation and an example ok")

# -- 2. the list, its lines and the hints --------------------------------------
opened = []
app.open_plot = lambda style=None, *a, **k: opened.append(style)
button = app.plot_split_btn
popup = app._show_plot_style_menu()
settle(3)
assert isinstance(popup, aplot.IconListPopup)
assert aplot.IconListPopup.current is popup
assert popup.window.winfo_viewable()
assert len(popup.rows) == len(codes)
assert [row[2].cget("text") for row in popup.rows] == \
    [label for label, _c, _d in aplot.PLOT_STYLES]
assert popup.window.winfo_rooty() >= button.winfo_rooty() + button.winfo_height() - 2


def centre(index):
    row = popup.rows[index][0]
    return (row.winfo_rootx() + row.winfo_width() // 2,
            row.winfo_rooty() + row.winfo_height() // 2)


class Event:
    def __init__(self, x, y):
        self.x_root, self.y_root = x, y


at = codes.index("errorbar")
popup._track(Event(*centre(at)))
assert popup.active == at
assert popup.rows[at][2].cget("background") == popup.colors["hot"]
assert popup.hint_window is None, "the hint waits a moment"
time.sleep(popup.delay / 1000.0 + 0.1)
settle(3)
assert popup.hint_index == at and popup.hint_window.winfo_viewable()
texts = " ".join(one.cget("text") for one in popup.hint_labels)
assert "Error Bar (Median, SD)" in texts and "x | mean1 | sd1" in texts, texts
hint = popup.hint_window
assert hint.winfo_rootx() >= popup.window.winfo_rootx() + popup.window.winfo_width() \
    or hint.winfo_rootx() + hint.winfo_width() <= popup.window.winfo_rootx(), \
    "beside the list, not over it"
# the next line: its hint follows at once
popup._track(Event(*centre(codes.index("pie"))))
settle(2)
assert popup.hint_index == codes.index("pie")
assert "names | values" in " ".join(one.cget("text") for one in popup.hint_labels)
# the pointer leaves the list: nothing is lit, no hint
popup._left(Event(-500, -500))
settle(2)
assert popup.active is None and popup.hint_window is None
print("a line under the pointer lights up and shows its columns beside the list ok")

# a Mac does not send the movements of the pointer to the frameless list:
# it asks where the pointer is itself, without any event
spot = [centre(codes.index("hist2d"))]
popup.window.winfo_pointerxy = lambda: spot[0]
time.sleep(0.12)
settle(3)
assert popup.active == codes.index("hist2d"), popup.active
time.sleep(popup.delay / 1000.0 + 0.1)
settle(3)
assert popup.hint_index == codes.index("hist2d")
assert "X/Y pairs" in " ".join(one.cget("text") for one in popup.hint_labels)
spot[0] = (popup.window.winfo_rootx() - 300, popup.window.winfo_rooty())
time.sleep(0.12)
settle(3)
assert popup.active is None and popup.hint_window is None
popup.step(1)                   # the keys: a pointer that stands still
time.sleep(0.15)                # does not take the line away
settle(3)
assert popup.active == 0
del popup.window.winfo_pointerxy
print("the list follows the pointer without its events (Mac) ok")

# -- 3. choosing ----------------------------------------------------------------
# the release of the click that opened the list chooses nothing
popup._release(Event(*centre(0)))
assert opened == [] and aplot.IconListPopup.current is popup
# a click on a line: that style, and the list is gone
at = codes.index("histogram")
popup._press(Event(*centre(at)))
popup._release(Event(*centre(at)))
settle(2)
assert opened == ["histogram"], opened
assert app.current_plot_style == "histogram"
assert aplot.IconListPopup.current is None and not popup.window.winfo_exists()
# a click outside: closed, nothing chosen
popup = app._show_plot_style_menu()
settle(2)
popup._press(Event(popup.window.winfo_rootx() - 40, popup.window.winfo_rooty() - 40))
settle(2)
assert opened == ["histogram"] and not popup.window.winfo_exists()
# Esc
popup = app._show_plot_style_menu()
settle(2)
popup.window.event_generate("<Escape>")
settle(2)
assert not popup.window.winfo_exists() and opened == ["histogram"]
# the keys: Down twice and Return choose the second style
popup = app._show_plot_style_menu()
settle(2)
popup.step(1)
popup.step(1)
assert popup.active == 1 and popup.hint_index == 1
popup.choose()
settle(2)
assert opened[-1] == codes[1], opened
# opening it again closes the one before
first = app._show_plot_style_menu()
second = app._show_plot_style_menu()
settle(2)
assert not first.window.winfo_exists() and aplot.IconListPopup.current is second
second.close()
settle(2)
print("a click chooses, a click outside or Esc closes, the keys choose ok")

# -- 4. the rest of the program stays usable while the list is open ------------
# no grab: a grab of a Mac swallowed the clicks of the graph windows, so the
# list could only be closed with Esc and a right click did nothing
tag = aplot.IconListPopup.WATCH_TAG
other = tk.Toplevel(root)                 # stands for a graph window
graph = tk.Canvas(other, width=200, height=120)
graph.pack()
right_clicks = []


def own_menu(_event):
    right_clicks.append(1)
    return "break"                        # like the canvas of a graph


graph.bind("<Button-3>", own_menu)
settle(3)
popup = app._show_plot_style_menu()
settle(3)
assert root.grab_current() is None, "the list holds no grab"
assert tag in graph.bindtags() and tag in button.bindtags()
assert tag not in popup.window.bindtags()
graph.event_generate("<Button-3>", x=20, y=20)
settle(2)
assert not popup.window.winfo_exists() and aplot.IconListPopup.current is None
assert right_clicks == [1], "the right click still does its own work"
assert tag not in graph.bindtags() and tag not in button.bindtags()
assert not root.bind_class(tag, "<ButtonPress>"), "the watch is taken away"
# a click in the main window closes it as well
popup = app._show_plot_style_menu()
settle(3)
app.root.winfo_children()[0].event_generate("<ButtonPress-1>", x=2, y=2)
settle(2)
assert not popup.window.winfo_exists()
# the keyboard going to another window of the program closes it
popup = app._show_plot_style_menu()
settle(3)
popup.master.focus_get = lambda: graph
time.sleep(0.25)
settle(3)
assert not popup.window.winfo_exists()
del popup.master.focus_get
# a click on the arrow of the Plot button closes the open list, and that
# same click does not open it again
popup = app._show_plot_style_menu()
settle(3)
button.event_generate("<ButtonPress-1>", x=button.winfo_width() - 5, y=5)
settle(2)
assert not popup.window.winfo_exists() and aplot.IconListPopup.current is None
button.event_generate("<ButtonPress-1>", x=button.winfo_width() - 5, y=5)
settle(2)
assert aplot.IconListPopup.current is not None, "the next click opens it"
aplot.IconListPopup.current.close()
other.destroy()
settle(2)
print("a click or right click in another window closes the list and works ok")

assert not errors, errors
root.destroy()
print("ALL OK")
