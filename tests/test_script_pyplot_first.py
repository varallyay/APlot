"""Headless test (1.10.1): a script draws with matplotlib.pyplot before
`aplot.Graph`.

Importing aplot chose the Tk backend for the whole script, so a script
that asked for "Agg" drew its pyplot figures in Tk windows after all, and
the hidden session of `Graph` started after one of those never finished
starting (it hung on macOS).  Now the script keeps its backend; pyplot and
APlot figures come in any order, `matplotlib.rcdefaults()` included; and a
pyplot figure still open in a Tk window is named in the error.  Each case
runs in a Python of its own, as a script does.
"""
import os, subprocess, sys, tempfile, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
APLOT = os.path.join(HERE, "..")
HOME = tempfile.mkdtemp()


def run(body, timeout=120):
    code = textwrap.dedent(f"""
        import os, sys
        sys.path.insert(0, {APLOT!r})
        import numpy as np, pandas as pd, matplotlib
        TABLE = pd.DataFrame({{"x": np.arange(6.0), "y": np.arange(6.0) ** 2}})
        OUT = {HOME!r}
    """) + textwrap.dedent(body)
    result = subprocess.run([sys.executable, "-c", code], capture_output=True,
                             text=True, timeout=timeout,
                             env={**os.environ, "HOME": HOME})
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


# -- 1. Agg chosen, aplot imported first, pyplot draws before Graph ------------
out = run("""
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import aplot
    assert matplotlib.get_backend().lower() == "agg", matplotlib.get_backend()
    for turn in range(2):
        matplotlib.rcdefaults()
        fig, ax = plt.subplots()
        ax.plot(TABLE["x"], TABLE["y"])
        fig.savefig(os.path.join(OUT, f"mpl{turn}.pdf"), bbox_inches="tight")
        plt.close(fig)
        graph = aplot.Graph(TABLE, style="line")
        graph.export(os.path.join(OUT, f"aplot{turn}.pdf"))
    assert matplotlib.get_backend().lower() == "agg", matplotlib.get_backend()
    print("agg kept")
""")
assert "agg kept" in out, out
for name in ("mpl0", "aplot0", "mpl1", "aplot1"):
    assert os.path.getsize(os.path.join(HOME, name + ".pdf")) > 0, name
print("pyplot before and after Graph, the backend of the script kept ok")

# -- 2. pyplot imported and drawn before aplot is imported at all --------------
out = run("""
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    ax.plot([1, 2, 3])
    fig.savefig(os.path.join(OUT, "first.png"))
    plt.close(fig)
    import aplot
    aplot.Graph(TABLE).export(os.path.join(OUT, "second.pdf"))
    print("done", matplotlib.get_backend())
""")
assert "done agg" in out.lower(), out
print("aplot imported after pyplot has drawn ok")

# -- 3. a pyplot figure still open in a Tk window is named in the error -------
out = run("""
    matplotlib.use("TkAgg")
    import matplotlib.pyplot as plt
    import aplot
    fig, ax = plt.subplots()
    try:
        aplot.Graph(TABLE)
    except aplot.APlotError as error:
        assert "plt.close" in str(error), error
        print("named")
    plt.close(fig)
    aplot.Graph(TABLE).export(os.path.join(OUT, "after_close.pdf"))
    print("after close ok")
""")
assert "named" in out and "after close ok" in out, out
print("an open pyplot window is named in the error ok")

print("ALL OK")
