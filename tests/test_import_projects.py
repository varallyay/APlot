"""Headless test: `File > Import other projects` (GraphPad Prism, OriginLab).

* the File menu has an `Import other projects` submenu with one item for
  Prism (pzfx, prism) and one for Origin (opj, opju);
* the two readers kept in aplot.py are modules of their own: their
  `Graph`, `Column`, ... never meet APlot's;
* the sheets and graphs of a project become a document: a graph whose
  sheets are its own glues them together and unticks the columns it does
  not draw; a sheet that two graphs share, or X values that come twice
  (a voltammogram), give the graph a sheet of copies, the curves of every
  X one block after the other; mean and SD columns make error bars;
* an import into an empty window is a new graph without a file (Save asks
  for a name), an import beside work adds its sheets and diagrams; only
  the first diagrams are put on the screen; a dropped `.opju` is imported;
  `aplot.py project.pzfx` on the command line is taken;
* with APLOT_TEST_PROJECTS set to a folder, every .pzfx/.prism/.opj/.opju
  file in it is imported as well.
"""
import os, sys, tempfile, time, glob

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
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


settle()

# -- the menu ----------------------------------------------------------------
menubar = root.nametowidget(root.cget("menu"))
file_menu = None
for index in range(menubar.index("end") + 1):
    if menubar.type(index) == "cascade" and menubar.entrycget(index, "label") == "File":
        file_menu = root.nametowidget(menubar.entrycget(index, "menu"))
labels = [file_menu.entrycget(i, "label") for i in range(file_menu.index("end") + 1)
          if file_menu.type(i) not in ("separator", "tearoff")]
check("Import other projects" in labels, "File menu has Import other projects")
where = labels.index("Import other projects")
position = [i for i in range(file_menu.index("end") + 1)
            if file_menu.type(i) not in ("separator", "tearoff")][where]
check(file_menu.type(position) == "cascade", "... and it is a submenu")
others = root.nametowidget(file_menu.entrycget(position, "menu"))
items = [others.entrycget(i, "label") for i in range(others.index("end") + 1)]
check(items == ["GraphPad Prism files (pzfx, prism)...",
                "OriginLab project files (opj, opju)..."], f"submenu items {items}")
check(labels[where - 1].startswith("Import data"), "it follows Import data")

# -- the readers ------------------------------------------------------------
opj, prism = aplot.foreign_reader("opj_read"), aplot.foreign_reader("prism_read")
check(opj.Graph is not aplot.Graph and prism.Graph is not aplot.Graph,
      "the readers' classes are their own")
check(callable(opj.read_opj) and callable(prism.read_prism), "read_opj, read_prism")
check(aplot.foreign_kind("a.OPJU")[1] == "opj_read"
      and aplot.foreign_kind("b.pzfx")[1] == "prism_read"
      and aplot.foreign_kind("c.csv") is None, "foreign_kind")
check(aplot.startup_graphs(["x.opju", "y.pzfx", "z.png"]) == ["x.opju", "y.pzfx"],
      "command line takes projects")


# -- parts -> document --------------------------------------------------------
def column(key, name, values, text=False):
    return {"key": key, "name": name, "values": values, "text": text}


def curve(sheet, x, y, label, side="left", style="line", err=None):
    return {"sheet": sheet, "x": x, "y": y, "err": err, "label": label,
            "side": side, "style": style, "color": "#ff0000",
            "linestyle": "--", "linewidth": 2.0}


def graph(name, curves, errorbar=False):
    return {"name": name, "title": "", "curves": curves, "notes": [],
            "legend": True, "errorbar": errorbar,
            "axes": {"x": aplot._axis_cfg("t (s)", 0, 10, 2),
                     "y": aplot._axis_cfg("U", 1e-3, 1e3, scale="log10")}}


sheets = [
    {"key": "A", "name": "Book1", "columns": [
        column("A_x", "t (s)", [1.0, 2.0, 3.0]),
        column("A_y", "U (V)", [5.0, 6.0, 7.0]),
        column("A_n", "note", ["a", "b", None], text=True),
        column("A_z", "W", [1.0, 1.0, 1.0])]},
    {"key": "B", "name": "Book2", "columns": [
        column("B_x", "t (s)", [1.5, 2.5]),
        column("B_y", "U (V)", [8.0, 9.0])]},
    {"key": "C", "name": "Shared", "columns": [
        column("C_x", "E", [0.0, 1.0, 0.0, 1.0]),   # an X that comes twice
        column("C_y", "I", [1.0, 2.0, 3.0, 4.0]),
        column("C_e", "I SD", [0.1, 0.1, 0.2, 0.2])]},
    {"key": "D", "name": "Lonely", "columns": [
        column("D_x", "X", [1.0, 2.0]), column("D_y", "Y", [3.0, 4.0]),
        column("D_t", "label", ["p", "q"], text=True)]},
]
graphs = [graph("Graph1", [curve("A", "A_x", "A_y", "first"),
                           curve("B", "B_x", "B_y", "second", side="right")]),
          graph("Graph2", [curve("C", "C_x", "C_y", "up", style="errorbar",
                                 err="C_e")], errorbar=True),
          graph("Graph3", [curve("C", "C_x", "C_y", "again", style="scatter")])]
document = aplot.foreign_parts_document(sheets, graphs, "test.opju")
tabs, plots = document["tabs"], document["plots"]
names = [tab["name"] for tab in tabs]
check(names == ["Book1", "Book2", "Shared", "Lonely", "Graph2", "Graph3"],
      f"sheets {names}")
check(not tabs[0]["plot_with_previous"] and tabs[1]["plot_with_previous"],
      "the sheets of Graph1 are glued together")
