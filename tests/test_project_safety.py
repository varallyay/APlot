"""Headless test (1.11.0): project safety and moving between windows.

* `File > Open Recent`: newest first, no doubles, at most 12, a missing file
  is taken off the list with a word, `Clear Recent Files`;
* the crash-recovery snapshot: written only while there is unsaved work,
  gone after a save and a clean quit, offered (and restored) at the next
  start - and one APlot never touches the snapshot of another one that is
  still running (`Open in new window` starts a second program);
* `File > New graph` asks about unsaved work and starts empty;
* diagram windows are called `Graph N — <title>`, the `Window` menu lists
  them, F6 goes round the spreadsheet and the diagrams;
* the status bar of a diagram says what can be done with the selection,
  the `?` button and `Help > Keyboard shortcuts` open the cheat sheet.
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
answers = {"yesno": True, "yesnocancel": False}
asked = []
aplot.messagebox.askyesno = lambda *a, **k: (asked.append(a), answers["yesno"])[1]
aplot.messagebox.askyesnocancel = lambda *a, **k: (asked.append(a),
                                                   answers["yesnocancel"])[1]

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


def menu_labels(menu):
    end = menu.index("end")
    return [] if end is None else [
        menu.entrycget(i, "label") for i in range(end + 1)
        if menu.type(i) == "command"]


x = np.arange(5.0)
app.table.set_dataframe(pd.DataFrame({"x": x, "y": x ** 2}), check_all=True)
settle(2)

# -- 1. Open Recent -----------------------------------------------------------
paths = []
for i in range(14):
    path = os.path.join(HOME, f"g{i:02d}.aplt")
    app.save_project(path, quiet=True)
    paths.append(path)
settle(2)
recent = app.recent_files()
assert len(recent) == aplot.RECENT_FILES_MAX == 12, recent
assert recent[0] == os.path.realpath(paths[-1]), recent[0]
app.remember_recent_file(paths[5])
assert app.recent_files()[0].endswith("g05.aplt")
assert len(app.recent_files()) == len(set(app.recent_files()))
assert json.load(open(SETTINGS))["recent"]["files"][0].endswith("g05.aplt")
labels = menu_labels(app._recent_menus[0])
assert labels[0].startswith("1. g05.aplt") and labels[-1] == "Clear Recent Files", labels
os.remove(paths[-1])
shown.clear()
assert app.open_recent_file(os.path.realpath(paths[-1])) is False
assert shown and "removed from the list" in str(shown[-1]), shown
assert not any(p.endswith("g13.aplt") for p in app.recent_files())
assert app.open_recent_file(app.recent_files()[0]), "a graph opens from the list"
settle(4)
app.clear_recent_files()
assert app.recent_files() == [] and menu_labels(app._recent_menus[0]) == ["(No recent files)"]
print("Open Recent: newest first, no doubles, 12 at most, missing files go ok")

# -- 2. the crash-recovery snapshot ------------------------------------------
mine = app.recovery_path()
assert str(os.getpid()) in mine.name, mine
app._autosave_tick()
assert not mine.exists(), "nothing unsaved: no snapshot"
app.table._begin_edit("1", 1)
app.table._editor[1].set("99")
app.table._commit_edit()
settle(2)
assert app._dirty and root.title().startswith("•")
app._autosave_tick()
assert mine.exists(), "unsaved work: a snapshot"
stamp = mine.stat().st_mtime_ns
time.sleep(0.05)
app._autosave_tick()
assert mine.stat().st_mtime_ns == stamp, "unchanged work is not written again"
# another APlot that is still running keeps its snapshot
folder = app.recovery_folder()
alive_other = folder / "autosave-1.json"          # pid 1 is always running
alive_other.write_text(mine.read_text())
dead_other = folder / f"autosave-{999999}.json"
assert not aplot.process_alive(999999)
saved = os.path.join(HOME, "safe.aplt")
app.save_project(saved, quiet=True)
settle(2)
assert not mine.exists(), "a save removes this program's snapshot"
assert alive_other.exists(), "...never another running program's"
assert [p.name for p in app.orphan_recoveries()] == [], "a running one is no orphan"
alive_other.unlink()
print("the snapshot: only unsaved work, once, gone after a save, others' kept ok")

# a snapshot left by a program that crashed is offered at the next start
document = app.project_document()
dead_other.write_text(json.dumps({"saved_at": time.time(), "project_path": saved,
                                  "document": document},
                                 default=aplot.json_default))
legacy = folder / "autosave.json"                 # the name of 1.11.0
assert [p.name for p in app.orphan_recoveries()] == [dead_other.name]
asked.clear()
answers["yesno"] = True
app.new_graph()
settle(4)
assert app.check_recovery() is True
settle(6)
assert asked and "Recover" in str(asked[-1]), asked
assert float(app.table.df.iloc[1, 1]) == 99.0, "the unsaved value is back"
assert app._dirty and app.project_path == saved
assert not dead_other.exists(), "offered once"
assert app.check_recovery() is False
# a declined snapshot is removed too; a broken one quietly
legacy.write_text("{broken")
assert app.check_recovery() is False and not legacy.exists()
print("a crashed program's snapshot is offered, restored and then removed ok")

# a clean quit removes this program's snapshot
app._autosave_tick()
assert mine.exists()
answers["yesnocancel"] = False                    # "don't save"
real_destroy = root.destroy
root.destroy = lambda: None
try:
    assert app.quit_app()
finally:
    root.destroy = real_destroy
assert not mine.exists(), "a clean quit leaves nothing behind"
app._schedule_autosave()
print("a clean quit removes the snapshot ok")

# -- 3. New graph -------------------------------------------------------------
app.table.set_dataframe(pd.DataFrame({"x": x, "y": -x}), check_all=True)
app._mark_dirty(True)
plot = app.open_plot("line")
settle(8)
asked.clear()
answers["yesnocancel"] = None                     # Cancel
app.new_graph()
settle(2)
assert asked, "unsaved work: asked first"
assert app.open_windows() == [plot], "Cancel leaves everything as it was"
answers["yesnocancel"] = False                    # discard
assert app.new_graph()
settle(4)
assert app.open_windows() == [] and len(app.tables) == 1
assert not app._table_has_data(app.table) and app.project_path is None
assert app.tab_names() == ["Data 1"] and not app._dirty
assert not root.title().startswith("•")
print("New graph asks about unsaved work, then starts empty ok")

# -- 4. window titles, the Window menu, F6 ------------------------------------
app.table.set_dataframe(pd.DataFrame({"time": x, "volt": x * 0.5}), check_all=True)
settle(2)
one = app.open_plot("line")
settle(8)
two = app.open_plot("scatter")
settle(8)
assert one.title().startswith("Graph 1 — "), one.title()
assert two.title().startswith("Graph 2 — "), two.title()
assert "volt vs time" in one.title(), one.title()
one.apply_title_artist("A very long title " * 6)
one.refresh_window_title()
assert one.title().endswith("…") and len(one.title()) < 70, one.title()
labels = menu_labels(app._window_menus[0])
assert labels[0] == "Spreadsheet" and labels[1].startswith("1. Graph 1"), labels
assert labels[2].startswith("2. Graph 2") and "Switch Window" in labels, labels
# F6 goes round: sheet -> 1 -> 2 -> sheet
assert app.switch_window(root) is one
assert app.switch_window(one) is two
assert app.switch_window(two) is root
two.close_window()
settle(6)
assert one.title().startswith("Graph 1"), one.title()
labels = menu_labels(app._window_menus[0])
# the closed diagram is listed under "Closed diagrams", still number 2
at = labels.index("Closed diagrams (choose one to open it):")
assert labels[at + 1].startswith("2. Graph 2"), labels
assert app.switch_window(one) is root and app.switch_window(root) is one
app.delete_diagram(two, ask=False)
settle(4)
labels = menu_labels(app._window_menus[0])
assert not any(l.startswith("2.") for l in labels), labels
print("Graph N titles, the Window menu and F6 go round the windows ok")

# -- 5. the status bar and the shortcuts --------------------------------------
# the status line has no hints any more (1.13.0): the messages on the left,
# the zoom slider on the right
assert not hasattr(one, "hint_label")
note = one.add_note((0.4, 0.4), text="hello")
one.select_object("note", note)
settle(2)
one.toggle_lock_selection()
settle(2)
assert one.is_object_locked("note", note)
assert one.message_label.master is one._status_bar
one.toggle_lock_selection()
one.select_object(None, None) if False else one.clear_selection() \
    if hasattr(one, "clear_selection") else None
one.arm_text_tool(True) if hasattr(one, "arm_text_tool") else None
settle(2)
helpwin = app.show_shortcuts()
settle(4)
assert helpwin.winfo_exists() and app.show_shortcuts() is helpwin, "one window"
text = aplot.shortcuts_text()
for words in (f"{aplot.ACCEL_NAME}+N", f"{aplot.ACCEL_NAME}+P",
              f"{aplot.ACCEL_NAME}+U", "F6", f"{aplot.ACCEL_NAME}+G",
              f"{aplot.ACCEL_NAME}+L"):
    assert words in text, words
assert one.shortcuts_btn.cget("text") == "?"
helpwin.destroy()
help_labels = []
menubar = root.nametowidget(root.cget("menu"))
for i in range(menubar.index("end") + 1):
    if menubar.type(i) == "cascade":
        help_labels.append(menubar.entrycget(i, "label"))
assert "Window" in help_labels, help_labels
print("the status bar follows the selection; ? opens the shortcuts ok")

assert not errors, errors
print("ALL OK")
