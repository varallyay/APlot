"""Real keys (1.11.0): writing in place on several lines, bold / italic parts.

* in the editor that the slow second click opens on the diagram, Enter
  starts a new line (also on the numeric keypad); Esc, Cmd/Ctrl+Enter and a
  click elsewhere finish the writing and keep it - Undo takes it back;
* a selected part is made bold with Cmd/Ctrl+B, italic with Cmd/Ctrl+I, or
  with `B` / `I` of the second row: the editor SHOWS it bold / italic (no
  markup), the diagram gets $\\mathbf{...}$ / $\\mathit{...}$ /
  $\\mathbfit{...}$; typing on after a bold word stays bold, Cmd/Ctrl+B with
  nothing selected switches the style of what comes next; opened again the
  part is bold again; the row's B / I show the style of the selected part,
  without a selection they style the whole text;
* mathtext written by hand ($^{2}$, a $\\mathbf{...}$ of one's own) is kept,
  and a text only opened and closed stays exactly as written;
* x² / x₂ make Unicode super- / subscripts of the selection (m², s⁻¹,
  vₘₐₓ), back again when pressed again, mathtext where none exists;
* the text fields of the property windows (one-line RichLineField, the
  multi-line text box field) show the styles, take the keys and x²; the
  fields grow with their lines, Enter starts a line, Cmd/Ctrl+Enter applies;
* a bold title draws its formulas bold; styled parts use the font of the
  diagram; saved, exported, and the exported program runs;
* the pure function: a selection inside a styled part, across lines, over a
  formula, characters mathtext cannot style - every result can be drawn.
"""
import os, sys, tempfile, time, random, subprocess

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import tkinter as tk
import numpy as np
import pandas as pd
import matplotlib
import aplot
from keys_help import Keys

for name in ("showinfo", "showwarning", "showerror"):
    setattr(aplot.messagebox, name, lambda *a, **k: None)
aplot.messagebox.askyesno = lambda *a, **k: True
aplot.messagebox.askyesnocancel = lambda *a, **k: False

errors = []
root = tk.Tk()
root.report_callback_exception = lambda kind, value, tb: errors.append(value)
SW, SH = root.winfo_screenwidth(), root.winfo_screenheight()
root.geometry(f"{int(SW * 0.44)}x{int(SH * 0.6)}+10+40")
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))
keys = Keys(root)
MOD = "super" if sys.platform == "darwin" else "ctrl"

# -- 0. the pure function --------------------------------------------------------
R = aplot.restyle_text
new, a, b = R("Field strength E", 6, 14, bold=True)
assert new == r"Field $\mathbf{strength}$ E", new
assert new[a:b] == r"$\mathbf{strength}$"
new, a, b = R(new, a, b, italic=True)
assert new == r"Field $\mathbfit{strength}$ E", new
new, a, b = R(new, a, b, bold=True)
assert new == r"Field $\mathit{strength}$ E", new
new, a, b = R(new, a, b, italic=True)
assert new == "Field strength E", new
# a word inside a styled part: only it changes
whole = R("a bold word", 0, 11, bold=True)[0]
assert whole == r"$\mathbf{a\ bold\ word}$", whole
i = whole.index("bold")
assert R(whole, i, i + 4, bold=True)[0] == r"$\mathbf{a}$ bold $\mathbf{word}$"
# across lines: each line its own part; a formula stays as it is
assert R("two\nlines", 0, 9, italic=True)[0] == "$\\mathit{two}$\n$\\mathit{lines}$"
assert R("$^{2}$", 0, 6, bold=True) is None, "a formula alone cannot be styled"
assert R("m s$^{-1}$", 0, 10, bold=True)[0] == r"$\mathbf{m\ s}$$^{-1}$"
assert R("   ", 0, 3, bold=True) is None
assert R("x-axis", 0, 6, bold=True)[0] == r"$\mathbf{x{-}axis}$", "no minus spacing"
# every result can be drawn, and no letter is lost
fig = matplotlib.figure.Figure()
renderer = aplot.FigureCanvasAgg(fig).get_renderer()
random.seed(7)
alphabet = "ab cX-1%_{}é°µ²&()=+/.,;:!?@|<>[]*\"#'\\^~`\n"


def letters(text):
    return "".join(c[0] if c[0] is not None
                   else ("\\" if text[c[3]:c[4]] == "$\\backslash$" else "?")
                   for c in aplot._styled_chars(text))


