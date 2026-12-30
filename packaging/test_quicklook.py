"""The Quick Look extensions inside the APlot.app of the .dmg, tested on
GitHub (packages.yml) with the installed program itself:

    APlot.app/Contents/MacOS/APlot --script test_quicklook.py REPORT THUMBNAIL

The extensions are found, macOS takes them and switches them on, and the
picture it makes of a graph is the one in the file.  THUMBNAIL is the
program built from macos/thumbnail.swift.  It changes the Quick Look of the
Mac it runs on: it is meant for a build machine.
"""
import io
import os
import subprocess
import sys
import tempfile
import time
import traceback
import zipfile
from pathlib import Path

report, thumbnail = sys.argv[1], sys.argv[2]
lines = []
try:
    os.environ["APLOT_FROZEN"] = "dmg"
    sys.path.insert(0, sys._MEIPASS)
    import aplot
    from PIL import Image

    found = aplot.quicklook_extensions()
    lines.append(f"APlot {aplot.APP_VERSION}: {[one.name for one in found]}")
    assert len(found) == 2, "the two extensions are not in APlot.app"
    assert aplot.set_up_quicklook(found, True), "macOS did not switch them on"
    for one in found:
        name = aplot.quicklook_identifier(one)
        lines.append(f"ok    {name}: {aplot.quicklook_state(name)}")

    # a graph whose picture is plain red, so that no icon looks like it
    # (in the home folder: macOS treats temporary folders differently)
    picture = io.BytesIO()
    Image.new("RGB", (400, 300), (255, 0, 0)).save(picture, "PNG")
    said = ""
    with tempfile.TemporaryDirectory(dir=Path.home()) as folder:
        for attempt in range(6):             # a new file each time: no cache
            graph = Path(folder) / f"graph{attempt}.aplt"
            with zipfile.ZipFile(graph, "w") as zipped:
                zipped.writestr("mimetype", "application/x-aplot")
                zipped.writestr("Thumbnails/thumbnail.png", picture.getvalue())
            said = subprocess.run([thumbnail, str(graph)], capture_output=True,
                                  text=True, timeout=60).stdout.strip()
            lines.append(f"      the Finder gets: {said}")
            if said.startswith("picture"):
                break
            time.sleep(5)
    red, green, blue = [int(one) for one in said.split()[1:]]
    assert red > 200 and green < 60 and blue < 60, said
    lines.append("ok    the picture of the graph")

    assert aplot.set_up_quicklook(found, False), "macOS did not switch them off"
    assert aplot.set_up_quicklook(found, True), "... and not on again"
    lines.append("ok    switched off and on again")
    lines.append("ALL OK")
except BaseException:
    lines.append("FAILED\n" + traceback.format_exc())
Path(report).write_text("\n".join(lines) + "\n", encoding="utf-8")
sys.exit(0 if lines[-1] == "ALL OK" else 1)
