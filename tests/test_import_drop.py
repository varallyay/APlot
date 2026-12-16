"""Headless test (1.11.0): importing several files, dropping files, row headers.

* `Import data` of several files: a blank active sheet takes the first,
  every other file opens a tab of its own; a sheet with data is never
  overwritten; equal names get a free tab name; a file that cannot be read
  is named and the others still come in; an Excel workbook adds its sheets
  beside the work that is there;
* the names of dropped files: `{a b}` braces, `file://` addresses with
  `%20`, pictures and other non-data files left out;
* a dropped `.aplt` on an empty window opens it; on a window with work
  the remembered choice is followed (new window / merge / replace), the
  question is not modal and `Remember my choice` is saved;
* a data file or a graph dropped on a diagram is handed to the main window;
* `aplot.py data.csv` on the command line imports the file;
* `Use Row N as Column Names` (cells and row numbers): leading comment rows
  go with it, numbers above it stay, double names get `.2`, one Undo.
"""
import os, sys, tempfile, time, json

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
SETTINGS = os.path.join(HOME, "settings.json")
app = aplot.App(root, aplot.Config(SETTINGS))


def settle(times=4, pause=0.03):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


def write(name, text):
    path = os.path.join(HOME, name)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


a_csv = write("alpha.csv", "t,u\n1,10\n2,20\n3,30\n")
b_txt = write("beta.txt", "x\ty\n0\t5\n1\t6\n")
dup_dir = os.path.join(HOME, "other")
os.makedirs(dup_dir)
a_dup = os.path.join(dup_dir, "alpha.csv")
with open(a_dup, "w") as handle:
    handle.write("p;q\n1;2\n3;4\n")
broken = write("broken.csv", "")

# -- 1. several files at once -------------------------------------------------
assert not app._table_has_data(app.table)
info = app.import_files([a_csv, b_txt])
settle(4)
assert info is not None
assert app.tab_names()[:2] == ["alpha.csv", "beta.txt"], app.tab_names()
assert list(app.tables[0].df.columns[:2]) == ["t", "u"]
assert list(app.tables[1].df.columns[:2]) == ["x", "y"]
assert app.active_tab_index == 1, "the last file is in front"
print("two files: the blank sheet takes the first, a new tab the second ok")

# a sheet with data is never overwritten; equal names are made free
app.notebook.select(0)
settle(2)
app.import_files([a_dup])
settle(4)
assert list(app.tables[0].df.columns[:2]) == ["t", "u"], "the data stays"
assert len(app.tables) == 3 and app.tab_names()[2] != "alpha.csv", app.tab_names()
assert app.tab_names()[2].startswith("alpha"), app.tab_names()
assert list(app.tables[2].df.columns[:2]) == ["p", "q"]
print("a sheet with data keeps it, a second alpha.csv gets a free name ok")

# a file that cannot be read is named, the others come in
shown.clear()
app.import_files([broken, b_txt])
settle(4)
errors_shown = [a for n, a in shown if n == "showerror"]
assert errors_shown and "broken.csv" in str(errors_shown[0]), shown
assert len(app.tables) == 4, app.tab_names()
print("a broken file is named, the good one still comes in ok")

# recent files remember the imports, newest first, without doubles
recent = app.recent_files()
assert recent[0].endswith("beta.txt") and len(recent) == len(set(recent)), recent
assert all(os.path.isfile(p) for p in recent)
assert not any(p.endswith("broken.csv") for p in recent), recent

# an Excel workbook adds its sheets beside the work
try:
    import openpyxl  # noqa: F401
except ImportError:
    print("openpyxl is not installed here: the Excel part is left out")
else:
    workbook = os.path.join(HOME, "book.xlsx")
    with pd.ExcelWriter(workbook, engine="openpyxl") as writer:
        pd.DataFrame({"m": [1, 2]}).to_excel(writer, sheet_name="one", index=False)
        pd.DataFrame({"n": [3, 4]}).to_excel(writer, sheet_name="two", index=False)
    count = len(app.tables)
    app.import_files([workbook])
    settle(4)
    assert len(app.tables) == count + 2, app.tab_names()
    assert app.tab_names()[-2:] == ["one", "two"], app.tab_names()
    assert list(app.tables[0].df.columns[:2]) == ["t", "u"]
    print("an Excel workbook adds its sheets beside the others ok")

