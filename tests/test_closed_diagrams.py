"""Headless test (1.12.4): a closed diagram stays in the graph.

* closing a diagram window asks nothing and only puts it away: the window
  is withdrawn, the diagram is still in the graph, keeps its number and
  follows the sheets (a renamed column reaches it);
* a saved graph stays saved when a diagram is closed or opened again;
* the file holds every diagram, the closed one marked `"closed": true`;
  the graph opens with the closed one still closed;
* the Window menu lists the closed diagrams, and choosing one opens it
  again; `Open All Closed Diagrams` opens every one; F6, Bring All to
  Front and Export leave the closed ones alone;
* `Plot > Delete this diagram...` asks, and only then takes it out of the
  graph - which then counts as edited;
* merging a graph keeps its closed diagrams closed; a script still sees
  every diagram.
"""
import os, sys, tempfile, time, zipfile, json

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
import numpy as np
import pandas as pd
import aplot

for name in ("showinfo", "showwarning", "showerror"):
    setattr(aplot.messagebox, name, lambda *a, **k: None)
asked = []


def no_question(*args, **_kw):
    asked.append(args)
    raise AssertionError(f"nothing should be asked: {args}")


aplot.messagebox.askyesno = no_question
aplot.messagebox.askyesnocancel = no_question

errors = []
root = tk.Tk()
root.report_callback_exception = lambda kind, value, tb: errors.append(value)
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))


def settle(times=4, pause=0.03):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


def menu_entries(menu):
    end = menu.index("end")
    return [] if end is None else [
        (i, menu.entrycget(i, "label")) for i in range(end + 1)
        if menu.type(i) == "command"]


def plots_in(path):
    with zipfile.ZipFile(path) as archive:
        return json.loads(archive.read("document.json"))["plots"]


x = np.linspace(0.0, 4.0, 9)
app.table.set_dataframe(pd.DataFrame({"x": x, "sin": np.sin(x),
                                      "log": np.log1p(x)}), check_all=True)
settle(2)
one = app.open_plot("line_symbol")
settle(8)
two = app.open_plot("scatter")
settle(8)
three = app.open_plot("line")
settle(8)
two.apply_title_artist("Second diagram")
two.refresh_window_title()
path = os.path.join(HOME, "graph.aplt")
assert app.save_project(path, quiet=True)
settle(2)
assert not app.is_modified()

# -- 1. closing puts the diagram away, asks nothing, keeps it saved ----------
assert two.close_window() is True
settle(4)
assert not asked
assert two.winfo_exists() and two.diagram_closed
assert two.state() == "withdrawn", two.state()
assert app.open_windows() == [one, two, three]
assert app.shown_windows() == [one, three] and app.closed_windows() == [two]
assert not app.is_modified(), "closing is not an edit"
assert three.title().startswith("Graph 3"), "the numbers stay"
assert two.window_label().startswith("Graph 2 — Second diagram"), two.window_label()
print("closing puts the diagram away, asks nothing, the graph stays saved ok")

# -- 2. the Window menu lists it; F6, front and export leave it alone ---------
menu = app._window_menus[0]
labels = [label for _i, label in menu_entries(menu)]
at = labels.index("Closed diagrams (choose one to open it):")
assert labels[1].startswith("1. Graph 1") and labels[2].startswith("3. Graph 3"), labels
assert labels[at + 1].startswith("2. Graph 2 — Second diagram"), labels
assert "Open All Closed Diagrams" in labels, labels
assert app.switch_window(root) is one and app.switch_window(one) is three
assert app.switch_window(three) is root
assert app.bring_all_diagrams() == 2
assert app.active_plot() is not two and app.recent_plot() is not two
settle(2)
assert two.state() == "withdrawn", "Bring All to Front leaves it closed"
print("the Window menu lists the closed diagram; F6 and Bring All skip it ok")

# -- 3. a closed diagram follows the sheets ------------------------------------
assert "sin" in two.series
app.table.rename_column("sin", "sine")
settle(6)
assert "sine" in two.series and "sin" not in two.series, list(two.series)
app.forget_undo()
assert app.save_project(path, quiet=True)
settle(2)
print("a closed diagram follows a renamed column ok")

# -- 4. the file holds it, marked closed; it opens closed ----------------------
plots = plots_in(path)
assert len(plots) == 3, len(plots)
assert [bool(p.get("closed")) for p in plots] == [False, True, False], plots
assert plots[1]["title"]["text"] == "Second diagram"
app.new_graph()
settle(4)
assert not app.open_windows()
assert app.load_project(path)
settle(10)
assert len(app.open_windows()) == 3
again = app.closed_windows()
assert len(again) == 1 and again[0].state() == "withdrawn"
assert again[0].ax.get_title() == "Second diagram"
assert len(app.shown_windows()) == 2
assert not app.is_modified(), "a graph opened with a closed diagram is saved"
print("the file holds the closed diagram and it opens closed ok")

# -- 5. choosing it in the Window menu opens it again ---------------------------
menu = app._window_menus[0]
entry = next(i for i, label in menu_entries(menu)
             if label.startswith("2. Graph 2"))
menu.invoke(entry)
settle(6)
two = again[0]
assert not two.diagram_closed and two.state() == "normal", two.state()
assert app.closed_windows() == [] and len(app.shown_windows()) == 3
assert not app.is_modified(), "opening it again is not an edit"
labels = [label for _i, label in menu_entries(app._window_menus[0])]
assert "Open All Closed Diagrams" not in labels
assert labels[2].startswith("2. Graph 2"), labels
# Open All Closed Diagrams
first, _second, third = app.open_windows()
first.close_window()
third.close_window()
settle(4)
assert len(app.closed_windows()) == 2
assert app.reopen_all_diagrams() == 2
settle(4)
assert app.closed_windows() == [] and first.state() == "normal"
print("the Window menu opens a closed diagram again; Open All too ok")

# -- 6. Delete this diagram asks, and only then takes it out --------------------
aplot.messagebox.askyesno = lambda *a, **k: False
assert app.delete_diagram(third) is False and third.winfo_exists()
assert not app.is_modified()
aplot.messagebox.askyesno = lambda *a, **k: True
third.close_window()
settle(2)
assert third.delete_window() is True
settle(4)
assert not third.winfo_exists() and len(app.open_windows()) == 2
assert app.is_modified(), "deleting a diagram is an edit"
assert app.save_project(path, quiet=True)
assert len(plots_in(path)) == 2
print("Delete this diagram asks, then removes it from the graph ok")

# -- 7. merging keeps a closed diagram closed; a script sees every one ----------
second = app.open_windows()[1]
second.close_window()
settle(2)
assert app.save_project(path, quiet=True)
app.new_graph()
settle(4)
app.table.set_dataframe(pd.DataFrame({"t": x, "u": x * 3}), check_all=True)
settle(2)
own = app.open_plot("line")
settle(8)
assert app.merge_project(path)
settle(10)
assert len(app.open_windows()) == 3
assert len(app.closed_windows()) == 1 and app.closed_windows()[0].state() == "withdrawn"
app._dirty = False
graph = aplot.Graph.open(path)
assert len(graph.diagrams) == 2
assert graph.diagram(1).state.get("closed") is True
print("merging keeps it closed, a script sees every diagram ok")

assert not errors, errors
print("ALL OK")
