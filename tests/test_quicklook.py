"""Test (1.16.1): the Quick Look extensions inside the APlot of the .dmg.

Nothing of the Mac it runs on is touched: the applications are folders made
here, and the tools of macOS (pluginkit, lsregister, qlmanage) are played.

* only a self-contained APlot.app that has the extensions, in its own place
  (not on the disk image, not moved aside by macOS), sets them up;
* they are switched on at the first start, once for a version and a place;
  a later version does not switch them on again when the user switched them
  off in the System Settings; the setting switches them off and on;
* the separate `APlot Quick Look.app` is removed when the user says so, once
  asked, and nothing else that only has its name.
"""
import os, plistlib, sys, tempfile, time
from pathlib import Path

HOME = Path(tempfile.mkdtemp()).resolve()
os.environ["HOME"] = str(HOME)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import tkinter as tk
import aplot

os.environ.pop("APLOT_FROZEN", None)
IDS = [aplot.QUICKLOOK_ID + ".preview", aplot.QUICKLOOK_ID + ".thumbnail"]


def bundle(place, identifier):
    contents = Path(place) / "Contents"
    for folder, name in ((contents, identifier),
                         (contents / "PlugIns" / "APlotPreview.appex" / "Contents", IDS[0]),
                         (contents / "PlugIns" / "APlotThumbnail.appex" / "Contents", IDS[1])):
        folder.mkdir(parents=True)
        (folder / "Info.plist").write_bytes(plistlib.dumps({"CFBundleIdentifier": name}))
    (contents / "MacOS").mkdir()
    (contents / "MacOS" / "APlot").write_text("")
    return Path(place)


class Mac:
    """pluginkit as it behaves: an extension it was told about is there
    only a moment later, and is used only when it was switched on."""
    def __init__(self, slow=2, broken=False):
        self.state, self.calls, self.slow, self.broken = {}, [], slow, broken

    def __call__(self, command, timeout=0):
        command = [str(one) for one in command]
        self.calls.append(command)
        if command[0] != aplot.PLUGINKIT:
            return 0, ""
        if command[1] == "-a" and not self.broken:
            name = aplot.quicklook_identifier(command[2])
            self.state.setdefault(name, ["", self.slow])
        elif command[1] == "-e" and command[-1] in self.state:
            self.state[command[-1]][0] = {"use": "+", "ignore": "-"}[command[2]]
        elif command[1] == "-m" and command[-1] in self.state:
            one = self.state[command[-1]]
            if one[1] > 0:
                one[1] -= 1
                return 0, "  (no matches)\n"
            return 0, f"{one[0] or ' '}    {command[-1]}(1.16.1)\n"
        return 0, ""

    def shown(self):
        return {name: one[0] for name, one in self.state.items()}

    def switches(self):
        return [one for one in self.calls if one[1:2] == ["-e"]]


# -- 1. which APlot has them ----------------------------------------------------
app_bundle = bundle(HOME / "Applications" / "APlot.app", "hu.feti.aplot")
program = app_bundle / "Contents" / "MacOS" / "APlot"
find = lambda path=program, platform="darwin": aplot.quicklook_extensions(path, platform)
assert find() == [], "an APlot on the computer's own Python"
os.environ["APLOT_FROZEN"] = "dmg"
assert [one.name for one in find()] == ["APlotPreview.appex", "APlotThumbnail.appex"]
assert find(platform="linux") == [] and find(platform="win32") == []
assert find(HOME / "bin" / "python3") == []
aside = bundle(HOME / "AppTranslocation" / "X" / "d" / "APlot.app", "hu.feti.aplot")
assert find(aside / "Contents" / "MacOS" / "APlot") == [], "moved aside by macOS"
print("the APlot that has the extensions is known ok")

# -- 2. on, off, and left alone ----------------------------------------------------
extensions = find()
mac = Mac()
assert aplot.set_up_quicklook(extensions, True, mac, wait=0)
assert mac.shown() == {IDS[0]: "+", IDS[1]: "+"}
assert mac.calls[0][:2] == [aplot.LSREGISTER, "-f"] and mac.calls[0][2] == str(app_bundle)
assert aplot.set_up_quicklook(extensions, False, mac, wait=0)
assert mac.shown() == {IDS[0]: "-", IDS[1]: "-"}
before = len(mac.switches())
assert aplot.set_up_quicklook(extensions, None, mac, wait=0)
assert mac.shown() == {IDS[0]: "-", IDS[1]: "-"} and len(mac.switches()) == before
assert not aplot.set_up_quicklook(extensions, True, Mac(broken=True), wait=0, tries=3)
assert aplot.set_up_quicklook(extensions, False, Mac(broken=True), wait=0, tries=3)
assert not aplot.set_up_quicklook([], True, mac)
print("they are switched on, off, and left as the user has them ok")

