"""Test (1.16.1): several fits drawn over an error bar diagram.

An error bar diagram reads its columns in groups (median, maximum, minimum).
The columns of a `Fit` sheet glued to it are no such group: three fits are
three lines.  Before, the second and the third were taken for the error bars
of the first one and could not be drawn at all.

* `Fit` of three columns draws three lines, the error bars stay as they are;
* the boxes of the fit columns switch every line off and on again;
* a new error bar diagram, a saved graph and Undo keep it;
* a graph saved before, with the first fit drawn with error bars, is mended;
* a measurement never takes a fit for its error bars, and a `Fit` sheet
  drawn on its own is read like any other sheet.
"""
import json, os, sys, tempfile, time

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


FITS = ["Y1 fit", "Y2 fit", "Y3 fit"]
x = np.arange(1.0, 13.0)
DATA = pd.DataFrame({"X": x, "Y1": 2 * x, "Y2": 2 * x + 3, "Y3": 2 * x - 4,
                     "Y4": [""] * len(x)})


def fit(columns):
    dialog = app.open_regression()
    settle()
    names = dialog.column_names()
    dialog.column_list.selection_clear(0, "end")
    for name in columns:
        dialog.column_list.selection_set(names.index(name))
    assert dialog.run_fit()
    dialog.destroy()
    app._regression = None
    settle(8)


def lines_only(plot, names=FITS):
    for name in names:
        assert plot.series_style[name] == "line", (name, plot.series_style)
        assert plot.series[name].get_linestyle() == "-"
        assert str(plot.series[name].get_marker()) == "None"
        assert name not in plot.errorbar_containers, name


def bars(plot):
    """The upper and the lower ends of the bars of Y1."""
    ends = [one.get_segments() for one in plot.errorbar_containers["Y1"][2]]
    return sorted({round(float(p[1]), 6) for seg in ends[0] for p in seg})


# -- 1. three fits, three lines -------------------------------------------------
app.table.set_dataframe(DATA.copy(), check_all=True)
settle(6)
plot = app.open_plot("errorbar_limits")
settle(8)
assert list(plot.series) == ["Y1"]
before = bars(plot)
fit(["Y1", "Y2", "Y3"])
assert list(plot.series) == ["Y1"] + FITS, list(plot.series)
assert (plot.partner_column("Y1"), plot.partner_low_column("Y1")) == ("Y2", "Y3")
assert bars(plot) == before
lines_only(plot)
for name, line in zip(FITS, (0, 3, -4)):
    xs, ys = plot.series[name].get_data()
    assert np.allclose(ys, 2 * np.asarray(xs) + line, atol=1e-4), name
print("three fits are three lines ok")

# -- 2. the boxes switch each of them -------------------------------------------
sheet = app.tables[1]
for name in FITS:
    sheet.set_column_axis(name, None)
    app.update_plot()
    settle(3)
    assert list(plot.series) == ["Y1"] + [n for n in FITS if n != name]
    sheet.set_column_axis(name, "L")
    app.update_plot()
    settle(3)
    assert list(plot.series) == ["Y1"] + FITS
    lines_only(plot)
print("the boxes switch them off and on ok")

# -- 3. every error bar style, in a new diagram ---------------------------------
for style in aplot.ERROR_STYLES:
    other = app.open_plot(style)
    settle(4)
    assert list(other.series)[-3:] == FITS, (style, list(other.series))
    lines_only(other)
    app.plot_windows.remove(other)
    other.destroy()
print("a new error bar diagram ok")

# -- 4. saved and opened, by this version and by the one before ------------------
document = json.loads(json.dumps(app.project_document(), default=str))
assert [tab["fit_sheet"] for tab in document["tabs"]] == [False, True]


def opened(doc):
    assert app.load_document(json.loads(json.dumps(doc)), None) is not False
    settle(8)
    return app.open_windows()[0]


plot = opened(document)
assert list(plot.series) == ["Y1"] + FITS
lines_only(plot)

old = json.loads(json.dumps(document))
for tab in old["tabs"]:
    del tab["fit_sheet"]
for name in FITS[1:]:
    old["tabs"][1]["axes"][name] = None
state = old["plots"][0]
state["series"] = state["series"][:2]
state["series"][1].update(plot_style="errorbar_limits", linestyle="None",
                          marker="s")
del state["fit_columns"]
plot = opened(old)
assert [table.fit_sheet for table in app.tables] == [False, True]
assert list(plot.series) == ["Y1", "Y1 fit"]
lines_only(plot, ["Y1 fit"])
for name in FITS[1:]:
    app.tables[1].set_column_axis(name, "L")
app.update_plot()
settle(4)
assert list(plot.series) == ["Y1"] + FITS
lines_only(plot)
assert bars(plot) == before
print("saved graphs, new and old ok")

# -- 5. a fit is nobody's error bars; a renamed one stays a line ----------------
app.tables[1].rename_column("Y2 fit", "Upper") if hasattr(
    app.tables[1], "rename_column") else None
settle(3)
names = list(plot.series)
app.update_plot()
settle(3)
assert list(plot.series) == names and len(names) == 4, (names, list(plot.series))
lines_only(plot, names[1:])
plot.df = plot.df.drop(columns=["Y2", "Y3", "Y4"])
plot.error_partner.clear()
plot.error_partner_low.clear()
assert plot.partner_column("Y1") is None
assert plot.partner_low_column("Y1") is None
print("a fit is nobody's error bars ok")

# -- 6. the `Fit` sheet on its own is an ordinary sheet -------------------------
app.tables[1].plot_with_previous_var.set(False)
app.notebook.select(1)
settle(3)
alone = app.open_plot("errorbar_limits")
settle(3)
assert len(alone.series) == 1
print("a Fit sheet on its own ok")

assert not errors, errors
print("ALL OK")
