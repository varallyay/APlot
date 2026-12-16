"""Headless test (1.10.0): the two sort buttons after the column tools.

`Sort increasing` (an arrow down beside 1 over 9) and `Sort decreasing`
(9 over 1) put the rows of the sheet in order.  With one cell selected the
whole sheet is sorted by the first (X) column; with a block of several rows
only those rows, by the column of the block (the one it was started from);
whole rows are sorted by X.  Whole rows move, so X stays with its Y values;
numbers come first, then words, and empty cells stay at the bottom both
ways.  Formulas, left out values and colours go with their rows, the
references of the formulas follow the values they read, and one Undo step
takes the sort back.
"""
import os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
import numpy as np
import pandas as pd
import aplot

asked = []
for name in ("showinfo", "showwarning", "showerror"):
    setattr(aplot.messagebox, name, lambda *a, **k: asked.append(a))
aplot.messagebox.askyesno = lambda *a, **k: asked.append(a) or True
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


def column(table, index):
    return ["" if aplot.DataTable._blank(v) else v
            for v in table.df.iloc[:, index].tolist()]


def numbers(table, index):
    return [None if aplot.DataTable._blank(v) else float(v)
            for v in table.df.iloc[:, index].tolist()]


# -- 0. the formula references follow their rows --------------------------
moved = {3: 5, 5: 3}
assert aplot.remap_formula_rows("=A3*2", moved) == "=A5*2"
assert aplot.remap_formula_rows("=$A$3+B5", moved) == "=$A$5+B3"
assert aplot.remap_formula_rows("=A4", moved) == "=A4"           # not moved
assert aplot.remap_formula_rows("=SUM(A1:A10)", moved) == "=SUM(A1:A10)"
assert aplot.remap_formula_rows("=SUM(A3 : A5)", moved) == "=SUM(A3 : A5)"
assert aplot.remap_formula_rows("=log10(A3)", moved) == "=log10(A5)"
assert aplot.remap_formula_rows("=A3", {}) == "=A3"
print("formula references follow their rows ok")

# -- 1. the buttons: in the first row, after the column tools -----------
x = [3.0, 1.0, 5.0, 2.0, 4.0]
frame = pd.DataFrame({"x": x, "y": [30.0, 10.0, 50.0, 20.0, 40.0],
                      "z": ["c", "a", "e", "b", "d"]})
app.table.set_dataframe(frame, check_all=True)
settle(6)
table = app.table
up, down = app.sort_increasing_btn, app.sort_decreasing_btn
assert app.sort_buttons == [up, down]
for button in (up, down, app.delete_column_btn):
    assert button.winfo_ismapped(), button
assert up.master is app.delete_column_btn.master       # the first row
assert abs(up.winfo_rooty() - app.delete_column_btn.winfo_rooty()) <= 2
column_end = app.delete_column_btn.winfo_x() + app.delete_column_btn.winfo_width()
assert column_end <= up.winfo_x() <= column_end + 16, (column_end, up.winfo_x())
assert down.winfo_x() >= up.winfo_x() + up.winfo_width()
assert down.winfo_x() + down.winfo_width() <= app.settings_btn.winfo_x()
if aplot.Image is not None:
    assert str(up.cget("image")) and str(down.cget("image"))
    for name in ("sort_increasing", "sort_decreasing"):
        assert aplot.file_tool_icon(name) is not None, name
print("the sort buttons stand after the column tools ok")

# -- 2. one cell selected: the whole sheet by X ---------------------------
table.select_cell(2, 1)                 # a cell of y: still sorted by X
app.forget_undo()
assert app.sort_sheet(True) == "sorted"
settle()
assert numbers(table, 0) == [1, 2, 3, 4, 5], numbers(table, 0)
assert numbers(table, 1) == [10, 20, 30, 40, 50]    # Y went with its X
assert column(table, 2) == ["a", "b", "c", "d", "e"]
assert "Sorted the sheet by 'x' (increasing)" in \
    table.status_label.cget("text"), table.status_label.cget("text")
assert table.block_bounds() == (2, 1, 2, 1)         # the selection stays
assert len(app.undo.done) == 1, len(app.undo.done)  # one step
assert app.sort_sheet(True) == "unchanged"          # nothing to do
assert len(app.undo.done) == 1
assert "already in increasing order" in table.status_label.cget("text")
assert app.sort_sheet(False) == "sorted"
assert numbers(table, 0) == [5, 4, 3, 2, 1]
assert numbers(table, 1) == [50, 40, 30, 20, 10]
assert len(app.undo.done) == 2
app.undo_step()
settle()
assert numbers(table, 0) == [1, 2, 3, 4, 5]
app.undo_step()
settle()
assert numbers(table, 0) == x, numbers(table, 0)
print("one cell: the whole sheet by X, one Undo step each ok")

# -- 3. empty cells stay at the bottom, words after the numbers ----------
mixed = pd.DataFrame({"x": [2.0, "", "b", 1.0, "a", "", 3.0],
                      "y": [20.0, 99.0, 0.5, 10.0, 0.25, "", 30.0]})
