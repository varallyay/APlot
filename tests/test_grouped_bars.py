"""Headless test (1.13.0): the grouped bar chart, and bar colours from a program.

`Grouped Bar Chart` (`grouped_bar`) puts the bars of its columns side by side
at each X: one group for both Y axes, in the order of the legend, each column
in an equal place of the group.  The group closes up when a column leaves it
or changes its style, and the exported matplotlib program puts the bars where
the diagram does.  `Diagram.curve(color=...)` colours the bars of a bar chart
and of a histogram too (before, they kept the colours of the palette), and
`bar={...}` sets the bar settings.  The numbers are those of a comparison of
two mode solvers: the difference of the effective index of four modes."""
import json, os, subprocess, sys, tempfile

HOME = tempfile.mkdtemp()
os.environ["HOME"] = HOME
FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, FOLDER)

import numpy as np
import pandas as pd
import aplot

OUT = tempfile.mkdtemp()


def out(name):
    return os.path.join(OUT, name)


def raises(what, function, *args, **kwargs):
    try:
        function(*args, **kwargs)
    except aplot.APlotError as error:
        assert what in str(error), (what, str(error))
        return str(error)
    raise AssertionError(f"no APlotError for {what!r}")


def bars(window, column):
    """(centre, width, on the left axes) of every bar of one curve; a missing
    value leaves an empty bar (of no height), which is not counted."""
    container = window.bar_containers[column]
    return [(round(p.get_x() + p.get_width() / 2, 6), round(p.get_width(), 6),
             p.axes is window.ax) for p in container.patches
            if np.isfinite(p.get_height())]


def window_of(graph):
    graph.export(out("draw.png"), dpi=60)          # draws it in the hidden app
    return aplot._ScriptSession.current.app.open_windows()[0]


# -- 0. the style is offered like the others ------------------------------------
codes = [code for _, code, _ in aplot.PLOT_STYLES]
assert codes.index("grouped_bar") == codes.index("stacked_bar") + 1, codes
assert "grouped_bar" in aplot.BAR_STYLES and "grouped_bar" in aplot.STACK_CONTAINERS
assert "grouped_bar" in aplot.PLOT_ICON_PAINTERS
assert aplot.SeriesStyleDialog.SECTIONS["grouped_bar"] == ("bar_box",)
print("the grouped bar chart is a plot style with its icon and settings ok")

# -- 1. one group for both Y axes ------------------------------------------------
modes = ["TE0", "TE1", "TM0", "TM1"]
table = pd.DataFrame({"Mode": modes, "SiN 300 nm": [1.4, 0.9, -0.7, 4.6],
                      "SiN 400 nm": [1.1, 1.3, -0.8, 1.1],
                      "loss (dB)": [0.5, 0.2, 0.3, 0.1]})
graph = aplot.Graph(table, style="grouped_bar")
d = graph.diagram()
(d.curve("SiN 300 nm", color="#E07A3F")
 .curve("SiN 400 nm", color="#2B7BB9", bar={"alpha": 0.5, "hatch": "//"})
 .curve("loss (dB)", axis="right", color="#00A896"))
saved = graph.save(out("grouped.aplt"))
window = window_of(aplot.Graph.open(saved))
slot = 0.8 / 3
for k, column in enumerate(["SiN 300 nm", "SiN 400 nm", "loss (dB)"]):
    got = bars(window, column)
    want = [(round(i + (k - 1) * slot, 6), round(slot, 6), column != "loss (dB)")
            for i in range(1, 5)]
    assert got == want, (column, got, want)
print("three columns, two on the left axis and one on the right, share each group ok")

# -- 2. colours and bar settings from a program -----------------------------------
state = aplot.read_project_document(saved)["plots"][0]
cfg = {c["column"]: c["bar_cfg"] for c in state["series"]}
assert cfg["SiN 300 nm"]["color"] == "#E07A3F" == cfg["SiN 300 nm"]["edgecolor"], cfg
assert cfg["SiN 400 nm"]["color"] == "#2B7BB9" and cfg["SiN 400 nm"]["alpha"] == 0.5
assert cfg["SiN 400 nm"]["hatch"] == "//"
face = window.bar_containers["SiN 300 nm"].patches[0].get_facecolor()
assert np.allclose(face[:3], [0xE0 / 255, 0x7A / 255, 0x3F / 255]), face
assert window.bar_containers["SiN 400 nm"].patches[0].get_hatch() == "//"
# an edge of another colour than the bar keeps its own colour
d.curve("SiN 300 nm", bar={"edgecolor": "#000000"}).curve("SiN 300 nm", color="#123456")
one = d._curve("SiN 300 nm")["bar_cfg"]
assert (one["color"], one["edgecolor"]) == ("#123456", "#000000"), one
raises("a bar has no setting 'colour'", d.curve, "SiN 300 nm", bar={"colour": "red"})
raises("bar is a dict", d.curve, "SiN 300 nm", bar=0.5)
# a histogram follows the colour of its curve as well
counts = aplot.Graph(pd.DataFrame({"x": np.random.default_rng(1).normal(size=200)}),
                     style="histogram")
counts.diagram().curve("x", color="#9B59B6")
hist = window_of(counts)
face = hist.bar_containers["hist_x"].patches[0].get_facecolor()
assert np.allclose(face[:3], [0x9B / 255, 0x59 / 255, 0xB6 / 255]), face
print("curve(color=...) colours bars and histograms, bar={...} sets the bars ok")

