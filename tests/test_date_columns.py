"""Headless test (1.14.0): columns of dates, and diagrams drawn against them.

* the forms of a date a sheet takes (`2024-03-01`, `2024.03.01. 12:30`,
  `01.03.2024`, `3/1/2024`, ISO with `T`), the days that do not exist, a
  column with one value that is no date, `13/1/2024` turning a column of
  slashes to day first;
* a diagram of a date column: the curve stands at the day numbers, the X
  axis writes dates at its ticks, and `Update` keeps it so - or gives the
  numbers back once the column holds numbers again;
* a Y column of dates: its axis writes dates;
* the axes dialog shows the two ends as dates and takes dates typed in;
* glued sheets with dates are matched up on the day;
* sorting by a date column follows the time, not the alphabet;
* the regression fits against the days and writes the curve at its dates;
* an Excel workbook gives its dates as texts of the sheet;
* the graph saved and opened again draws dates; the matplotlib script of
  the diagram writes dates too.
"""
import os, sys, tempfile, time, subprocess

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
import numpy as np
import pandas as pd
import aplot

shown = []
for name in ("showinfo", "showwarning", "showerror"):
    setattr(aplot.messagebox, name,
            lambda *a, _n=name, **k: shown.append((_n, a)))
aplot.messagebox.askyesno = lambda *a, **k: True
aplot.messagebox.askyesnocancel = lambda *a, **k: False

errors = []
root = tk.Tk()
root.report_callback_exception = lambda kind, value, tb: errors.append(value)
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))
failures = []


def check(condition, what):
    print(("ok   " if condition else "FAIL ") + what)
    if not condition:
        failures.append(what)


def settle(times=6, pause=0.02):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


def tick_texts(plot, which="x"):
    plot.fig.canvas.draw()
    axis = {"x": plot.ax.xaxis, "y": plot.ax.yaxis}[which]
    return [t.get_text() for t in axis.get_ticklabels() if t.get_text()]


day = aplot.date_number
# -- 1. what a date is ----------------------------------------------------------
check(day("2024-03-01") == day("2024.03.01.") == day("01.03.2024")
      == day("3/1/2024") == day("2024/03/01") == 19783.0, "the forms of one day")
check(abs(day("2024-03-01T12:00") - 19783.5) < 1e-9
      and abs(day("2024.03.01. 06:00:00") - 19783.25) < 1e-9, "a time of the day")
check(day("2024-02-30") is None and day("Solar") is None and day(5.0) is None
      and day("2024") is None, "no date")
check(aplot.date_cells(["2024-03-01", "x"]) is None, "a column with a word")
cells = aplot.date_cells(["13/1/2024", "3/1/2024", ""])
check(cells is not None and [aplot.date_text(c) for c in cells[:2]]
      == ["2024-01-13", "2024-01-03"] and cells[2] == "", "13/1: the day first")
check(aplot.date_text(19783.0) == "2024-03-01"
      and aplot.date_text(19783.5) == "2024-03-01 12:00", "dates written back")

# -- 2. a diagram against dates --------------------------------------------------
frame = pd.DataFrame({"Date": ["2024-03-01", "2024-03-05", "2024-03-09",
                               "2024-03-20", "2024-04-02"],
                      "Level": [1.0, 3.0, 2.0, 5.0, 4.0]}, dtype=object)
app.table.set_dataframe(frame, check_all=True)
settle(4)
plot = app.open_plot("line_symbol")
settle(8)
check(plot is not None and plot.axis_is_date("x"), "the X axis carries dates")
line = plot.series["Level"]
check(list(line.get_xdata())[:2] == [19783.0, 19787.0], "the curve at the day numbers")
texts = tick_texts(plot)
check("Mar" in texts and "Apr" in texts, f"dates at the ticks {texts}")
check(isinstance(plot.ax.xaxis.get_major_formatter(), aplot.ConciseDateFormatter),
      "a date formatter")
check(not plot.axis_is_date("y"), "the Y axis keeps its numbers")

# the axes dialog
dialog = plot.open_axes_dialog("x")
settle(3)
tab = dialog.tabs["x"]
check(aplot.date_number(tab.min_var.get()) is not None
      and aplot.date_number(tab.max_var.get()) is not None
      and len(tab.min_var.get()) == len(tab.max_var.get()) == 10,
      f"the ends as whole days ({tab.min_var.get()} .. {tab.max_var.get()})")
tab.auto_var.set(False)
tab._toggle_auto(user=True)
tab.min_var.set("2024-03-02")
tab.max_var.set("2024.03.31.")
dialog.apply()
settle(4)
low, high = plot.current_limits("x")
check((low, high) == (19784.0, 19813.0), f"dates typed in are the range {low, high}")
tab.step_var.set("7")
dialog.apply()
settle(4)
texts = tick_texts(plot)
check(len(texts) == 5, f"a step of 7 days: five ticks {texts}")
tab.auto_var.set(True)
tab._toggle_auto(user=True)
dialog.apply()
dialog.destroy()
settle(3)

# Update: new dates, then numbers again
app.table.set_dataframe(pd.DataFrame({"Date": ["01.01.2023", "01.07.2023",
                                                "01.01.2024"],
                                       "Level": [1.0, 2.0, 3.0]}, dtype=object),
                        check_all=True)
settle(2)
app.update_plot()
settle(6)
check(plot.axis_is_date("x") and list(plot.series["Level"].get_xdata())
      == [day("2023-01-01"), day("2023-07-01"), day("2024-01-01")],
      "Update keeps a date axis")