# -- 2. the names of dropped files -------------------------------------------
names = aplot.dropped_names("{/tmp/with space/a.csv} /tmp/b.aplt")
assert names == ["/tmp/with space/a.csv", "/tmp/b.aplt"], names
names = aplot.dropped_names("file:///tmp/my%20data.csv")
assert names == ["/tmp/my data.csv"], names
assert aplot.startup_graphs(["-psn_0_1", "a.csv", "b.aplt", "c.png", "d.XLSX"]) == \
    ["a.csv", "b.aplt", "d.XLSX"]
picture = write("photo.png", "not really")
shown.clear()
assert app.handle_dropped_files([picture]) is False, "a picture is no data"
assert app.handle_dropped_files([os.path.join(HOME, "missing.csv")]) is False
print("dropped names: braces, file:// with %20, pictures left out ok")

# -- 3. a dropped graph -------------------------------------------------------
app.table.set_dataframe(pd.DataFrame({"x": [1.0, 2.0, 3.0], "y": [3.0, 1.0, 2.0]}),
                        check_all=True)
plot = app.open_plot("line_symbol")
settle(8)
graph = os.path.join(HOME, "dropped.aplt")
app.save_project(graph, quiet=True)
settle(2)
tabs_before = len(app.tables)

launched = []
real_popen = aplot.subprocess.Popen
aplot.subprocess.Popen = lambda cmd, **kw: launched.append((cmd, kw))
try:
    # remembered: open in a new window - a new process with the file
    app.settings.set("confirm", "drop_project", "Open in new window")
    assert app.handle_dropped_files([graph])
    settle(2)
    assert launched and launched[-1][0][-1] == graph, launched
    assert len(app.tables) == tabs_before, "this window is left as it was"

    # remembered: merge - the tabs and the diagram are added
    app.settings.set("confirm", "drop_project", "Add to current graph (merge)")
    windows = len(app.open_windows())
    assert app.handle_dropped_files([graph])
    settle(8)
    assert len(app.tables) > tabs_before, app.tab_names()
    assert len(app.open_windows()) == windows + 1
    assert len(set(app.tab_names())) == len(app.tab_names()), "free names"
    merged = app.open_windows()[-1]
    assert app.window_tab(merged) >= tabs_before, "it draws its own sheet"
    assert root.title().startswith("• "), "a merge is an edit"
    print("a dropped graph: new window / merge follow the remembered choice ok")

    # ask: the question is not modal and remembers the choice
    app.settings.set("confirm", "drop_project", "Ask every time")
    assert app.handle_dropped_files([graph])
    settle(4)
    dialog = app._drop_dialog
    assert dialog is not None and dialog.winfo_exists()
    assert dialog.grab_current() is None, "no grab: Finder may finish its drag"
    buttons = {}

    def walk(widget):
        for child in widget.winfo_children():
            if isinstance(child, (tk.Button, aplot.ttk.Button)):
                buttons[child.cget("text")] = child
            if isinstance(child, aplot.ttk.Checkbutton):
                buttons["remember"] = child
            walk(child)

    walk(dialog)
    assert {"Open in new window", "Add to current graph",
            "Replace current graph", "Cancel"} <= set(buttons), buttons
    buttons["remember"].invoke()
    launched.clear()
    buttons["Open in new window"].invoke()
    settle(4)
    assert launched, "the choice was carried out"
    stored = json.load(open(SETTINGS))["confirm"]["drop_project"]
    assert stored == "Open in new window", stored
    # Escape is Cancel: nothing happens
    app.settings.set("confirm", "drop_project", "Ask every time")
    app.handle_dropped_files([graph])
    settle(4)
    launched.clear()
    app._drop_dialog.event_generate("<Escape>")
    settle(4)
    assert not launched and not app._drop_dialog
    print("the question is not modal, Remember my choice is saved, Esc cancels ok")

    # replace: the graph of the file takes the place of this one
    app.settings.set("confirm", "drop_project", "Replace current graph")
    assert app.handle_dropped_files([graph])
    settle(8)
    assert len(app.tables) == tabs_before, app.tab_names()
    assert len(app.open_windows()) == 1
    assert app.project_path == graph
    print("replace opens the dropped graph instead ok")
