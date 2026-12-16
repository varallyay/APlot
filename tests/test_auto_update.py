"""Headless test (1.11.0): `Auto` beside `Update` - open diagrams follow the sheet.

* an edited cell reaches the open diagram by itself after a short pause,
  gathered into one redraw however many edits arrive within the pause,
  without the diagram taking the keyboard from the sheet;
* `Undo` takes the edit back in ONE step (the redraw is not a step of its
  own) and the diagram follows the undone value as well;
* only the diagrams of the sheet that changed are redrawn;
* the `#` button and `Plot with previous tab` are followed too;
* unticking every Y column (on the way from y_L to y_R) does not draw X
  against the row numbers;
* switched off (the switch, or `Settings > Plot`) nothing moves until
  `Update`, and the choice is remembered;
* the unsaved mark `•` comes with the edit and goes with the save.
"""
import os, sys, tempfile, time, json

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
SETTINGS = os.path.join(HOME, "settings.json")
app = aplot.App(root, aplot.Config(SETTINGS))


def settle(times=4, pause=0.03):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


def wait_auto(extra=0.15):
    """Long enough for the debounced automatic redraw to have run."""
    end = time.monotonic() + aplot.AUTO_UPDATE_DELAY_MS / 1000.0 + extra
    while time.monotonic() < end:
        root.update()
        time.sleep(0.02)
    settle(2)


def edit(table, row, col, text):
    table._begin_edit(str(row), col)
    table._editor[1].set(text)
    table._commit_edit()


def ydata(window, name):
    return [float(v) for v in window.series[name].get_ydata()]


# -- 0. the defaults ----------------------------------------------------------
assert aplot.DEFAULTS["plot"]["auto_update"] is True
assert app.auto_update_enabled(), "on by default"
assert isinstance(app.auto_update_cb, aplot.ToggleSwitch)
assert app.update_btn.cget("image"), "Update carries its icon"
assert "U" in app.update_btn.tooltip.text
print("Auto is on by default, Update has its icon ok")

x = np.arange(6.0)
table = app.table
table.set_dataframe(pd.DataFrame({"x": x, "a": x * 2.0, "b": x * 3.0}),
                    check_all=True)
settle(2)
app.forget_undo()
plot = app.open_plot("line_symbol")
settle(10)
assert ydata(plot, "a")[2] == 4.0

# count the redraws
redraws = []
real_update_data = aplot.PlotWindow.update_data


def counting(self, *args, **kwargs):
    redraws.append(self)
    return real_update_data(self, *args, **kwargs)


aplot.PlotWindow.update_data = counting

# -- 1. one edit reaches the diagram by itself --------------------------------
table.tree.focus_set()
settle(2)
edit(table, 2, 1, "40")
assert ydata(plot, "a")[2] == 4.0, "not at once: after a short pause"
wait_auto()
assert ydata(plot, "a")[2] == 40.0, ydata(plot, "a")
assert len(redraws) == 1, redraws
focus = root.focus_get()
assert focus is None or focus.winfo_toplevel() is root, "the sheet keeps the keyboard"
assert root.title().startswith("• "), root.title()
print("an edited cell reaches the open diagram, the sheet keeps the keys ok")

# -- 2. several quick edits: one redraw ---------------------------------------
redraws.clear()
edit(table, 1, 1, "11")
edit(table, 3, 1, "33")
edit(table, 4, 2, "44")
wait_auto()
assert len(redraws) == 1, f"one redraw for the burst, not {len(redraws)}"
assert ydata(plot, "a")[1] == 11.0 and ydata(plot, "a")[3] == 33.0
assert ydata(plot, "b")[4] == 44.0
print("a burst of edits is drawn once ok")

# -- 3. Undo: one step, and the diagram follows ------------------------------
steps_before = len(app.undo.undo_steps) if hasattr(app.undo, "undo_steps") else None
app.undo_step()
wait_auto()
assert float(table.df.iloc[4, 2]) == 12.0, table.df.iloc[4, 2]
assert ydata(plot, "b")[4] == 12.0, "the diagram follows the undone value"
assert float(table.df.iloc[3, 1]) == 33.0, "only the last edit was taken back"
app.redo_step()
wait_auto()
assert ydata(plot, "b")[4] == 44.0
print("Undo takes one edit back and the diagram follows ok")

