"""Test (1.16.2): a curve that is switched off and on again keeps its look.

* colour, line, marker, filling, error bars, legend text, legend place and
  the place in the stack come back with the tick - for every plot style;
* Undo of the untick brings it back as well;
* the look is saved with the graph while the curve is off;
* a renamed column takes its waiting look along; a new column that has the
  name of a deleted one does not get the look of that one;
* the other curves, and the colour of the next new curve, are left alone.
"""
import copy, json, os, sys, tempfile, time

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
app.auto_update_var.set(False)          # the test says when


def settle(times=3, pause=0.02):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


def tick(column, code):
    app.table.set_column_axis(column, code)
    app.update_plot()
    settle()


def look(plot, column):
    return json.loads(json.dumps(plot.series_entry(column)),
                      parse_float=lambda text: round(float(text), 9))


x = np.arange(1.0, 9.0)
app.table.set_dataframe(pd.DataFrame(
    {"X": x, "A": x, "B": x ** 1.5, "C": 20 - x}), check_all=True)
settle(5)
plot = app.open_plot("line_symbol")
settle(5)

# -- 1. everything set by hand comes back ----------------------------------------
line = plot.series["B"]
line.set_color("#123456")
line.set_linestyle(":")
line.set_linewidth(3.5)
line.set_marker("^")
line.set_label("my curve")
plot.fill_state["B"] = {**plot.fill_state["B"], "on": True, "color": "#abcdef",
                        "follow": False, "alpha": 0.5}
plot.legend_state["B"].update(pos=(0.3, 0.4), size=17)
plot.legend_state["B"].pop("auto", None)
plot.refresh_series_visuals("B")
plot.refresh_fill("B")
plot.set_series_zorder("B", 7.5)
plot.refresh_legend()
settle()
before, others = look(plot, "B"), [look(plot, "A"), look(plot, "C")]
assert before["z"] == 7.5
index = plot._color_index
tick("B", None)
assert list(plot.series) == ["A", "C"] and "B" not in plot.fills
tick("B", "L")
assert list(plot.series) == ["A", "B", "C"]
assert look(plot, "B") == before, (look(plot, "B"), before)
assert plot.fills.get("B") is not None and not plot.hidden_looks
assert plot._color_index == index
assert [look(plot, "A"), look(plot, "C")] == others
print("the look comes back with the tick ok")

# -- 2. on the other Y axis ----------------------------------------------------
tick("B", None)
tick("B", "R")
assert plot.series_side("B") == "right"
assert {**look(plot, "B"), "axis": "left"} == before
tick("B", "L")
print("on the right Y axis as well ok")

# -- 3. Undo of the untick -----------------------------------------------------
app.table.set_column_axis("B", None)
app._table_changed(app.table)
app.update_plot()
settle()
assert "B" not in plot.series
assert app.undo_step() is not False
app.update_plot()
settle()
assert look(plot, "B") == before
print("Undo brings it back ok")

# -- 4. a step of the diagram taken back while the curve is off --------------------
snapshot = app.plot_document(plot)
tick("B", None)
app.apply_plot_document(snapshot)
settle()
assert "B" not in plot.series
tick("B", "L")
assert look(plot, "B") == before
print("Undo in the diagram meanwhile ok")

# -- 5. saved while it is off ----------------------------------------------------
tick("B", None)
path = os.path.join(HOME, "off.aplt")
document = json.loads(json.dumps(app.project_document(), default=str))
assert [one["column"] for one in document["plots"][0]["hidden_series"]] == ["B"]
app.load_document(copy.deepcopy(document), None)
settle(6)
plot = app.open_windows()[0]
assert list(plot.series) == ["A", "C"]
tick("B", "L")
assert look(plot, "B") == before
for state in document["plots"]:         # a file of 1.16.1 has no such list
    del state["hidden_series"]
app.load_document(document, None)
settle(6)
plot = app.open_windows()[0]
tick("B", "L")
assert list(plot.series) == ["A", "B", "C"]
print("the saved graph remembers it ok")

# -- 6. renamed while it is off; a new column of an old name ----------------------
plot.series["B"].set_color("#654321")
tick("B", None)
app.table.rename_column("B", "Beta")
app._column_renamed("B", "Beta", 2, app.table)
tick("Beta", "L")
assert look(plot, "Beta")["color"] == "#654321"
assert look(plot, "Beta")["label"] == "Beta"

plot.series["C"].set_label("old text")
app.table.remove_columns(["C"])
app.update_plot()
settle()
aplot.simpledialog.askstring = lambda *a, **k: "C"
assert app.add_column("end")
app.table.df["C"] = x
tick("C", "L")
assert plot.series["C"].get_label() == "C"
print("renamed and new columns ok")

# -- 7. every plot style ---------------------------------------------------------
data = pd.DataFrame({"X": [1, 2, 3, 1, 2, 3, 1, 2, 3.0], "A": [1, 1, 1, 2, 2, 2, 3, 3, 3.0],
                     "B": np.arange(9.0) + 1, "C": np.arange(9.0)[::-1] + 1,
                     "D": np.arange(9.0) % 4 + 1, "E": np.arange(9.0) + 2,
                     "F": np.arange(9.0) + 3})
styles = [one[1] for one in aplot.PLOT_STYLES]
alone = []
for style in styles:
    for window in list(app.open_windows()):
        app.plot_windows.remove(window)
        window.destroy()
    app.table.set_dataframe(data.copy(), check_all=True)
    settle(2)
    plot = app.open_plot(style)
    settle(2)
    name = list(plot.series)[0]
    if name == "X":
        name = list(plot.series)[1]
    # the last curve, with the columns that belong to it, is switched off
    last = list(plot.series)[-1]
    plot.series[last].set_label("kept")
    was, count = look(plot, last), list(plot.series)
    own = list(data.columns)[list(data.columns).index(last):]
    for column in own:
        app.table.set_column_axis(column, None)
    if last == list(data.columns)[1]:
        alone.append(style)
        continue                         # the only curve: nothing is left to draw
    app.update_plot()
    settle(2)
    assert last not in plot.series, (style, list(plot.series))
    for column in own:
        app.table.set_column_axis(column, "L")
    app.update_plot()
    settle(2)
    assert list(plot.series) == count, (style, count, list(plot.series))
    now = look(plot, last)
    if was["legend_auto"]:             # the program stacks these by itself
        assert now.pop("legend_auto") and was.pop("legend_auto")
        now.pop("legend_pos"), was.pop("legend_pos")
    assert now == was, (style, {key: (now.get(key), was[key]) for key in was
                                if now.get(key) != was[key]})
print(f"{len(styles) - len(alone)} plot styles ok (one curve only: {alone})")

assert not errors, errors
print("ALL OK")