for _ in range(2000):
    start = text = "".join(random.choice(alphabet)
                           for _ in range(random.randint(1, 16)))
    for _ in range(4):
        a = random.randint(0, len(text)); b = random.randint(a, len(text))
        done = R(text, a, b, bold=random.random() < .6, italic=random.random() < .5)
        if done:
            text = done[0]
    for line in text.split("\n"):
        fig.text(0, 0, line).get_window_extent(renderer)
    assert letters(text) == start, (start, text)
print("bold / italic parts: toggled, nested, across lines, always drawable ok")

# -- 1. the editor on the diagram ------------------------------------------------
app.table.set_dataframe(pd.DataFrame({"x": np.arange(5.0), "y": np.arange(5.0)}),
                        check_all=True)
keys.settle(4)
plot = app.open_plot("line_symbol")
keys.settle(14)
keys.activate(plot)
plot.snap_guides_enabled = False
app.forget_undo()


def open_editor(kind, key):
    plot.select_object(kind, key)
    editor = plot.begin_inline_edit(kind, key)
    keys.settle(6)
    assert plot.is_editing_inline()
    editor.focus_force()
    keys.settle(3)
    keys.click(editor, 4, 4)      # the pointer is on it, as after the slow click
    keys.settle(3)
    return editor


editor = open_editor("text", "title")
editor.delete("1.0", "end")
keys.type("First")
keys.press("Return")
assert plot.is_editing_inline(), "Enter does not finish the writing"
keys.type("second")
keys.press("KP_Enter")
keys.type("third")
assert editor.get("1.0", "end-1c") == "First\nsecond\nthird", editor.get("1.0", "end-1c")
height = plot._inline["size"][1]
keys.press("Escape")
keys.settle(4)
assert not plot.is_editing_inline(), "Esc finishes"
assert plot.ax.get_title() == "First\nsecond\nthird", "and keeps the text"
app.undo_step()
keys.settle(4)
assert "\n" not in plot.ax.get_title(), "one Undo step takes it back"
print("Enter / keypad Enter: new line, Esc keeps the text, Undo ok")

# Cmd/Ctrl+Enter finishes too
editor = open_editor("text", "title")
editor.delete("1.0", "end")
keys.type("Voltage")
keys.press(f"{MOD}+Return")
keys.settle(4)
assert not plot.is_editing_inline() and plot.ax.get_title() == "Voltage"
# a click elsewhere on the diagram finishes and keeps it
editor = open_editor("text", "title")
editor.insert("end", " curve")
widget = plot.canvas.get_tk_widget()
px, py = plot.ax.transAxes.transform((0.93, 0.07))   # an empty spot of the axes
keys.click(widget, int(px), int(widget.winfo_height() - py))
keys.settle(6)
assert not plot.is_editing_inline(), "a click elsewhere finishes"
assert plot.ax.get_title() == "Voltage curve", plot.ax.get_title()
print("Cmd/Ctrl+Enter and a click elsewhere finish and keep ok")

# -- 2. a selected part: shown bold / italic, written as mathtext ---------------
D = aplot.rich_dump


def tags_at(widget, index):
    return [t for t in widget.tag_names(index) if t.startswith("rich_")]


editor = open_editor("text", "title")
editor.mark_set("insert", "end")
for _ in range(5):
    keys.press("shift+Left", wait=1)       # select "curve"
assert editor.get("sel.first", "sel.last") == "curve"
keys.press(f"{MOD}+b")
keys.settle(3)
assert editor.get("1.0", "end-1c") == "Voltage curve", "no markup in the editor"
assert tags_at(editor, "1.9") == ["rich_b"] and tags_at(editor, "1.2") == []
assert D(editor) == r"Voltage $\mathbf{curve}$", D(editor)
assert editor.get("sel.first", "sel.last") == "curve", "still selected"
assert plot.bold_button._active, "B shows the selected part is bold"
keys.press(f"{MOD}+i")
assert D(editor) == r"Voltage $\mathbfit{curve}$" and tags_at(editor, "1.9") == ["rich_bi"]
assert plot.italic_button._active
# the row's I takes italic off that part again (the editor stays open)
keys.click(plot.italic_button, 6, 6)
keys.settle(4)
assert plot.is_editing_inline(), "a click on the row keeps the editor"
assert D(editor) == r"Voltage $\mathbf{curve}$", D(editor)
assert not plot.italic_button._active
assert aplot.normalize_weight(plot.fonts.get("title_weight")) != "bold", \
    "only the part is bold, not the whole title"