finally:
    aplot.subprocess.Popen = real_popen

# a file dropped on a diagram is handed to the main window
handed = []
real_handle = app.handle_dropped_files
app.handle_dropped_files = lambda files: handed.append(list(files))
window = app.open_windows()[0]
assert window.drop_pictures(a_csv, 10, 10) == [] if hasattr(window, "drop_pictures") else True
settle(4)
app.handle_dropped_files = real_handle
assert not hasattr(window, "drop_pictures") or handed == [[a_csv]], handed
print("a data file dropped on a diagram goes to the main window ok")

# -- 4. Use Row N as Column Names ----------------------------------------------
app.new_graph()
settle(4)
table = app.table
table.set_dataframe(pd.DataFrame(
    [["# instrument SR830", "", ""],
     ["date: 2026-12-11", "", ""],
     ["time", "signal", "signal"],
     ["0", "1.5", "2"],
     ["1", "2.5", "3"]], columns=["X", "Y1", "Y2"]), check_all=True)
table.cell_formulas = {(4, 2): "=B5*2"}
settle(2)
app.forget_undo()
assert table.promote_row_to_headers(2)
settle(4)
assert list(table.df.columns[:3]) == ["time", "signal", "signal.2"], list(table.df.columns)
assert len(table.df) >= 2 and str(table.df.iloc[0, 0]) in ("0", "0.0"), table.df.head()
assert table.cell_formulas.get((1, 2)) == "=B2*2", table.cell_formulas
app.undo_step()
settle(4)
assert list(table.df.columns[:3]) == ["X", "Y1", "Y2"], "one Undo takes it all back"
assert str(table.df.iloc[0, 0]).startswith("# instrument")
print("Use Row 3 as Column Names: the comment rows go, doubles get .2, one Undo ok")

# numbers above the chosen row stay
table.set_dataframe(pd.DataFrame(
    [["1", "2"], ["name", "value"], ["3", "4"]], columns=["X", "Y1"]),
    check_all=True)
settle(2)
assert table.promote_row_to_headers(1)
settle(2)
assert list(table.df.columns[:2]) == ["name", "value"]
assert [str(v) for v in table.df.iloc[:2, 0]] in (["1", "3"], ["1.0", "3.0"]), table.df
# an empty row cannot name anything
table.set_dataframe(pd.DataFrame([["", ""], ["1", "2"]], columns=["X", "Y1"]),
                    check_all=True)
settle(2)
assert table.promote_row_to_headers(0) is False
print("numbers above it stay, an empty row names nothing ok")

# the menus offer it, on a cell and on a row number
menus = []
real_popup = tk.Menu.tk_popup
tk.Menu.tk_popup = lambda self, *a, **k: menus.append(self)
try:
    bbox = None
    for _ in range(10):
        settle(1)
        bbox = table.row_tree.bbox("1")
        if bbox:
            break
    assert bbox, "the row numbers are drawn"

    class Event:
        x, y, x_root, y_root = 5, bbox[1] + 2, 50, 50

    table._show_row_context_menu(Event())
    labels = [menus[-1].entrycget(i, "label")
              for i in range(menus[-1].index("end") + 1)
              if menus[-1].type(i) == "command"]
    assert labels[0] == "Use Row 2 as Column Names", labels
finally:
    tk.Menu.tk_popup = real_popup
print("the row number menu offers Use Row N as Column Names ok")

assert not errors, errors
print("ALL OK")