app.table.set_dataframe(pd.DataFrame({"Date": [1.0, 2.0, 3.0],
                                       "Level": [1.0, 2.0, 3.0]}), check_all=True)
settle(2)
app.update_plot()
settle(6)
check(not plot.axis_is_date("x") and not isinstance(
    plot.ax.xaxis.get_major_formatter(), aplot.ConciseDateFormatter),
      f"numbers again: numbers at the ticks {tick_texts(plot)}")
plot.destroy()
settle(2)

# a Y column of dates (when it happened, per step)
app.table.set_dataframe(pd.DataFrame({"Step": [1, 2, 3],
                                       "When": ["2024-03-01 08:00",
                                                "2024-03-01 09:30",
                                                "2024-03-01 13:15"]},
                                      dtype=object), check_all=True)
settle(3)
plot = app.open_plot("line_symbol")
settle(8)
check(plot is not None and plot.axis_is_date("y") and not plot.axis_is_date("x"),
      f"a Y axis of dates {tick_texts(plot, 'y')}")
plot.destroy()
settle(2)

# -- 3. glued sheets: matched up on the day --------------------------------------
app.table.set_dataframe(pd.DataFrame({"Day": ["2024-03-01", "2024-03-03"],
                                       "A": [1.0, 2.0]}, dtype=object),
                        check_all=True)
second = app.add_tab("Second")
second.set_dataframe(pd.DataFrame({"Day": ["02.03.2024", "03.03.2024"],
                                   "B": [5.0, 6.0]}, dtype=object), check_all=True)
second.plot_with_previous_var.set(True)
settle(3)
data = app.plot_data(index=0)
check(list(data["Day"]) == [19783.0, 19784.0, 19785.0]
      and data.attrs.get("aplot_dates") == ["Day"],
      f"one row per day {list(data['Day'])}")
plot = PlotWindow = None
app.notebook.select(0)
settle(2)
plot = app.open_plot("line")
settle(8)
check(plot is not None and plot.axis_is_date("x") and set(plot.series) == {"A", "B"},
      "a diagram of glued sheets with dates")
plot.destroy()
second.plot_with_previous_var.set(False)
app.notebook.forget(second.master)
second.master.destroy()
app.tables = app.tables[:1]
settle(3)

# -- 4. sorting by dates ------------------------------------------------------------
app.table.set_dataframe(pd.DataFrame({"Day": ["15.03.2024", "02.04.2024",
                                               "01.03.2024"],
                                       "V": [1, 2, 3]}, dtype=object),
                        check_all=True)
settle(2)
app.table.sort_rows(0, ascending=True)
settle(2)
check(list(app.table.df["Day"]) == ["01.03.2024", "15.03.2024", "02.04.2024"],
      f"in the order of time {list(app.table.df['Day'])}")

# -- 5. the regression against dates --------------------------------------------------
app.table.set_dataframe(pd.DataFrame({"Day": ["2024-03-01", "2024-03-02",
                                               "2024-03-03", "2024-03-04"],
                                       "V": [1.0, 3.0, 5.0, 7.0]}, dtype=object),
                        check_all=True)
settle(3)
fit = app.open_regression()
settle(10)
fit.plot_var.set(False)
linear = [model.code for model in aplot.FIT_MODELS].index("linear") \
    if "linear" in [model.code for model in aplot.FIT_MODELS] else 0
fit.method_list.selection_clear(0, "end")
fit.method_list.selection_set(linear)
fit._method_chosen()
settle(4)
results = fit.run_fit()
settle(6)
check(results and abs(results[0]["params"][0] - 2.0) < 1e-6,
      f"a slope of 2 per day {results and results[0]['params']}")
fitted = app.tables[-1].df
check(aplot.date_number(fitted.iloc[0, 0]) is not None,
      f"the fitted curve at its dates ({fitted.iloc[0, 0]})")
fit.destroy()
settle(2)

# -- 6. Excel --------------------------------------------------------------------
book = os.path.join(HOME, "dates.xlsx")
pd.DataFrame({"When": pd.to_datetime(["2024-03-01", "2024-03-08"]),
              "V": [1, 2]}).to_excel(book, index=False)
app.new_graph()
settle(3)
app.import_files([book])
settle(4)
check(list(app.table.df["When"]) == ["2024-03-01", "2024-03-08"],
      f"Excel dates as texts {list(app.table.df['When'])}")

# -- 7. saved and opened again; the matplotlib script ---------------------------------
plot = app.open_plot("line")
settle(8)
graph = os.path.join(HOME, "dates.aplt")
app.save_project(graph, quiet=True)
script = os.path.join(HOME, "dates_script.py")
with open(script, "w", encoding="utf-8") as handle:
    handle.write(plot.to_script())
app.new_graph()
settle(3)
app.load_project(graph)
settle(10)
again = app.open_windows()[0]
check(again.axis_is_date("x") and tick_texts(again), "opened again: dates")
picture = os.path.join(HOME, "script.png")
run = subprocess.run([sys.executable, script], capture_output=True,
                     text=True, cwd=HOME, timeout=120,
                     env={**os.environ, "MPLBACKEND": "Agg"})
source = open(script, encoding="utf-8").read()
check("ConciseDateFormatter" in source and "AutoDateLocator" in source,
      "the script writes dates at the ticks")
check(run.returncode == 0 or "Traceback" not in run.stderr,
      f"the script runs {run.stderr[-300:]}")

check(not errors, f"no Tk errors {errors[:3]}")
print("FAILED:" if failures else "ALL PASSED", *failures, sep="\n  ")
root.destroy()
sys.exit(1 if failures else 0)