# typing on at the end of the bold word goes on in bold; Cmd/Ctrl+B with
# nothing selected switches it off for what comes next
editor.tag_remove("sel", "1.0", "end")
editor.mark_set("insert", "end")
keys.type("s")
keys.press(f"{MOD}+b")
keys.type(" now")
assert editor.get("1.0", "end-1c") == "Voltage curves now"
assert D(editor) == r"Voltage $\mathbf{curves}$ now", D(editor)
keys.press("Escape")
keys.settle(4)
assert plot.ax.get_title() == r"Voltage $\mathbf{curves}$ now", plot.ax.get_title()
renderer = plot.fig.canvas.get_renderer()
assert plot.ax.title.get_window_extent(renderer).width > 0
# opened again: bold again, still without markup
editor = open_editor("text", "title")
assert editor.get("1.0", "end-1c") == "Voltage curves now"
assert tags_at(editor, "1.10") == ["rich_b"]
keys.press("Escape")
keys.settle(3)
# without a selection the row's B styles the whole title, as before
plot.select_object("text", "title")
plot.toggle_selected_bold()
keys.settle(3)
assert aplot.normalize_weight(plot.fonts.get("title_weight")) == "bold"
plot.toggle_selected_bold()
keys.settle(3)
# a selection up to Tk's invisible last newline (select-all, a triple click)
# used to raise IndexError in B / I and in the row's display
editor = open_editor("text", "title")
editor.tag_remove("sel", "1.0", "end")
editor.tag_add("sel", "1.0", "end")
keys.settle(3)                                  # <<Selection>>: the row follows
keys.click(plot.bold_button, 6, 6)
keys.settle(3)
assert D(editor).startswith(r"$\mathbf{Voltage"), D(editor)
editor.tag_add("sel", "1.0", "end")
keys.press(f"{MOD}+i")
keys.settle(3)
assert D(editor).startswith(r"$\mathbfit{Voltage"), D(editor)
keys.press("Escape")
keys.settle(3)
app.undo_step()
keys.settle(3)
assert not errors, errors
print("a selection up to the end of the editor: B / I work ok")
print("bold / italic parts shown in their font, written as mathtext ok")

# hand-written mathtext still works: kept as typed, a hand-written
# $\mathbf{...}$ is shown bold the next time
editor = open_editor("text", "title")
editor.delete("1.0", "end")
editor.insert("1.0", r"E = mc$^{2}$ and $\mathbf{hand}$")
keys.press("Escape")
keys.settle(4)
assert plot.ax.get_title() == r"E = mc$^{2}$ and $\mathbf{hand}$", plot.ax.get_title()
editor = open_editor("text", "title")
assert editor.get("1.0", "end-1c") == r"E = mc$^{2}$ and hand", editor.get("1.0", "end-1c")
keys.press("Escape")
keys.settle(3)
# a text that is only opened and closed stays exactly as it was written
plot.set_text_value("text", "title", r"$\mathbf{a b}$ c")
keys.settle(2)
app.forget_undo()
editor = open_editor("text", "title")
keys.press("Escape")
keys.settle(3)
assert plot.ax.get_title() == r"$\mathbf{a b}$ c", plot.ax.get_title()
print("hand-written mathtext kept, unchanged texts stay as written ok")

