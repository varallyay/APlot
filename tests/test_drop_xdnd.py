"""Headless test (1.11.0): dropping files on the sheet through tkdnd's X11 path.

Under XWayland (GNOME / KDE on Wayland) a file dropped from the file manager
on the white sheet was refused, while one dropped on the grey part of the
window opened: tkdnd before 2.10 fetches the dropped data on every pointer
move, and a "drag left" message arriving meanwhile resets the drop.  This
plays the X11 messages through tkdnd's own procedures (the drag source is
this program, which owns the XdndSelection):

* enter -> moves over the sheet -> drop: the sheet takes the file;
* enter -> moves -> a "drag left" that arrives while the dropped data is
  being fetched -> drop: the drop still arrives (the fix restores it);
* the same over the grey part of the window;
* with the newest tkdnd there is (tkinterdnd2's, when installed) and with
  the tkdnd of the system (APLOT_TEST_TKDND=system hides tkinterdnd2),
  which gets the fix when older than 2.10.

Run it with `APLOT_TEST_TKDND=system` as well to check the older tkdnd.
"""
import os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if os.environ.get("APLOT_TEST_TKDND") == "system":
    sys.modules["tkinterdnd2"] = None          # import fails: the system tkdnd

import tkinter as tk
import numpy as np
import pandas as pd
import aplot

for name in ("showinfo", "showwarning", "showerror"):
    setattr(aplot.messagebox, name, lambda *a, **k: None)

errors = []
root = tk.Tk()
root.report_callback_exception = lambda kind, value, tb: errors.append(value)
root.geometry("900x600+0+0")
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))


def settle(times=6, pause=0.03):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


settle()
if not app.drop_ready:
    print("tkdnd is not installed: nothing to test")
    print("ALL OK")
    sys.exit(0)
version = root.tk.call("package", "present", "tkdnd")
old = int(root.tk.call("package", "vcompare", version, "2.10")) < 0
print(f"tkdnd {version}" + (" (older than 2.10: APlot's fix)" if old else ""))
if old:
    body = root.tk.call("info", "body", "::tkdnd::xdnd::HandleXdndPosition")
    assert "GetPositionData" not in body, "the position no longer fetches the data"

# the dropped files, offered by this program as the drag source
files = []
for name in ("first.aplt", "second.aplt"):
    path = os.path.join(HOME, name)
    with open(path, "w") as handle:
        handle.write("{}")
    files.append(path)
uri = {"value": ""}
root.tk.createcommand("aplot_test_selection",
                      lambda offset, size: uri["value"][int(offset):int(offset) + int(size)])
root.tk.call("selection", "handle", "-selection", "XdndSelection",
             "-type", "text/uri-list", ".", "aplot_test_selection")
root.tk.call("selection", "own", "-selection", "XdndSelection", ".")

dropped = []
app.handle_dropped_files = lambda paths: dropped.append(list(paths)) or True
TYPES = ("application/x-gtk-local-dnd", "text/plain;charset=utf-8",
         "text/uri-list", "application/vnd.portal.filetransfer")
source = root.winfo_id()


def drag_and_drop(widget, path, leave_during_drop=False):
    """The X11 messages of one drag from the file manager onto `widget`."""
    uri["value"] = "file://" + path + "\r\n"
    x = widget.winfo_rootx() + widget.winfo_width() // 2
    y = widget.winfo_rooty() + widget.winfo_height() // 2
    call = root.tk.call
    call("::tkdnd::xdnd::HandleXdndEnter", ".", source, TYPES, 0)
    for step in range(4):
        target = root.winfo_containing(x - 30 + 10 * step, y)
        call("::tkdnd::xdnd::HandleXdndPosition", str(target),
             x - 30 + 10 * step, y, 0, source)
    if leave_during_drop:
        # the "drag left" of the bridge, handled while the dropped data is
        # fetched (the fetch lets Tk handle the messages that are waiting)
        original = "::tkdnd::xdnd::GetDroppedData"
        root.tk.eval(f"rename {original} {original}_real")
        root.tk.eval(f"""proc {original} args {{
            ::tkdnd::xdnd::HandleXdndLeave
            uplevel 1 [list {original}_real {{*}}$args]
        }}""")
    try:
        call("::tkdnd::xdnd::HandleXdndDrop", 0)
    finally:
        if leave_during_drop:
            root.tk.eval(f"rename {original} {{}}; rename {original}_real {original}")
    settle(8)


sheet = app.table.tree
grey = root            # the window itself (the grey part around the sheet)
for where, widget in (("the sheet", sheet), ("the grey window", grey)):
    for race in (False, True):
        dropped.clear()
        app._last_drop = ("", 0.0)
        drag_and_drop(widget, files[int(race)], leave_during_drop=race)
        what = "with a 'drag left' during the drop" if race else "plain"
        assert dropped == [[files[int(race)]]], (where, what, dropped)
        print(f"dropped on {where}, {what}: opened ok")

assert not errors, errors
print("ALL OK")
