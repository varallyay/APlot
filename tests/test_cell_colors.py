"""Headless test (1.9.0): the paint bucket colours cells, and the delete
column button deletes every selected column.

The bucket stands under the add-row button, the `#` button beside it; it colours the selected cells in
pale yellow to begin with, its arrow opens a list of pale colours (and
`No color`), and pressed again on cells of its colour it takes the colour
away.  The colours move with their rows and columns, Undo takes the step
back and the `.aplt` file keeps them.  The delete column button deletes as
many columns as the block touches - in one step, with their formulas,
left out cells and colours - as the delete row button does with rows.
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


def shown_labels(table):
    return [label for label in table._excluded_labels if label.winfo_ismapped()]


x = np.arange(1.0, 11.0)
app.table.set_dataframe(pd.DataFrame({"x": x, "y": 2 * x, "z": x ** 2,
                                      "w": x + 1}), check_all=True)
settle(6)
table = app.table
YELLOW = aplot.CELL_COLOR_DEFAULT

# -- 1. the button: beside the # button, pale colours, yellow first ------------
assert len(aplot.CELL_COLORS) == 8
assert aplot.CELL_COLORS[0][0] == "Yellow" and YELLOW == aplot.CELL_COLORS[0][1]
for _name, code in aplot.CELL_COLORS:      # pale: light and not too vivid
    r, g, b = (int(code[i:i + 2], 16) / 255 for i in (1, 3, 5))
    assert min(r, g, b) > 0.6 and max(r, g, b) - min(r, g, b) < 0.4, code
button = app.paint_btn
assert button.winfo_ismapped()
assert app.cell_color == YELLOW
# under the add-row button, the # button right of it (since 1.10.0)
assert abs(button.winfo_rootx() - app.add_row_btn.winfo_rootx()) <= 1
assert button.winfo_rooty() > app.add_row_btn.winfo_rooty()
gap = app.exclude_btn.winfo_rootx() - (button.winfo_rootx()
                                       + button.winfo_width())
assert 0 <= gap <= 12, gap
assert abs(button.winfo_rooty() - app.exclude_btn.winfo_rooty()) <= 1
assert "⏷" in button.cget("text"), "the arrow of the colour list"
assert "Color the selected cells (yellow)" in button.tooltip.text
menu = app._show_cell_color_menu(popup=False)
labels = [menu.entrycget(i, "label") for i in range(menu.index("end") + 1)]
assert labels == [name for name, _c in aplot.CELL_COLORS] + ["No color"], labels
print("the bucket stands beside #, with its list of pale colours ok")

# -- 2. colouring a block, and taking the colour away again --------------------
table.block = (1, 1, 2, 2)
assert app.paint_selected_cells() == "colored"
settle(3)
assert table.cell_colors == {(r, c): YELLOW for r in (1, 2) for c in (1, 2)}
assert table.df.iat[1, 1] == 4.0, "the value stays"
table.select_cell(5, 0)
settle(3)
shown = shown_labels(table)
assert len(shown) == 4, len(shown)
texts = sorted(one.cget("text") for one in shown)
assert texts == sorted(["4.0", "6.0", "4.0", "9.0"]), texts
assert all(one.cget("background").lower() == YELLOW for one in shown)
font = aplot.tkfont.Font(font=shown[0].cget("font"))
assert font.actual("slant") == "roman"
box = table.tree.bbox("1", "#2")
first = [one for one in shown if abs(one.winfo_y() - box[1]) <= 1
         and abs(one.winfo_x() - box[0]) <= 1]
assert first, "a label lies on its cell"
# a click on it reaches the cell under it
label = first[0]
middle = (label.winfo_width() // 2, label.winfo_height() // 2)
label.event_generate("<ButtonPress-1>", x=middle[0], y=middle[1])
label.event_generate("<ButtonRelease-1>", x=middle[0], y=middle[1])
settle(2)
assert tuple(table.cursor) == (1, 1), table.cursor
# the button again: every cell of the block has the colour -> it goes
table.block = (1, 1, 2, 2)
assert app.paint_selected_cells() == "cleared"
assert not table.cell_colors
settle(2)
assert not shown_labels(table)
# part of a block coloured: the button colours all of it
table.block = (1, 1, 1, 1)
app.paint_selected_cells()
table.block = (1, 1, 2, 1)
assert app.paint_selected_cells() == "colored"
assert table.cell_colors == {(1, 1): YELLOW, (2, 1): YELLOW}
# empty cells take a colour as well
table.df.iat[9, 3] = ""
table.block = (9, 3, 9, 3)
assert app.paint_selected_cells() == "colored"
assert (9, 3) in table.cell_colors
table.block = (9, 3, 9, 3)
app.paint_selected_cells()
print("the bucket colours a block, and takes the colour away ok")

# -- 3. another colour from the list; No color; with values left out -----------
GREEN = dict(aplot.CELL_COLORS)["Green"]
table.block = (4, 2, 4, 2)
assert app.choose_cell_color(GREEN) == "colored"
assert app.cell_color == GREEN and table.cell_colors[(4, 2)] == GREEN
assert "(green)" in button.tooltip.text
table.block = (4, 2, 4, 2)
assert app.choose_cell_color(GREEN) is None, "chosen again: it stays"
assert table.cell_colors[(4, 2)] == GREEN
table.block = (1, 1, 4, 2)
assert app.paint_selected_cells(color=None) == "cleared"
assert not table.cell_colors
# a coloured value left out: grey italic #value on its colour
table.block = (3, 1, 3, 1)
app.paint_selected_cells()
table.select_cell(3, 1)
app.toggle_exclusion()
table.select_cell(7, 0)
settle(3)
shown = shown_labels(table)
assert len(shown) == 1 and shown[0].cget("text") == "#8.0", \
    [one.cget("text") for one in shown]
assert shown[0].cget("background").lower() == GREEN
assert aplot.tkfont.Font(font=shown[0].cget("font")).actual("slant") == "italic"
table.select_cell(3, 1)
app.toggle_exclusion()
# the colours mean nothing to the diagrams and the analysis
frame = table.analysis_frame()
assert frame.iat[3, 1] == 8.0
print("colours from the list, No color, a coloured value left out ok")

# -- 4. they move with their rows and columns; Undo; the saved graph -----------
table.cell_colors = {(4, 1): YELLOW}
table.insert_row(2, focus=False)
assert table.cell_colors == {(5, 1): YELLOW}, table.cell_colors
table.delete_row(0)
assert table.cell_colors == {(4, 1): YELLOW}, table.cell_colors
table.insert_column("new", at=0)
assert table.cell_colors == {(4, 2): YELLOW}, table.cell_colors
table.remove_column("new")
assert table.cell_colors == {(4, 1): YELLOW}, table.cell_colors
value = table.df.iat[4, 1]
table.sort_column(1, ascending=False)        # the colour follows its value
(row, col), = table.cell_colors
assert col == 1 and table.df.iat[row, 1] == value and row != 4, (row, value)
table.cell_colors = {(4, 1): YELLOW}
settle(2)
app.forget_undo()
table.block = (6, 2, 6, 2)
app.choose_cell_color(dict(aplot.CELL_COLORS)["Pink"])
assert (6, 2) in table.cell_colors
app.undo_step()
settle(4)
table = app.table
assert table.cell_colors == {(4, 1): YELLOW}, table.cell_colors
document = app.project_document()
assert document["tabs"][0]["cell_colors"] == [[4, 1, YELLOW]], \
    document["tabs"][0].get("cell_colors")
path = os.path.join(HOME, "kept.aplt")
app.save_project(path, quiet=True)
table.cell_colors = {}
app.load_project(path)
settle(10)
table = app.table
assert table.cell_colors == {(4, 1): YELLOW}, table.cell_colors
assert len(shown_labels(table)) == 1
# a new sheet of numbers starts without colours
table.set_dataframe(pd.DataFrame({"a": [1, 2]}))
assert not table.cell_colors
print("they move with rows and columns, Undo, a saved graph ok")

# -- 5. the delete column button deletes every selected column ----------------
assert app.delete_column_btn.tooltip.text == "Delete the selected column(s)"
assert app.delete_row_btn.tooltip.text == "Delete the selected row(s)"
table.set_dataframe(pd.DataFrame({"A": x, "B": 2 * x, "C": 3 * x, "D": 4 * x,
                                  "E": 5 * x}), check_all=True)
settle(4)
table.cell_formulas[(0, 4)] = "=A1+D1"
table.cell_formulas[(1, 4)] = "=B1"
table.cell_colors = {(2, 3): YELLOW, (2, 1): YELLOW}
table.excluded = {(3, 4)}
table.recalculate_all()
app.forget_undo()
table.block = (2, 1, 5, 2)          # B and C
asked.clear()
assert app.delete_column()
assert list(table.df.columns) == ["A", "D", "E"], list(table.df.columns)
assert any("2 columns" in str(one) for one in asked), asked
assert table.cell_formulas == {(0, 2): "=A1+B1", (1, 2): "=#REF!"}, \
    table.cell_formulas
assert table.cell_colors == {(2, 1): YELLOW}, table.cell_colors
assert table.excluded == {(3, 2)}, table.excluded
assert table.df.iat[0, 2] == 5.0, table.df.iat[0, 2]
settle(2)
app.undo_step()                     # one step brings both back
settle(4)
table = app.table
assert list(table.df.columns) == ["A", "B", "C", "D", "E"], list(table.df.columns)
assert table.cell_colors == {(2, 3): YELLOW, (2, 1): YELLOW}
# one cell: its column alone
table.select_cell(0, 3)
assert app.delete_column()
assert list(table.df.columns) == ["A", "B", "C", "E"]
# every column selected: one must stay
table.block = (0, 0, 0, 3)
asked.clear()
assert not app.delete_column()
assert list(table.df.columns) == ["A", "B", "C", "E"]
# the menu of a heading inside a block of columns offers them all
table.block = (0, 1, 3, 2)
assert table.remove_columns(["B", "C"])
assert list(table.df.columns) == ["A", "E"]
print("the delete column button deletes every selected column ok")

assert not errors, errors
print("ALL OK")