# -- x² / x₂: Unicode characters ---------------------------------------------------
editor = open_editor("text", "title")
editor.delete("1.0", "end")
keys.type("v = 3 m2 s-1")
editor.tag_add("sel", "1.7", "1.8")          # the 2
plot.insert_script_from_toolbar("sup")
assert editor.get("1.0", "end-1c") == "v = 3 m² s-1", editor.get("1.0", "end-1c")
editor.tag_remove("sel", "1.0", "end")
editor.tag_add("sel", "1.10", "1.12")        # -1
keys.click(plot.sup_toolbar_button, 6, 6)
keys.settle(3)
assert editor.get("1.0", "end-1c") == "v = 3 m² s⁻¹", editor.get("1.0", "end-1c")
plot.insert_script_from_toolbar("sup")       # pressed again: plain again
assert editor.get("1.0", "end-1c") == "v = 3 m² s-1"
editor.tag_remove("sel", "1.0", "end")
editor.tag_add("sel", "1.0", "1.1")          # v -> vₓ? no: subscript of a letter
editor.insert("1.1", "max")
editor.tag_remove("sel", "1.0", "end")
editor.tag_add("sel", "1.1", "1.4")
plot.insert_script_from_toolbar("sub")
assert editor.get("1.0", "1.4") == "vₘₐₓ", editor.get("1.0", "end-1c")
# no such character (q): mathtext as before
editor.insert("end", " q")
editor.tag_remove("sel", "1.0", "end")
editor.tag_add("sel", "end-2c", "end-1c")
plot.insert_script_from_toolbar("sup")
assert editor.get("1.0", "end-1c").endswith(" $^{q}$"), editor.get("1.0", "end-1c")
keys.press("Escape")
keys.settle(3)
assert plot.ax.get_title().startswith("vₘₐₓ = 3 m² s-1"), plot.ax.get_title()
print("x² / x₂: Unicode characters, back again, mathtext where none exists ok")

# a text box: Enter keeps lines, an italic part on the second one
note = plot.add_note((0.4, 0.5), text="note")
keys.settle(3)
editor = open_editor("note", note)
editor.mark_set("insert", "end")
keys.press("Return")
keys.type("two")
editor.tag_add("sel", "2.0", "2.end")
keys.press(f"{MOD}+i")
keys.press("Escape")
keys.settle(4)
value = plot.text_value("note", note)
assert value == "note\n$\\mathit{two}$", repr(value)
print("text boxes: lines and an italic part ok")

# -- 3. property windows: rich text fields ---------------------------------------------
plot.set_text_value("text", "title", r"Plain $\mathbf{bold}$")
keys.settle(2)
dialog = plot.edit_title()
keys.settle(8)
keys.activate(dialog)
entry = dialog.text_entry
assert isinstance(entry, aplot.RichLineField)
assert entry.get("1.0", "end-1c") == "Plain bold", "shown without markup"
assert tags_at(entry, "1.7") == ["rich_b"]
assert entry.get() == r"Plain $\mathbf{bold}$"
entry.focus_force()
entry.select_range(0, 5)
keys.settle(2)
keys.press(f"{MOD}+i")
keys.settle(2)
assert dialog.text_var.get() == r"$\mathit{Plain}$ $\mathbf{bold}$", dialog.text_var.get()
# x² in the field of the window
entry.icursor("end")
keys.type(" x2")
entry.select_range(entry.get("1.0", "end-1c").index("2"),
                   len(entry.get("1.0", "end-1c")))
dialog.symbol_bar.sup_btn.invoke()
keys.settle(2)
assert entry.get("1.0", "end-1c") == "Plain bold x²", entry.get("1.0", "end-1c")
assert int(entry.cget("height")) == 1, "one line: one line high"
entry.tag_remove("sel", "1.0", "end")
entry.icursor("end")
keys.press("Return")                           # Enter: a new line, the field grows
keys.type("second")
keys.settle(2)
assert entry.get("1.0", "end-1c") == "Plain bold x²\nsecond", entry.get("1.0", "end-1c")
assert int(entry.cget("height")) == 2, entry.cget("height")
assert "second" not in plot.ax.get_title(), "Enter does not apply"
keys.press("BackSpace", wait=1)
for _ in range(6):
    keys.press("BackSpace", wait=1)
assert int(entry.cget("height")) == 1, "back to one line high"
keys.press(f"{MOD}+Return")                    # Cmd/Ctrl+Enter applies
keys.settle(6)
# typed on after the bold word: bold as well, as in a word processor
assert plot.ax.get_title() == r"$\mathit{Plain}$ $\mathbf{bold\ x²}$", plot.ax.get_title()
assert "\n" not in entry.get("1.0", "end-1c")
# a title of two lines opens as two lines in its window
dialog.close() if hasattr(dialog, "close") else dialog.destroy()
keys.settle(4)
plot.set_text_value("text", "title", "Line one\nLine $\\mathbf{two}$")
keys.settle(2)
dialog = plot.edit_title()
keys.settle(8)
entry = dialog.text_entry
assert entry.get("1.0", "end-1c") == "Line one\nLine two", entry.get("1.0", "end-1c")
assert int(entry.cget("height")) == 2, "both lines are seen at once"
assert tags_at(entry, "2.6") == ["rich_b"]
dialog.close() if hasattr(dialog, "close") else dialog.destroy()
keys.settle(4)
print("the windows' text fields grow with the lines; Enter: new line, Cmd/Ctrl+Enter: apply ok")
box_window = plot.edit_note(note)
keys.settle(8)
keys.activate(box_window)


