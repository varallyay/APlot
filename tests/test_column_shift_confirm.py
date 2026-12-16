"""Headless test (1.9.3): whole columns grown with Shift+arrow stay at the
top of the sheet, and the questions of the sheet can be switched off.

Shift+Right on a selected column took the neighbouring column too, but
the sheet jumped to its last row (the end of the block).  Now whole
columns grown sideways keep the rows on the screen, and whole rows grown
up or down keep the columns.  The questions before a step Undo can take
back - deleting rows, deleting columns - have a "Don't ask
me again" box; ticked, the step is done at once from then on, and
`Settings > Questions` asks again.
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

errors = []
root = tk.Tk()
root.report_callback_exception = lambda kind, value, tb: errors.append(value)
root.geometry("900x600+20+40")
settings_path = os.path.join(HOME, "settings.json")
app = aplot.App(root, aplot.Config(settings_path))


def settle(times=4, pause=0.03):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


rows = 300
frame = pd.DataFrame({name: np.arange(rows, dtype=float) + k
                      for k, name in enumerate(["X", "A", "B", "C", "D", "E",
                                                "F", "G"])})
app.table.set_dataframe(frame, check_all=True)
settle(6)
table = app.table

# -- 1. Shift+Right on a whole column: the sheet stays at the top --------------
table.tree.yview_moveto(0.0)
table._on_letter_click(1)
settle(3)
assert table.covers_whole_columns()
assert table.tree.yview()[0] == 0.0
table.extend_block(0, 1)                       # Shift+Right
settle(3)
assert table.block_bounds() == (0, 1, rows - 1, 2), table.block_bounds()
assert table.tree.yview()[0] == 0.0, table.tree.yview()
table.extend_block(0, 1)
table.extend_block(0, -1)                      # Shift+Left takes one back
settle(3)
assert table.block_bounds() == (0, 1, rows - 1, 2), table.block_bounds()
assert table.tree.yview()[0] == 0.0, table.tree.yview()
# from the middle of the sheet it stays in the middle too
table.tree.yview_moveto(0.5)
settle(2)
middle = table.tree.yview()[0]
table._on_letter_click(4)
table.extend_block(0, 1)
settle(3)
assert abs(table.tree.yview()[0] - middle) < 1e-9, (middle, table.tree.yview())
# an ordinary block still follows its end down the sheet
table.tree.yview_moveto(0.0)
table.select_cell(0, 1)
for _ in range(60):
    table.extend_block(1, 0)
settle(3)
assert table.tree.yview()[0] > 0.0, "the sheet follows a growing block"
print("Shift+arrow on whole columns stays at the rows on the screen ok")

# -- 2. the question window: Don't ask me again ---------------------------------
assert aplot.messagebox.askyesno is aplot._TK_ASKYESNO
assert app.settings.get("confirm", "delete_columns") is True
seen = []


def answer(tick, press="Yes", tries=60):
    """Find the question window, tick its box (or not) and press a button."""
    def look(left=tries):
        windows = [w for w in root.winfo_children()
                   if isinstance(w, tk.Toplevel) and w.winfo_viewable()]
        if not windows:
            if left:
                root.after(50, lambda: look(left - 1))
            else:
                errors.append("no question window")
            return
        window = windows[-1]
        seen.append(window.title())
        widgets = []
        stack = [window]
        while stack:
            one = stack.pop()
            widgets.append(one)
            stack.extend(one.winfo_children())
        texts = [w.cget("text") for w in widgets
                 if isinstance(w, aplot.ttk.Label)]
        seen.append(" ".join(texts))
        if tick:
            box = [w for w in widgets if isinstance(w, aplot.ttk.Checkbutton)][0]
            box.invoke()
        button = [w for w in widgets if isinstance(w, aplot.ttk.Button)
                  and w.cget("text") == press][0]
        button.invoke()
    root.after(80, look)


table.block = (0, 2, 5, 3)                       # B and C
answer(tick=False, press="No")
assert not app.delete_column()
assert list(table.df.columns) == list(frame.columns), "No: nothing deleted"
assert seen[0] == "Delete columns" and "2 columns" in seen[1], seen
assert app.settings.get("confirm", "delete_columns") is True
table.block = (0, 2, 5, 3)
answer(tick=True, press="Yes")
assert app.delete_column()
assert "B" not in table.df.columns and "C" not in table.df.columns
assert app.settings.get("confirm", "delete_columns") is False
stored = json.load(open(settings_path))
assert stored["confirm"]["delete_columns"] is False, stored.get("confirm")
# from now on: no window, the columns go at once
seen.clear()
table.block = (0, 2, 5, 3)
assert app.delete_column()
settle(4)
assert not seen, seen
assert list(table.df.columns) == ["X", "A", "F", "G"], list(table.df.columns)
# ... and Undo takes it back
app.undo_step()
settle(4)
table = app.table
assert list(table.df.columns) == ["X", "A", "D", "E", "F", "G"], \
    list(table.df.columns)
# the question for rows keeps asking until it is switched off itself
table.block = (0, 1, 3, 1)
answer(tick=True, press="Yes")
app.delete_row()
settle(2)
assert seen and seen[0] == "Delete rows", seen
assert app.settings.get("confirm", "delete_rows") is False
print("Don't ask me again switches one question off ok")

# -- 3. Settings > Questions turns them on again --------------------------------
dialog = aplot.SettingsDialog(root, app.settings)
settle(4)
pages = [dialog.notebook.tab(i, "text") for i in dialog.notebook.tabs()]
assert "Questions" in pages, pages
assert ("confirm", "delete_columns") in dialog._getters or \
    any("delete_columns" in str(key) for key in dialog._getters), \
    list(dialog._getters)[:5]
dialog.close()
app.settings.set("confirm", "delete_columns", True)
seen.clear()
table.block = (0, 2, 3, 2)
answer(tick=False, press="No")
assert not app.delete_column()
assert seen and seen[0] == "Delete column", seen
# a script (or a test) that answers the questions itself still does
aplot.messagebox.askyesno = lambda *a, **k: True
table.block = (0, 2, 3, 2)
assert app.delete_column()
print("Settings > Questions, and a replaced question window ok")

assert not errors, errors
print("ALL OK")