check(tabs[0]["axes"] == {"t (s)": "B", "U (V)": "L", "note": None, "W": None},
      f"Graph1 draws only its own column {tabs[0]['axes']}")
check(tabs[1]["columns"] == ["t (s)", "U (V) (Book2)"]
      and tabs[1]["axes"]["U (V) (Book2)"] == "R",
      f"a name taken in the group gets its sheet's name {tabs[1]['columns']}")
check(tabs[3]["axes"] == {"X": "B", "Y": "L", "label": None},
      "a sheet of no graph: numbers ticked, texts not")
check([s["column"] for s in plots[0]["series"]] == ["U (V)", "U (V) (Book2)"]
      and plots[0]["source_tab"] == 0, "Graph1's curves")
check(plots[0]["series"][1]["axis"] == "right" and plots[0]["series"][0]["linestyle"] == "--",
      "side and line style of the curves")
check(plots[0]["axes"]["x"] == {"label": "t (s)", "scale": "linear", "auto": False,
                                "min": 0.0, "max": 10.0, "step": 2.0},
      f"x axis {plots[0]['axes']['x']}")
check(plots[0]["axes"]["y"]["scale"] == "log10" and plots[0]["axes"]["y"]["min"] == 1e-3,
      "log axis")
check(tabs[4]["columns"] == ["E", "up", "I SD"] and plots[1]["plot_style"] == "errorbar"
      and tabs[4]["axes"] == {"E": "B", "up": "L", "I SD": "L"},
      f"a shared sheet: copies, mean and SD side by side {tabs[4]['columns']}")
check(plots[1]["source_tab"] == 4 and plots[2]["source_tab"] == 5, "copies' diagrams")

two_x = aplot.foreign_parts_document(sheets, [graph("Two", [
    curve("C", "C_x", "C_y", "left block"), curve("D", "D_x", "D_y", "right block")])])
tab = two_x["tabs"][-1]
check(tab["name"] == "Two" and not tab["plot_with_previous"]
      and tab["columns"] == ["E", "left block", "right block"],
      f"X values twice: one sheet of copies {tab['columns']}")
check([row[0] for row in tab["rows"]] == [0.0, 1.0, 0.0, 1.0, 1.0, 2.0]
      and [row[1] for row in tab["rows"]] == [1.0, 2.0, 3.0, 4.0, None, None]
      and [row[2] for row in tab["rows"]] == [None] * 4 + [3.0, 4.0],
      "the curves of every X one block after the other")

# -- importing into the window -------------------------------------------------
made = []


def fake_document(path):
    made.append(path)
    many = [graph(f"G{i}", [curve("D", "D_x", "D_y", f"c{i}")]) for i in range(8)]
    return aplot.foreign_parts_document(sheets, graphs + many, os.path.basename(path)), []


real = aplot.foreign_project_document
aplot.foreign_project_document = fake_document
check(app.import_project(path=os.path.join(HOME, "Fig 1.opju")), "import into an empty window")
settle(10)
windows = app.open_windows()
check(len(app.tables) == len(aplot.foreign_parts_document(
    sheets, graphs + [graph(f"G{i}", [curve("D", "D_x", "D_y", "")]) for i in range(8)])["tabs"]),
      f"every sheet is there ({len(app.tables)})")
check(len(windows) == 11 and len(app.shown_windows()) == aplot.FOREIGN_SHOWN,
      f"{len(windows)} diagrams, {len(app.shown_windows())} on the screen")
check(app.project_path is None and app.is_modified(), "a new graph, not saved")
check("Fig 1.opju" in root.title(), f"title {root.title()}")
first = windows[0].to_state()
check([s["label"] for s in first["series"]] == ["first", "second"]
      and first["series"][0]["color"] == "#ff0000", "labels and colours on the screen")
check(windows[0].axis_scale("y") == "log10", "the log axis is drawn")
tabs_before = len(app.tables)
check(app.import_project(path=os.path.join(HOME, "Other.pzfx")), "import beside work")
settle(10)
check(len(app.tables) > tabs_before and len(app.open_windows()) == 22,
      f"its sheets and diagrams are added ({len(app.tables)}, {len(app.open_windows())})")
made.clear()
app.handle_dropped_files([os.path.join(HOME, "x.opju")])
open(os.path.join(HOME, "x.opju"), "w").close()
app.handle_dropped_files([os.path.join(HOME, "x.opju")])
settle(6)
check(made == [os.path.join(HOME, "x.opju")], "a dropped .opju is imported")
aplot.foreign_project_document = real
shown.clear()
check(not app.import_project(path=os.path.join(HOME, "x.opju")) and shown
      and shown[0][0] == "showerror", "an unreadable project is named in an error")

# -- real projects, when there are some ----------------------------------------
folder = os.environ.get("APLOT_TEST_PROJECTS")
if folder:
    found = sorted(one for one in glob.glob(os.path.join(folder, "**", "*"), recursive=True)
                   if one.lower().endswith(aplot.FOREIGN_SUFFIXES))
    for path in found:
        try:
            doc, _problems = aplot.foreign_project_document(path)
            fine = bool(doc["tabs"])
        except Exception as error:      # noqa: BLE001 - reported below
            fine, doc = False, error
        check(fine, f"{os.path.basename(path)}: "
              + (f"{len(doc['tabs'])} sheets, {len(doc['plots'])} diagrams"
                 if fine else repr(doc)))
else:
    print("(APLOT_TEST_PROJECTS not set: no real projects read)")

check(not errors, f"no Tk errors {errors[:3]}")
print("FAILED:" if failures else "ALL PASSED", *failures, sep="\n  ")
root.destroy()
sys.exit(1 if failures else 0)