def find(widget, kind):
    for child in widget.winfo_children():
        if isinstance(child, kind):
            return child
        found = find(child, kind)
        if found is not None:
            return found
    return None


field = find(box_window, aplot.MultilineText)
assert field is not None
assert field.get("1.0", "end-1c") == "note\ntwo" and tags_at(field, "2.1") == ["rich_i"]
field.focus_force()
field.tag_remove("sel", "1.0", "end")
field.tag_add("sel", "1.0", "1.4")
keys.settle(2)
keys.press(f"{MOD}+b")
keys.settle(2)
assert field.get_text() == "$\\mathbf{note}$\n$\\mathit{two}$", field.get_text()
print("the property windows: fields show the styles, Cmd/Ctrl+B / I, x², Enter ok")

# a whole bold title draws its italic part and its exponent bold as well
plot.set_text_value("text", "title", r"Field $\mathit{E}$ in V m$^{-1}$")
plot.select_object("text", "title")
plot.toggle_selected_bold()
keys.settle(3)
seen = {}
original = matplotlib.mathtext.MathTextParser.parse


def spy(self, s, dpi=72, prop=None, **kw):
    seen[s] = (matplotlib.rcParams["mathtext.it"], matplotlib.rcParams["mathtext.rm"])
    return original(self, s, dpi, prop, **kw)


matplotlib.mathtext.MathTextParser.parse = spy
plot.ax.title.get_window_extent(plot.fig.canvas.get_renderer())
plot.fig.canvas.draw()
matplotlib.mathtext.MathTextParser.parse = original
title_parse = [v for k, v in seen.items() if "mathit{E}" in k]
assert title_parse and all(it.endswith(":bold:italic") and rm.endswith(":bold")
                           for it, rm in title_parse), seen
plot.toggle_selected_bold()
keys.settle(3)
print("a bold title: its formulas are bold as well ok")

# -- 4. the font of the diagram, saving, the exported program --------------------
families = aplot.font_families()
serif = next((f for f in ("DejaVu Serif", "Liberation Serif", "FreeSerif")
              if f in families), None)
if serif:
    plot.apply_font_family(serif, redraw=True)
    keys.settle(6)
    used = {}
    original = matplotlib.mathtext.MathTextParser.parse

    def spy(self, s, dpi=72, prop=None, **kw):
        used[s] = matplotlib.rcParams["mathtext.bf"], matplotlib.rcParams["mathtext.fontset"]
        return original(self, s, dpi, prop, **kw)

    matplotlib.mathtext.MathTextParser.parse = spy
    try:
        aplot.matplotlib.text._get_text_metrics_with_cache_impl.cache_clear()
    except AttributeError:
        pass
    plot.fig.canvas.draw()
    matplotlib.mathtext.MathTextParser.parse = original
    styled = [v for k, v in used.items() if "\\math" in k]
    assert styled and all(v == (f"{serif}:bold", "custom") for v in styled), used
    assert matplotlib.rcParams["mathtext.fontset"] != "custom" or \
        matplotlib.rcParams["mathtext.bf"] != f"{serif}:bold", \
        "the font of one diagram is not left in the settings of the program"
    print(f"the bold part is drawn in the font of the diagram ({serif}) ok")

project = os.path.join(HOME, "rich.aplt")
app.save_project(project, quiet=True)
keys.settle(4)
script = plot.to_script()
assert r"\\mathit{E}" in script or r"\mathit{E}" in script
if serif:
    assert "mathtext.fontset" in script and f"{serif}:bold" in script
path = os.path.join(HOME, "graph.py")
with open(path, "w", encoding="utf-8") as handle:
    handle.write(script)
run = subprocess.run([sys.executable, path], cwd=HOME, capture_output=True,
                     text=True, timeout=120,
                     env=dict(os.environ, MPLBACKEND="Agg"))
assert run.returncode == 0, run.stderr[-800:]
print("saved, and the exported program draws the bold part ok")

assert not errors, errors
keys.close()
print("ALL OK")
