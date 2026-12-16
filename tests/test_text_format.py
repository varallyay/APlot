"""Headless test (1.11.0): the second toolbar row - text style and symbols.

* `B` / `I` on the title, an axis label, a legend box and a text box, the
  `Align` box on the title and a text box (not on an axis label), each one
  Undo step, mirrored on the row when the object is selected again;
* bold / italic / alignment are saved with the graph, come back from the
  file and are written into the exported matplotlib program;
* `Ω Symbols ▾` and the quick symbols write into the text being edited in
  place, or start a new text box when nothing is selected; `x²` / `x₂`
  wrap the selected text in `$^{...}$` / `$_{...}$` (Entry and Text);
* the multi-line text box window: Enter is a new line, the text keeps it;
* the automatic title: `Data vs x` without names, `{y} vs {x}` with them,
  following a renamed column - a title written by hand is never replaced.
"""
import os, sys, tempfile, time

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
from tkinter import ttk
import numpy as np
import pandas as pd
import aplot

for name in ("showinfo", "showwarning", "showerror"):
    setattr(aplot.messagebox, name, lambda *a, **k: None)
aplot.messagebox.askyesno = lambda *a, **k: True
aplot.messagebox.askyesnocancel = lambda *a, **k: False

errors = []
root = tk.Tk()
root.report_callback_exception = lambda kind, value, tb: errors.append(value)
app = aplot.App(root, aplot.Config(os.path.join(HOME, "settings.json")))


def settle(times=4, pause=0.03):
    for _ in range(times):
        root.update()
        time.sleep(pause)
        root.update()


# -- 1. the automatic title ----------------------------------------------------
assert aplot.DEFAULTS["plot"]["title_template"] == "{y} vs {x}"
x = np.linspace(0.0, 4.0, 9)
app.table.set_dataframe(pd.DataFrame({"X": x, "Y1": x, "Y2": -x}), check_all=True)
settle(2)
plain = app.open_plot("line")
settle(8)
assert plain.ax.get_title() == "Data vs x", plain.ax.get_title()
assert plain.ax.get_ylabel() == "Y values"
plain.close_window()
settle(4)
app.table.set_dataframe(pd.DataFrame({"time [s]": x, "U [V]": x * 2}), check_all=True)
settle(2)
plot = app.open_plot("line_symbol")
settle(8)
assert plot.ax.get_ylabel() == "U [V]", "one named curve names the Y axis"
assert plot.ax.get_title() == "U [V] vs time [s]", plot.ax.get_title()
app.table.rename_column("U [V]", "Voltage")
settle(4)
assert plot.ax.get_ylabel() == "Voltage", plot.ax.get_ylabel()
assert plot.ax.get_title() == "Voltage vs time [s]", plot.ax.get_title()
assert "Voltage vs time" in plot.title(), plot.title()
# a title written by hand stays
plot.set_text_value("text", "title", "My own title")
cfg = dict(plot.axis_cfg["x"]); cfg["label"] = "t"
plot.apply_axis("x", cfg)
settle(2)
assert plot.ax.get_title() == "My own title", plot.ax.get_title()
print("automatic titles: Data vs x, {y} vs {x}, they follow names, own titles stay ok")

# -- 2. B / I / Align on each kind of text ------------------------------------
app.table.set_dataframe(pd.DataFrame({"x": x, "a": x, "b": x * x}), check_all=True)
settle(2)
plot = app.open_plot("line_symbol")
settle(8)
app.forget_undo()


def select(kind, key):
    plot.select_object(kind, key)
    plot._sync_format_toolbar()
    settle(1)


select("text", "title")
assert plot.toggle_selected_bold() and plot.ax.title.get_fontweight() in ("bold", 700)
assert plot.bold_button._active, "the row shows it"
assert plot.toggle_selected_italic() and plot.ax.title.get_fontstyle() == "italic"
assert plot.set_selected_align("Right")
assert plot.ax.title._multialignment == "right"
app.undo_step(); settle(2)
assert plot.fonts["title_align"] == "center", "one Undo step for each"
app.undo_step(); settle(2)
assert plot.ax.title.get_fontstyle() == "normal"
app.redo_step(); app.redo_step(); settle(2)
select("text", "x")
assert not plot.bold_button._active
assert plot.toggle_selected_bold()
assert plot.ax.xaxis.label.get_fontweight() in ("bold", 700)
assert plot.set_selected_align("Center") is False, "no alignment for an axis label"
select("legend", "a")
assert plot.toggle_selected_italic()
legend = plot.legends["a"]
assert all(t.get_fontstyle() == "italic" for t in legend.get_texts())
note = plot.add_note((0.3, 0.3), text="line one\nline two")
select("note", note)
plot.toggle_selected_bold(); plot.set_selected_align("Center")
artist = plot.notes[note] if hasattr(plot, "notes") else None
assert plot.note_state[note]["weight"] == "bold"
assert plot.note_state[note]["align"] == "center"
select("text", "title")
assert plot.bold_button._active and plot.align_toolbar_var.get() == "Right"
select("note", note)
assert plot.align_toolbar_var.get() == "Center"
plot.clear_group()
plot.selection = None
assert plot.toggle_selected_bold() is False, "nothing selected: a word, no change"
print("B / I / Align on title, axis label, legend and text box ok")