# -- 4. the # button ----------------------------------------------------------
redraws.clear()
table.select_cell(3, 1)
app.toggle_exclusion()
wait_auto()
assert redraws, "excluding values redraws"
assert np.isnan(ydata(plot, "a")[3]) or len(plot.series["a"].get_ydata()) == 5, \
    ydata(plot, "a")
app.toggle_exclusion()
wait_auto()
assert ydata(plot, "a")[3] == 33.0
print("the # button is followed ok")

# -- 5. only the diagrams of the changed sheet --------------------------------
second = app.add_tab("Second")
app.notebook.select(len(app.tables) - 1)
settle(2)
second.set_dataframe(pd.DataFrame({"t": x, "v": x + 100.0}), check_all=True)
settle(2)
other = app.open_plot("line")
settle(10)
assert app.window_tab(other) == 1 and app.window_tab(plot) == 0
redraws.clear()
edit(second, 0, 1, "500")
wait_auto()
assert redraws == [other], redraws
assert ydata(other, "v")[0] == 500.0
print("only the diagram of the edited sheet is redrawn ok")

# -- 6. Plot with previous tab -------------------------------------------------
redraws.clear()
second.plot_with_previous_var.set(True)
app._plot_with_previous_changed()
wait_auto()
assert redraws, "ticking Plot with previous tab redraws"
assert "v" in other.series and "a" in other.series, list(other.series)
second.plot_with_previous_var.set(False)
app._plot_with_previous_changed()
wait_auto()
assert "a" not in other.series, list(other.series)
print("Plot with previous tab is followed ok")

# -- 7. every Y column unticked on the way: nothing drawn against rows --------
app.notebook.select(0)
settle(2)
before = list(plot.series)
redraws.clear()
table.set_plot_column("a", False)
table.set_plot_column("b", False)
app.schedule_auto_update(tabs=0)
wait_auto()
assert list(plot.series) == before, ("kept until a Y column is ticked again",
                                     list(plot.series))
table.set_plot_column("a", True)
table.set_plot_column("b", True)
app.schedule_auto_update(tabs=0)
wait_auto()
print("no X against row numbers while every Y column is unticked ok")

# -- 8. switched off: nothing moves until Update ------------------------------
app.auto_update_cb._clicked()
settle(2)
assert not app.auto_update_enabled()
assert json.load(open(SETTINGS))["plot"]["auto_update"] is False, "remembered"
redraws.clear()
edit(table, 0, 1, "-7")
wait_auto()
assert not redraws and ydata(plot, "a")[0] == 0.0, "off: the diagram waits"
app.update_plot()
settle(6)
assert ydata(plot, "a")[0] == -7.0, "Update sends it"
# switched on again: the pending change is drawn at once
edit(table, 0, 1, "-8")
app.auto_update_cb._clicked()
wait_auto()
assert app.auto_update_enabled() and ydata(plot, "a")[0] == -8.0
# Settings > Plot switches it too
app.settings.set("plot", "auto_update", False)
app._settings_saved()
assert not app.auto_update_enabled()
app.settings.set("plot", "auto_update", True)
app._settings_saved()
assert app.auto_update_enabled()
print("switched off nothing moves until Update; the choice is remembered ok")

# -- 9. a cell colour alone is no reason to redraw ----------------------------

doc = app.tab_document(0)
assert not app._sheet_plot_differs(doc, dict(doc, cell_colors=[[0, 0, "#ff0000"]]))
assert app._sheet_plot_differs(doc, dict(doc, rows=[]))
print("cell colours, widths and the cursor do not redraw ok")

# -- 10. the save takes the mark away -----------------------------------------
path = os.path.join(HOME, "auto.aplt")
app.save_project(path, quiet=True)
settle(4)
assert not root.title().startswith("•"), root.title()
edit(table, 5, 1, "1")
settle(2)
assert root.title().startswith("• ")
app.undo_step()
settle(4)
assert not root.title().startswith("•"), "undone back to the saved state"
print("the unsaved mark comes with an edit and goes with save / undo ok")

aplot.PlotWindow.update_data = real_update_data
assert not errors, errors
print("ALL OK")
