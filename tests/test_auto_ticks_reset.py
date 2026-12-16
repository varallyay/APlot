"""Headless test (1.9.4, the limit and its notes 1.9.5): `Automatic range and ticks` takes the interval
of the ticks back too.

A range switched off, a small `Major ticks interval` typed in, and the
automatic range switched on again left the interval standing: it came
back with the next range, and over a much wider range of new data it
asked for a tick at every step - slow, and unreadable.  Switching the
automatic range on now empties the interval box, and an interval that
would put more than MAX_MAJOR_TICKS (50) ticks on a linear axis is not
used at all (the axis chooses its own), in the diagram and in the
exported program - and the axes window and the message line say so.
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
root.geometry("900x600+20+40")
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))


def settle(times=4, pause=0.03):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


def ticks(plot, which="x"):
    axis = plot.ax.xaxis if which == "x" else plot.ax.yaxis
    low, high = sorted(plot.current_limits(which))
    return [one for one in axis.get_major_locator()()
            if low - 1e-9 <= one <= high + 1e-9]


x = np.linspace(0.0, 10.0, 21)
app.table.set_dataframe(pd.DataFrame({"x": x, "y": x ** 2}), check_all=True)
settle(4)
plot = app.open_plot("line")
settle(8)

# -- 1. off, an interval, on again: the interval box is empty -----------------
dialog = plot.open_axes_dialog("x")
settle(3)
tab = dialog.tabs["x"]
tab.auto_var.set(False)
tab._toggle_auto(user=True)
tab.step_var.set("0.5")
dialog.apply()
settle(3)
assert plot.axis_cfg["x"]["auto"] is False
assert plot.axis_cfg["x"]["step"] == 0.5
assert len(ticks(plot)) == 21, len(ticks(plot))
tab.auto_var.set(True)
tab._toggle_auto(user=True)                 # the user ticks it again
assert tab.step_var.get() == "", tab.step_var.get()
assert str(tab.step_entry.cget("state")) == "disabled"
dialog.apply()
settle(3)
assert plot.axis_cfg["x"]["auto"] is True
assert plot.axis_cfg["x"]["step"] is None, plot.axis_cfg["x"]["step"]
# ... and switched off once more, the interval box starts empty
tab.auto_var.set(False)
tab._toggle_auto(user=True)
assert tab.step_var.get() == ""
tab.auto_var.set(True)
tab._toggle_auto(user=True)
dialog.apply()
dialog.destroy()
settle(2)
print("on again: the interval of the ticks is the axis's again ok")

# -- 2. new data over a much wider range: a few ticks, quickly ----------------
wide = np.linspace(0.0, 1.0e6, 21)
app.table.set_dataframe(pd.DataFrame({"x": wide, "y": wide ** 0.5}),
                        check_all=True)
settle(2)
started = time.monotonic()
app.update_plot()
settle(6)
plot = app.open_windows()[-1]
assert len(ticks(plot)) <= 15, len(ticks(plot))
assert time.monotonic() - started < 10
print("new data over a wider range: a few ticks ok")

# -- 3. an interval that would cover the axis with ticks is not used ----------
cfg = dict(plot.axis_cfg["x"])
cfg.update({"auto": False, "min": 0.0, "max": 1.0e6, "step": 0.5})
started = time.monotonic()
plot.apply_axis("x", cfg)
settle(3)
found = ticks(plot)
assert 2 <= len(found) <= aplot.MAX_MAJOR_TICKS, len(found)
assert len(found) <= 15, len(found)
assert time.monotonic() - started < 10
script = plot.to_script()
assert "MultipleLocator(0.5)" not in script
compile(script, "graph.py", "exec")
# a sensible interval is still obeyed, in the diagram and in the program
cfg.update({"step": 100000.0})
plot.apply_axis("x", cfg)
settle(2)
assert len(ticks(plot)) == 11, len(ticks(plot))
assert "MultipleLocator(100000.0)" in plot.to_script()
assert aplot.MAX_MAJOR_TICKS == 50
assert aplot.PlotWindow.step_fits(1.0, 0.0, 49.0)          # 50 ticks
assert not aplot.PlotWindow.step_fits(1.0, 0.0, 50.0)      # 51 ticks
assert not aplot.PlotWindow.step_fits(0.0, 0.0, 1.0)
assert aplot.step_tick_count(1.0, 0.0, 24.0) == 25
# 0 ... 24 hours, one tick an hour: 25 ticks are still obeyed
cfg.update({"min": 0.0, "max": 24.0, "step": 1.0})
plot.apply_axis("x", cfg)
settle(2)
assert len(ticks(plot)) == 25, len(ticks(plot))
assert plot.step_warning("x") == ""

# -- 4. the axes window and the message line say when it is not used ---------
dialog = plot.open_axes_dialog("x")
settle(3)
tab = dialog.tabs["x"]
assert tab.step_note_var.get() == ""
tab.step_var.set("0.1")                         # typed: 241 ticks
settle(1)
note = tab.step_note_var.get()
assert "Interval 0.1 would give 241 ticks" in note and "automatic" in note, note
assert str(tab.step_note.cget("foreground")) == aplot.WARNING_INK
tab.step_var.set("2")                           # 13 ticks: fine again
settle(1)
assert tab.step_note_var.get() == ""
tab.step_var.set("0.1")
messages = []
original = plot.flash
plot.flash = lambda message, ms=2500: messages.append((message, ms))
dialog.apply()
settle(3)
plot.flash = original
assert messages and "X axis: Interval 0.1 would give 241 ticks" in messages[-1][0], \
    messages
assert messages[-1][1] >= 5000, "long enough to be read"
assert len(ticks(plot)) <= 15
assert plot.step_warning("x").startswith("Interval 0.1")
# switched to automatic: the note goes
tab.auto_var.set(True)
tab._toggle_auto(user=True)
settle(1)
assert tab.step_note_var.get() == ""
dialog.destroy()
print("an interval that would give too many ticks is not used, and said so ok")

assert not errors, errors
print("ALL OK")