table.set_dataframe(mixed, check_all=True)
settle()
table.select_cell(0, 0)
assert table.sort_selection(True) == "sorted"
assert column(table, 0) == [1.0, 2.0, 3.0, "a", "b", "", ""], column(table, 0)
assert column(table, 1) == [10.0, 20.0, 30.0, 0.25, 0.5, 99.0, ""]
assert table.sort_selection(False) == "sorted"
assert column(table, 0) == [3.0, 2.0, 1.0, "b", "a", "", ""], column(table, 0)
assert column(table, 1) == [30.0, 20.0, 10.0, 0.5, 0.25, 99.0, ""]
# numbers written as text are numbers too
table.set_dataframe(pd.DataFrame({"x": ["10", "9", "100", "-1"]}))
table.select_cell(0, 0)
assert table.sort_selection(True) == "sorted"
assert column(table, 0) == ["-1", "9", "10", "100"], column(table, 0)
print("numbers, then words, then empty cells ok")

# -- 4. a block: only its rows, by its column ----------------------------
table.set_dataframe(pd.DataFrame({
    "x": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
    "y": [9.0, 8.0, 3.0, 1.0, 2.0, 7.0],
    "z": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]}), check_all=True)
settle()
table.select_block(1, 1, 4, 1, anchor=(1, 1), cursor=(4, 1))   # y, rows 2-5
assert table.sort_plan() == ([1, 2, 3, 4], 1)
assert app.sort_sheet(True) == "sorted"
assert numbers(table, 1) == [9, 1, 2, 3, 8, 7], numbers(table, 1)
assert numbers(table, 0) == [1, 4, 5, 3, 2, 6], numbers(table, 0)
assert "Sorted rows 2-5 by 'y'" in table.status_label.cget("text")
# a block over two columns: the one it was started from
table.select_block(0, 0, 5, 1, anchor=(0, 1), cursor=(5, 0))
assert table.sort_plan() == ([0, 1, 2, 3, 4, 5], 1)
# whole rows: by X
table.select_block(0, 0, 5, 2, anchor=(0, 1), cursor=(5, 2))
assert table.sort_plan() == ([0, 1, 2, 3, 4, 5], 0)
assert table.sort_selection(False) == "sorted"
assert numbers(table, 0) == [6, 5, 4, 3, 2, 1], numbers(table, 0)
# a whole column picked by its letter: every row, by that column
table.select_whole_columns(1)
assert table.sort_plan() == ([0, 1, 2, 3, 4, 5], 1)
print("a block: its rows by its column; whole rows by X ok")

# -- 5. formulas, left out values and colours go with their rows ---------
table.set_dataframe(pd.DataFrame({
    "x": [3.0, 1.0, 2.0, ""], "y": [30.0, 10.0, 20.0, ""],
    "z": ["", "", "", ""], "w": ["", "", "", ""]}), check_all=True)
table.cell_formulas[(0, 2)] = "=A1*2"      # in its own row
table.cell_formulas[(1, 2)] = "=A2*2"
table.cell_formulas[(2, 2)] = "=A3*2"
table.cell_formulas[(0, 3)] = "=B2"        # another row: 10
table.cell_formulas[(3, 3)] = "=SUM(A1:A3)"
table.recalculate_all()
table.excluded = {(0, 1)}                  # y = 30 left out
table.cell_colors = {(1, 0): "#fff1a6"}    # x = 1 coloured
before = (float(table.df.iat[0, 3]), float(table.df.iat[3, 3]))
assert before == (10.0, 6.0), before
table.select_cell(0, 0)
assert table.sort_selection(True) == "sorted"
assert numbers(table, 0)[:3] == [1, 2, 3], numbers(table, 0)
assert numbers(table, 2)[:3] == [2, 4, 6], numbers(table, 2)
assert table.cell_formulas[(0, 2)] == "=A1*2"
assert table.cell_formulas[(2, 2)] == "=A3*2"
assert table.cell_formulas[(2, 3)] == "=B1", table.cell_formulas
assert float(table.df.iat[2, 3]) == 10.0      # still reads the same value
assert table.cell_formulas[(3, 3)] == "=SUM(A1:A3)"
assert float(table.df.iat[3, 3]) == 6.0
assert table.excluded == {(2, 1)}, table.excluded
assert table.cell_colors == {(0, 0): "#fff1a6"}, table.cell_colors
print("formulas, left out values and colours follow their rows ok")

# -- 6. the heading menu: empty rows stay at the bottom too --------------
table.set_dataframe(pd.DataFrame({"x": [2.0, "", 1.0, ""],
                                  "y": [20.0, "", 10.0, ""]}), check_all=True)
assert table.sort_column(0, ascending=True) == "sorted"
assert column(table, 0) == [1.0, 2.0, "", ""], column(table, 0)
assert table.sort_column(0, ascending=False) == "sorted"
assert column(table, 0) == [2.0, 1.0, "", ""], column(table, 0)
# one row, or nothing at all: nothing to sort
table.set_dataframe(pd.DataFrame({"x": [1.0]}))
table.select_cell(0, 0)
assert table.sort_selection(True) is None
assert table.status_label.cget("text") == "Nothing to sort"
print("the heading menu sorts the same way ok")

assert not errors, errors
print("ALL OK")