# -- 3. the group closes up and follows the width ---------------------------------
window = window_of(aplot.Graph.open(saved))
window.series_style["SiN 400 nm"] = "bar"          # leaves the group
window.refresh_series_visuals("SiN 400 nm")
assert window.grouped_columns() == ["SiN 300 nm", "loss (dB)"], window.grouped_columns()
assert bars(window, "SiN 300 nm")[0] == (0.8, 0.4, True), bars(window, "SiN 300 nm")
assert bars(window, "loss (dB)")[0] == (1.2, 0.4, False), bars(window, "loss (dB)")
assert bars(window, "SiN 400 nm")[0] == (1.0, 0.8, True)   # a plain bar again
window.series_style["SiN 400 nm"] = "grouped_bar"  # and back
window.refresh_series_visuals("SiN 400 nm")
assert bars(window, "loss (dB)")[0] == (round(1 + slot, 6), round(slot, 6), False)
# the width of the first column is the width of the whole group
window.bar_cfg["SiN 300 nm"]["width"] = 0.6
window.refresh_series_visuals("SiN 300 nm")
assert bars(window, "SiN 400 nm")[0] == (1.0, 0.2, True), bars(window, "SiN 400 nm")
assert bars(window, "SiN 300 nm")[0] == (0.8, 0.2, True), bars(window, "SiN 300 nm")
# a new width in the property window of any grouped column is the group's
window.apply_bar_cfg("loss (dB)", {**window.bar_cfg["loss (dB)"], "width": 0.9})
assert {window.bar_cfg[c]["width"] for c in window.grouped_columns()} == {0.9}
assert bars(window, "SiN 300 nm")[0] == (0.7, 0.3, True), bars(window, "SiN 300 nm")
# a column taken out of the sheet leaves the group
window.update_data(table.drop(columns=["SiN 400 nm"]))
assert window.grouped_columns() == ["SiN 300 nm", "loss (dB)"]
assert bars(window, "SiN 300 nm")[0] == (0.775, 0.45, True), bars(window, "SiN 300 nm")
# ... and so is a width given by a program to one of them
d.curve("SiN 400 nm", bar={"width": 0.5})
assert {c["bar_cfg"]["width"] for c in d.state["series"]} == {0.5}
print("the group closes up when a column leaves it and has one width ok")

# -- 4. numeric X with a step of 10 and a missing value ---------------------------
steps = aplot.Graph(pd.DataFrame({"L (um)": [0.0, 10.0, 20.0],
                                  "a": [1.0, np.nan, 3.0], "b": [2.0, 1.0, 0.5]}),
                    style="grouped_bar")
window = window_of(steps)
assert [b[:2] for b in bars(window, "a")] == [(-2.0, 4.0), (18.0, 4.0)], bars(window, "a")
assert [b[:2] for b in bars(window, "b")] == [(2.0, 4.0), (12.0, 4.0), (22.0, 4.0)]
print("the group takes the step of the X values (here 10) ok")

# -- 5. plain and stacked bars are as before --------------------------------------
plain = window_of(aplot.Graph(table.iloc[:, :3], style="bar"))
assert bars(plain, "SiN 300 nm")[0] == (1.0, 0.8, True)
assert bars(plain, "SiN 400 nm")[0] == (1.0, 0.8, True)
pile = window_of(aplot.Graph(table.iloc[:, :3], style="stacked_bar"))
assert bars(pile, "SiN 400 nm")[0] == (1.0, 0.8, True)
assert pile.bar_containers["SiN 400 nm"].patches[0].get_y() == 1.4
print("plain and stacked bars stand where they did ok")

# -- 6. the matplotlib program draws the bars in the same places ------------------
window = window_of(aplot.Graph.open(saved))
script = window.to_script()
compile(script, "grouped.py", "exec")
assert "+ 0.266666666667" in script and "- 0.266666666667" in script, script
program = out("grouped.py")
with open(program, "w", encoding="utf-8") as handle:
    handle.write(script + "\nimport json\nprint(json.dumps({name: [[p.get_x() + "
                 "p.get_width() / 2, p.get_width()] for p in value.patches] for "
                 "name, value in dict(globals()).items() if name.startswith('bars_')}))\n")
run = subprocess.run([sys.executable, program], capture_output=True, text=True,
                     env={**os.environ, "MPLBACKEND": "Agg"}, cwd=OUT, timeout=300)
assert run.returncode == 0, run.stderr
drawn = json.loads(run.stdout.strip().splitlines()[-1])
for k, column in enumerate(["SiN 300 nm", "SiN 400 nm", "loss (dB)"], start=1):
    got = [(round(x, 6), round(w, 6)) for x, w in drawn[f"bars_s{k}"]]
    assert got == [b[:2] for b in bars(window, column)], (column, got)
print("the exported matplotlib program draws the same groups ok")

# -- 7. the version that brought it ----------------------------------------------
assert aplot.version_tuple(aplot.APP_VERSION) >= aplot.version_tuple("1.13.0")
assert "| 1.13.0 | 2026-12-17 |" in aplot.VERSION_HISTORY
assert "Grouped Bar Chart" in aplot.DOCUMENTATION
print("ALL OK")