# -- 3. saved, opened again, exported ------------------------------------------
state = plot.to_state()
assert state["title"]["weight"] == "bold" and state["title"]["style"] == "italic"
assert state["title"]["align"] == "right"
assert state["axes"]["x"]["label_weight"] == "bold"
entry = next(s for s in state["series"] if s["column"] == "a")
assert entry["legend_style"] == "italic"
saved_note = next(n for n in state["notes"] if n["name"] == str(note))
assert saved_note["weight"] == "bold" and saved_note["align"] == "center"
path = os.path.join(HOME, "styled.aplt")
app.save_project(path, quiet=True)
app.new_graph()
settle(4)
assert app.load_project(path)
settle(10)
again = app.open_windows()[-1]
assert again.ax.title.get_fontweight() in ("bold", 700)
assert again.ax.title.get_fontstyle() == "italic"
assert again.ax.xaxis.label.get_fontweight() in ("bold", 700)
assert all(t.get_fontstyle() == "italic" for t in again.legends["a"].get_texts())
assert again.note_state[note]["align"] == "center"
script = again.to_script()
assert "fontweight='bold'" in script and "fontstyle='italic'" in script
assert "multialignment='right'" in script and "multialignment='center'" in script
compile(script, "exported.py", "exec")
print("bold, italic, alignment: saved, opened again, exported ok")

# -- 4. symbols and super/subscripts -------------------------------------------
plot = again
entry = ttk.Entry(root)
entry.pack()
entry.insert(0, "x2")
entry.selection_range(1, 2)
assert aplot.wrap_script_in_widget(entry, "sup")
assert entry.get() == "x$^{2}$", entry.get()
entry.delete(0, "end")
assert aplot.wrap_script_in_widget(entry, "sub")
assert entry.get() == "$_{}$" and entry.index("insert") == 3
assert aplot.insert_into_text_widget(entry, "λ")
assert entry.get() == "$_{λ}$", entry.get()
text = tk.Text(root, height=2)
text.pack()
text.insert("1.0", "ab")
text.tag_add("sel", "1.0", "1.1")
aplot.wrap_script_in_widget(text, "sub")
assert text.get("1.0", "end-1c") == "$_{a}$b", text.get("1.0", "end-1c")
# the x² / x₂ buttons: Unicode characters on a selection (Entry and Text),
# back again when pressed on them, mathtext where Unicode has none
entry.delete(0, "end"); entry.insert(0, "m2 s-1")
entry.selection_range(1, 2)
assert aplot.script_selection_in_widget(entry, "sup")
assert entry.get() == "m² s-1", entry.get()
entry.selection_range(4, 6)
aplot.script_selection_in_widget(entry, "sup")
assert entry.get() == "m² s⁻¹", entry.get()
aplot.script_selection_in_widget(entry, "sup")       # again: plain again
assert entry.get() == "m² s-1", entry.get()
entry.delete(0, "end"); entry.insert(0, "xq")
entry.selection_range(1, 2)
aplot.script_selection_in_widget(entry, "sup")
assert entry.get() == "x$^{q}$", entry.get()
text.delete("1.0", "end"); text.insert("1.0", "vmax H2O")
text.tag_add("sel", "1.1", "1.4")
aplot.script_selection_in_widget(text, "sub")
text.tag_remove("sel", "1.0", "end"); text.tag_add("sel", "1.6", "1.7")
aplot.script_selection_in_widget(text, "sub")
assert text.get("1.0", "end-1c") == "vₘₐₓ H₂O", text.get("1.0", "end-1c")
assert aplot.script_text("$^{10}$", "sup") == "¹⁰"
assert "lambda" in aplot.symbol_description("λ")
for _tab, groups in aplot.SCIENTIFIC_SYMBOL_TABS:
    for _head, chars in groups:
        assert len(chars) == len(set(chars)), _head
greek = aplot.SCIENTIFIC_SYMBOL_TABS[0][1]
assert len(greek[0][1]) == 30 and len(greek[1][1]) == 24
# the palette inserts at the cursor of the text edited in place
select("text", "title")
editor = plot.begin_inline_edit("text", "title")
settle(2)
editor.delete("1.0", "end")
editor.insert("1.0", "T = 300 K")
popup = plot.open_toolbar_symbols()
settle(4)
assert popup is not None and popup.winfo_exists()
assert len(popup.notebook.tabs()) == 4
popup.symbol_buttons["α"].event_generate("<Button-1>")
settle(4)
assert plot._inline is not None, "the editor stays open while the palette is used"
assert editor.get("1.0", "end-1c").endswith("α"), editor.get("1.0", "end-1c")
assert "Inserted" in popup.status_var.get()
assert plot.open_toolbar_symbols() is None, "a second click closes it"
plot.commit_inline_edit()
settle(4)
assert "α" in plot.ax.get_title()
# nothing selected: a quick symbol starts a new text box
plot.selection = None
count = len(plot.note_state)
plot.insert_symbol_from_toolbar("Δ")
settle(4)
assert len(plot.note_state) == count + 1 and plot._inline is not None
plot.commit_inline_edit()
settle(2)
newest = list(plot.note_state)[-1]
assert "Δ" in plot.note_state[newest]["text"], plot.note_state[newest]
print("symbols, x² / x₂, the palette and the quick symbols ok")

# -- 5. the multi-line text box window -------------------------------------
dialog = plot.edit_note(newest)
settle(6)
assert dialog.multiline and isinstance(dialog.text_widget, aplot.MultilineText)
dialog.text_widget.set_text("first\nsecond")
dialog.text_widget._to_var()
dialog.align_var.set("Right")
dialog.apply()
settle(4)
assert plot.note_state[newest]["text"] == "first\nsecond"
assert plot.note_state[newest]["align"] == "right"
dialog.close()
settle(2)
# the title window has the style fields
title_dialog = plot.edit_title()
settle(4)
assert title_dialog.bold_var is not None and title_dialog.align_var is not None
title_dialog.italic_var.set(False)
title_dialog.apply()
settle(2)
assert plot.fonts["title_style"] == "normal"
title_dialog.close()
print("the multi-line text box window and the title window ok")

assert not errors, errors
print("ALL OK")
