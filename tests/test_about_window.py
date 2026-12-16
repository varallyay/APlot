"""Headless test (1.12.3): the About window names the website and the
citation of APlot.

The window is drawn by APlot itself on every system (the message box of the
system cannot hold a link): the website is a link that opens in the
browser, and `Copy citation` puts the citation on the clipboard.  When the
message box is replaced (a script, a test), all of it goes there as text.
The developer line no longer carries a date and a place.
"""
import os, sys, tempfile

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
import aplot

errors = []
root = tk.Tk()
root.report_callback_exception = lambda *a: errors.append(a[1])
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))
root.update()

# -- 1. what is said -------------------------------------------------------------
assert aplot.APP_WEBSITE == "https://varallyay.github.io/aplot.html"
assert aplot.APP_CITATION == ("Z. Várallyay, “APlot – Data "
                              "Visualizer,” Zenodo, 2026, doi: "
                              "10.5281/zenodo.24778936")
assert "Budapest" not in aplot.DEVELOPER and "Sept" not in aplot.DEVELOPER
assert "Budapest" not in aplot.__doc__
assert aplot.APP_WEBSITE in aplot.__doc__ and aplot.APP_DOI in aplot.__doc__
print("website, citation, a developer line without date and place ok")

# -- 2. the real window: a link, the citation, Copy citation ----------------------
opened = []
aplot.webbrowser.open = lambda url, new=0: opened.append(url) or True
seen = {}


def look():
    windows = [w for w in root.winfo_children()
               if isinstance(w, tk.Toplevel) and w.title() == "About APlot"]
    try:
        assert windows, "the About window of APlot is shown"
        window = windows[-1]
        window.update()
        texts = []

        def walk(widget):
            for child in widget.winfo_children():
                try:
                    texts.append(str(child.cget("text")))
                except tk.TclError:
                    pass
                walk(child)

        walk(window)
        seen["texts"] = texts
        link = window.about_link
        assert link.cget("text") == "varallyay.github.io/aplot.html"
        assert str(link.cget("cursor")) == "hand2"
        link.event_generate("<Button-1>")
        window.about_copy.invoke()
        seen["clipboard"] = root.clipboard_get()
        seen["copied"] = str(window.about_copy.cget("text"))
    except Exception as problem:            # noqa: BLE001 - reported below
        errors.append(problem)
    finally:
        for one in windows:
            one.destroy()


root.after(600, look)
app.show_about()
assert not errors, errors
joined = "\n".join(seen["texts"])
assert aplot.APP_CITATION in joined and "How to cite APlot:" in joined
assert f"Version {aplot.APP_VERSION}" in joined
assert "Budapest" not in joined
assert opened == [aplot.APP_WEBSITE], opened
assert seen["clipboard"] == aplot.APP_CITATION, seen["clipboard"]
assert seen["copied"] == "Copied"
print("the About window: the link opens the website, Copy citation copies ok")

# -- 3. a replaced message box gets everything as text ----------------------------
said = []
aplot.messagebox.showinfo = lambda title, text, **_k: said.append((title, text))
app.show_about()
title, text = said[-1]
assert title == "About APlot"
assert aplot.APP_WEBSITE in text and aplot.APP_CITATION in text
assert f"Program: {aplot.program_place()}" in text
assert "Budapest" not in text
print("a replaced message box gets the website and the citation as text ok")

assert not errors, errors
print("ALL OK")
root.destroy()