# -- 3. in the program ---------------------------------------------------------------
mac = Mac()
real_set_up = aplot.set_up_quicklook
answers, said, warned = [], [], []
aplot.quicklook_extensions = lambda *a, **k: extensions
aplot.set_up_quicklook = lambda found, switch=None: real_set_up(
    found, switch, mac, wait=0, tries=4)
real_remove = aplot.remove_quicklook_addon
aplot.remove_quicklook_addon = lambda one: real_remove(one, mac)
real_old = aplot.old_quicklook_addons
aplot.old_quicklook_addons = lambda: real_old([HOME / "Applications", HOME / "Other"])
aplot.messagebox.askyesno = lambda *a, **k: (said.append(a), answers.pop(0))[1]
aplot.messagebox.showwarning = lambda *a, **k: warned.append(a)
aplot.messagebox.showinfo = lambda *a, **k: None

errors = []
root = tk.Tk()
root.report_callback_exception = lambda kind, value, tb: errors.append(value)
settings = aplot.Config(HOME / "settings.json")
app = aplot.App(root, settings)


def settle(seconds=0.5):
    end = time.time() + seconds
    while time.time() < end:
        root.update()
        time.sleep(0.01)


addon = bundle(HOME / "Applications" / aplot.QUICKLOOK_ADDON, aplot.QUICKLOOK_ID)
other = bundle(HOME / "Other" / aplot.QUICKLOOK_ADDON, "com.example.other")
answers.append(True)
assert app.refresh_quicklook() is True
settle()
assert not addon.exists() and other.exists(), "only the add-on itself is removed"
assert app_bundle.exists() and len(said) == 1
assert mac.shown() == {IDS[0]: "+", IDS[1]: "+"}
assert app.refresh_quicklook() is False, "once is enough"
again = aplot.Config(HOME / "settings.json")
assert again.get("quicklook_state", "switched") == "on"

# off in the System Settings, then a new version: it stays off
mac.state[IDS[1]][0] = "-"
version, aplot.APP_VERSION = aplot.APP_VERSION, "9.9.9"
assert app.refresh_quicklook() is True
settle()
aplot.APP_VERSION = version
assert mac.shown() == {IDS[0]: "+", IDS[1]: "-"}
assert settings.get("quicklook_state", "installed").startswith("9.9.9|")

# the page of the settings, and what saving it does
dialog = app.open_settings()
settle(0.2)
tabs = [dialog.notebook.tab(one, "text") for one in dialog.notebook.tabs()]
assert "Quick Look" in tabs, tabs
dialog.close()
settings.set("quicklook", "enabled", False)
app._settings_saved()
settle()
assert mac.shown() == {IDS[0]: "-", IDS[1]: "-"}
settings.set("quicklook", "enabled", True)
app._settings_saved()
settle()
assert mac.shown() == {IDS[0]: "+", IDS[1]: "+"} and not warned
aplot.quicklook_extensions = lambda *a, **k: []
dialog = app.open_settings()
assert "Quick Look" not in [dialog.notebook.tab(one, "text")
                            for one in dialog.notebook.tabs()]
dialog.close()
assert app.refresh_quicklook() is False
aplot.quicklook_extensions = lambda *a, **k: extensions

# "No" keeps the add-on, and is not asked again
bundle(addon, aplot.QUICKLOOK_ID)
settings.set("quicklook_state", "asked_old", False)
settings.set("quicklook_state", "installed", "")
answers.append(False)
app.refresh_quicklook()
settle()
assert addon.exists() and len(said) == 2
settings.set("quicklook_state", "installed", "")
app.refresh_quicklook()
settle()
assert len(said) == 2
# macOS does not take them: told only when the user asked, tried again
mac = Mac(broken=True)
settings.set("quicklook_state", "switched", "")
app.refresh_quicklook()
settle()
assert not warned and settings.get("quicklook_state", "switched") == ""
app.refresh_quicklook(asked=True)
settle()
assert len(warned) == 1
assert not errors, errors
print("the first start, an update, the settings and the old add-on ok")

print("ALL OK")
