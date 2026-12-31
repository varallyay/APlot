<img src="icon.png" width="96" alt="APlot graphing with a broadened spectra icon.">

# APlot - Data Visualizer

APlot is a small desktop program for typing or loading tabular data and
turning it into a Matplotlib diagram whose every detail can be changed by
clicking on it.  It is a **single Python file**.

**Website:** <https://varallyay.github.io/aplot.html> - features,
screenshots, downloads and how to cite APlot.

**How to cite:** Z. Várallyay, “APlot – Data Visualizer,” Zenodo, 2026,
doi: [10.5281/zenodo.24778936](https://doi.org/10.5281/zenodo.24778936).
`Help > About APlot` shows the same, with a `Copy citation` button and
the website as a link.

Start it with:

    python3 aplot.py

The first start on a Mac or on Linux opens a small window that offers to
**install APlot - only for you, or for every user of the computer** (see
`Installing APlot` below).  It is asked once; `Install APlot...` in the
menu does it at any time.

It also answers a few questions on the command line:

    python3 aplot.py --help          what these are
    python3 aplot.py --version       which APlot this is
    python3 aplot.py --check-update  is there a newer one on GitHub?
    python3 aplot.py --update        download and install it
    python3 aplot.py FILE.aplt       start with that graph open
    python3 aplot.py --icon FILE     write the icon into a PNG file
    python3 aplot.py --export GRAPH.aplt          the pictures of a saved graph
    python3 aplot.py --template STYLE.aplt DATA.csv
                                     other data with the look of a saved
                                     graph (see `Pictures from the command line`)
    python3 aplot.py --make-app      macOS: install APlot.app without the
                                     window (for scripts, see below)
    python3 aplot.py --install-desktop   Linux: the same without the
                                         window (for scripts, see below)


## Version

This is **APlot 1.16.2 (2026-12-31)**.  The number is written in one place
only, `APP_VERSION` near the top of `aplot.py` (with `APP_VERSION_DATE`
beside it); the About window, `python3 aplot.py --version`, APlot.app on a
Mac and every saved `.aplt` file (`application_version` in
`document.json`) all read it from there.

The numbers follow **Semantic Versioning**, `MAJOR.MINOR.PATCH`:

| Step | Example | When |
| --- | --- | --- |
| PATCH | 1.0.0 -> 1.0.1 | a fix: nothing new to learn, the files stay the same |
| MINOR | 1.0.1 -> 1.1.0 | something new; every older `.aplt` file still opens |
| MAJOR | 1.1.0 -> 2.0.0 | a change older versions cannot follow, such as a new kind of `.aplt` file |

A release is made in four small steps: raise `APP_VERSION` and set
`APP_VERSION_DATE`, write the same number into the description at the top
of `aplot.py`, add a line at the top of the table in
`VERSION_HISTORY.md` and the same line in `VERSION_HISTORY` of `aplot.py`
(the program carries the history too), and - with git keeping the history
of the code - commit and tag it:

    git commit -am "APlot 1.0.1"
    git tag -a v1.0.1 -m "APlot 1.0.1"

`git log` then lists every change, `git diff v1.0.0 v1.0.1` shows what a
release changed, and `git checkout v1.0.0` brings back an older version
exactly as it was.  Pushing the tag (`git push origin v1.0.1`) also builds
every installable package on GitHub (see `Installable packages`).

**Publishing a release** for everybody's `Check for updates` is pushing
the new `aplot.py`, `README.md` and `VERSION_HISTORY.md` to the `main`
branch of <https://github.com/varallyay/APlot> - the updates read the
version from the `aplot.py` there, and what is new from the
`VERSION_HISTORY.md` there.  When the Quick Look extensions of the Mac have changed,
raise `QUICKLOOK_VERSION` (next to `APP_VERSION`) and push the new
`APlotQuickLook.zip` too: an update then tells Mac users to build them
again.

### Tests

The `tests` folder beside `aplot.py` holds the tests of the program, one
Python file for each part (`test_*.py`).  Each test starts APlot in a
home folder of its own, so your settings and files are never touched, and
prints `ALL OK` when everything worked.  One test is run with

    python3 tests/test_about_window.py

and all of them, with a line for each, with

    sh tests/runall.sh

On Linux `runall.sh` gives every test a screen of its own with
`xvfb-run` (`sudo apt install xvfb`), and with `xdotool` and `openbox`
installed the keyboard tests type and click for real.  Without `xvfb-run`
(on a Mac) the tests open their windows on the desktop for a moment, and
the keys are handed to Tk directly (`APLOT_TEST_KEYS=tk`).  A few tests
are written for Linux - the drop of a file through X11 and real clicks
with `xdotool` - and do not pass elsewhere.  No test waits for you: a menu
or a question a test opens is answered by the test itself (on a Mac a
popup menu would otherwise stand open until something is chosen).
`runall.sh` names each test before it runs it, and a test that still runs
after ten minutes is stopped and reported as `TIMED OUT`
(`TEST_TIMEOUT=300 sh tests/runall.sh` sets another limit, in seconds).

### Updates

APlot looks for a new version on GitHub by itself **once a week** - a few
seconds after it has started, and only then: nothing of it runs while
APlot does not, there is no background service and no scheduled job.
Only the first lines of `aplot.py` on GitHub are read for that, and while
the version is the newest, nothing is said at all.

* **`Help > Check for updates...`** asks at any time and always answers:
  *"APlot 1.3.0 is up to date"* (with the place of the program that
  asked), or that GitHub could not be reached.
* **A newer version** is offered in a small window with **what is new** in
  it (from the version history) and three buttons: **`Update now`**,
  **`Later`** (asked again next week) and **`Skip this version`** (the
  weekly look does not offer that one again; `Check for updates` still
  does).
* **`Update now`** first asks about an edited graph that is not saved, then
  downloads the new `aplot.py` and **checks it** - it must compile, be
  APlot and be the version that was announced - keeps a **copy of the old
  version** in `~/.aplot/backups` (`aplot-1.2.0.py`, say), puts the new
  one in place of the running file in one step, updates a `README.md`
  and a `VERSION_HISTORY.md` lying beside it, and **starts APlot again**, with the graph that was
  open.  On a Mac it stays the same program in the Dock.  Nothing is left
  for the user to do - wherever the running file lies:
  * **the installed APlot** (`APlot.app`, or the copy the Linux menu
    starts, see below) and any file the user may write: replaced as
    above;
  * **a git working copy** is never written over: a clean copy of the
    `main` branch of GitHub (nothing uncommitted) is brought up to date
    with `git pull`;
  * **a file only an administrator may write** (one put in a system
    folder with `sudo`): the system asks for the password in a window of
    its own (`pkexec` on Linux, the usual dialog on a Mac) and the file is
    replaced;
  * when none of these can be done - a working copy with changes of its
    own, a password that was not given - that file is **left as it is**,
    and the new version is **installed for the user** instead (on Linux
    under `~/.local/share/aplot` with its menu entry, on a Mac as
    `~/Applications/APlot.app`) and started from there.  The message says
    so, and where to start it from in the future.
* **The first start of the new version** says what is new and brings up
  to date what lies outside the program file: on **Linux** the desktop
  files of `--install-desktop` (icons, thumbnails, previews, the Space bar
  viewer; an install for every user is mentioned with the `sudo` command
  that renews it), on a **Mac** the `APlot.app` the program runs in.
* **The Quick Look extensions of a Mac** are inside the APlot of the
  `.dmg` and are updated with it.  For an APlot that runs on your own
  Python they are built with Xcode, so they
  cannot simply be replaced: when an update brings new ones, it unpacks
  the `APlotQuickLook` folder beside the download, in
  `~/.aplot/updates/<version>`, and says exactly what to type in Terminal
  (`cd .../APlotQuickLook`, `sh build.sh`, `sh install.sh`).
* **Going back**: copy the kept file from `~/.aplot/backups` over the
  program file (`Help > About APlot` says which file that is).

#### The installed APlot and the aplot.py you edit

`APlot.app` on a Mac and the menu entry on Linux (installed from the
`Install APlot` window, or with `--make-app` and `--install-desktop`) hold
**a copy of their own** of the program - inside
the bundle, `APlot.app/Contents/Resources/aplot.py`, and
`~/.local/share/aplot/aplot.py` on Linux - and start that copy.  The
installed APlot and the `aplot.py` it was made from are therefore **two
programs**: the file can be edited (in VS Code, say), moved or deleted,
and the installed APlot does not change; an update replaces only the copy
of the program that asked for it.  `Help > About APlot` names the file
that runs, and the update window says it too.

* **Installing a version by hand** - the one being worked on, say - is
  starting it and choosing `Install APlot...` in the menu (or running
  `python3 aplot.py --make-app` or `python3 aplot.py --install-desktop`
  with it): that copies *that* file into the installed APlot.
* **Trying the updates out**: install an older `aplot.py` that way (any
  version from 1.3.0 on), start the installed APlot and use `Help > Check
  for updates...`: it finds the version on GitHub, whatever the file in
  the editor is.
* Up to 1.2.1, the bundle and the menu entry started the very `aplot.py`
  they were made from.  The first time such a file is started at 1.3.0
  or later (from the old `APlot.app` or menu entry, or directly), the
  installation is made again with a copy, and a message says so.
* A version before 1.3.0 that could not replace its file left the new one
  in `~/.aplot/updates/<version>/aplot.py`.  Install that once by hand,
  and every later update installs itself:

        python3 ~/.aplot/updates/1.3.0/aplot.py --install-desktop    # Linux
        python3 ~/.aplot/updates/1.3.0/aplot.py --make-app           # Mac

* In a terminal, `python3 aplot.py --check-update` only looks, and
  `python3 aplot.py --update` downloads and installs (the next start
  finishes it, as above).
* The weekly look can be switched off: `Settings > Updates > Look for a
  new version once a week`.

### Version history

What changed in each version is in its own file,
[`VERSION_HISTORY.md`](VERSION_HISTORY.md), the newest version first;
in APlot, `Help > Version history` shows it.

## Installable packages

APlot can be installed from a package as well, like any other program -
from the **Releases** page of <https://github.com/varallyay/APlot>.  Every
package of a release carries **its own Python** with everything APlot
needs: nothing else has to be installed, and the computer needs no Python
at all.

| Package | For |
| --- | --- |
| `APlot-<version>-Windows-portable.zip` | Windows, **nothing installed**: unpack anywhere (a server too) and start |
| `APlot-<version>-Windows.msi` | Windows, installed for the user (Start menu, `.aplt` files) |
| `APlot-<version>-macOS-arm64.dmg` | macOS on Apple Silicon (M1, M2...) |
| `APlot-<version>-macOS-x86_64.dmg` | macOS on Intel |
| `aplot_<version>_amd64.deb` | Debian 12, Ubuntu 22.04, Mint 21 and newer (64-bit Intel/AMD) |
| `aplot-<version>-1.x86_64.rpm` | Fedora, openSUSE, RHEL 10 and the like (64-bit Intel/AMD) |

Installing them:

* **portable .zip** (Windows): unpack the folder `APlot` anywhere - the
  desktop, a USB stick, a server or a network share several users start
  it from - and start `APlot.exe` in it; delete the folder to remove it.
  Windows SmartScreen may warn about an unknown publisher (APlot is not
  signed): `More info > Run anyway`.  Each user's settings go to
  `%USERPROFILE%\.aplot`, the updates to `%LOCALAPPDATA%\APlot\versions`
  (see below): the folder itself is never written to.  `Read me first.txt`
  in it says all this.
* **.msi**: a double click installs APlot **for the user who runs it** - no
  administrator is needed - into `%LOCALAPPDATA%\Programs\APlot`, with
  APlot in the Start menu and the `.aplt` files opening in it.
  SmartScreen may warn as above.  It is uninstalled in Settings > Apps.
* **.dmg**: open it and drag APlot onto the Applications folder.  APlot is
  not signed by an Apple developer account, so macOS stops the first start:
  press Done, then System Settings > Privacy & Security > **Open Anyway**
  (once) - or in Terminal `xattr -dr com.apple.quarantine
  /Applications/APlot.app`.  "Read me first.txt" in the disk image says
  this.  The **Quick Look extensions** are inside this APlot: after its
  first start the Finder shows the picture of every graph, and the Space
  bar every diagram (macOS 12 or newer; `Settings > Quick Look` switches
  them off).
* **.deb**: `sudo apt install ./aplot_1.16.2_amd64.deb` (a double click
  opens it in the software installer too).  **.rpm**: `sudo dnf install
  ./aplot-1.16.2-1.x86_64.rpm` (openSUSE: `sudo zypper install
  --allow-unsigned-rpm ...`).  APlot is then in the applications menu,
  `aplot` starts it in a terminal, and the graph files have their icon and
  picture; it lives in `/usr/lib/aplot`, and even the thumbnailer runs on
  the Python inside it.  An older `.deb` or `.rpm` of APlot (one that used
  the distribution's Python) is simply replaced.

**Updates of a packaged APlot** come from the **Releases** page: `Help >
Check for updates...` (and the look once a week) asks GitHub for the
newest release, and when it has the package of this computer, `Update now`
downloads it - checked against the size and the SHA-256 that GitHub gives
- and installs it:

* the **portable** APlot unpacks it for the user into
  `%LOCALAPPDATA%\APlot\versions\APlot-<version>` and starts it; from then
  on the `APlot.exe` of the old folder hands over to the newest copy there,
  so a shared, read-only folder works for everybody.  To update the
  folder itself, unpack the new `.zip` in its place;
* the **.msi** runs its installer when APlot has closed - a small helper
  waits for that, outside the folder of APlot, which the installer
  replaces - and starts the new one;
* the **.dmg** copies the new APlot.app beside the old one, and a small
  helper puts it in the place of the old one when APlot has closed (asking
  for the password of an administrator when only one may write there) and
  starts it - or opens the disk image when it cannot be copied;
* the **.deb and .rpm** are installed with the package manager (apt, dnf
  or zypper), which asks for the password of an administrator; without it
  APlot says the command to type.

When the new version could not be put in place - the installer failed, the
old APlot.app could not be moved - the old one is started again and **says
so at its start**, with the reason, instead of going on as if it had been
updated; `Help > Check for updates...` then tries again.

A release is published only when every package is in it, so APlot never
finds a release without its package.  An APlot that runs on a Python of
the computer - a plain `aplot.py`, or one installed with `--install` - is
updated with the newest `aplot.py` of the `main` branch, as always.

`Help > About APlot` says which package an APlot came from.

**Building the packages.**  Everything is in the `packaging` folder:

* `python packaging/build_frozen.py` makes APlot with its own Python with
  PyInstaller, on the system it is for (the exact package versions are in
  `packaging/requirements-frozen.txt`): on a Mac the `.dmg` itself, on
  Windows the portable `.zip` (and the folder of the `.msi`), on Linux the
  folder of the `.deb` and the `.rpm`.  `packaging/frozen/aplot_frozen.py`
  is the small program inside that starts `aplot.py`.  The built program
  is tested before it is packed (`APlot --self-test REPORT`: every library,
  the windows, a diagram drawn, saved in every picture format and opened
  again) - always on Windows, with `--self-test` on a Mac and on Linux;
* `python3 packaging/build_packages.py deb rpm --linux <folder or .tar.gz>`
  and `... msi --windows <folder or .zip>` make the `.deb`, the `.rpm` and
  the `.msi` of those folders, on Linux (Ubuntu: `sudo apt install rpm
  wixl gcc-mingw-w64-x86-64`).  Without `--linux` and `--windows` it makes
  the light packages that use the computer's Python (and `dmg` the light
  `.dmg`); they are not released any more, but can still be built;
* **GitHub builds and tests all of them by itself**:
  `.github/workflows/packages.yml` runs on GitHub's own Mac (Apple Silicon
  and Intel), Windows and Linux machines, installs the `.deb` on Ubuntu,
  the `.rpm` on Fedora and the `.msi` on Windows and tests each, and only
  then publishes the release with every package at once:

        git tag -a v1.16.2 -m "APlot 1.16.2"
        git push origin v1.16.2

  (`Actions > Packages > Run workflow` builds and tests everything without
  a release; the packages are then downloads of that run.)  The releases
  of this repository are immutable - a published release takes no more
  files - which is why everything is built before the release is made.


## What it needs

Python 3 (3.10 or newer) and four packages; everything else is part of
Python itself.

| Package | Used for | Where it comes from |
| --- | --- | --- |
| `tkinter` | the whole user interface: windows, menus, the table | comes with Python (on Linux the separate `python3-tk` package) |
| `numpy` | every calculation: the curves, the histograms, the fitting | `python3 -m pip install numpy` |
| `pandas` | the sheets themselves and the reading of data files (2.x or 3.x) | `python3 -m pip install pandas` |
| `matplotlib` | the diagrams, and the pictures that are exported | `python3 -m pip install matplotlib` |

All three at once, into the Python that runs APlot:

    python3 -m pip install numpy pandas matplotlib

On a Mac the recommended Python is **conda** (Anaconda), which brings all
of them already - see `Installing Python and the packages` below.

When one of them is missing, APlot says which, and the exact command for
the Python it was started with, instead of stopping with a traceback.

### Installing Python and the packages

**Why `pip` alone is "command not found".**  A fresh Mac or Linux has no
command called `pip`: there is `python3` (on a Mac only Apple's stand-in,
see below) and, once a Python is installed, `pip3` at most.  The form that
always reaches the right Python is **`python3 -m pip`** - pip run *by* the
`python3` that also starts APlot.  Newer systems add a second hurdle: the
Python of Homebrew and of Ubuntu/Debian refuse `pip install` outside a
virtual environment and answer `error: externally-managed-environment`
(PEP 668), so that pip cannot spoil the packages of the system.  The ways
below avoid both.

**macOS - recommended: conda (Anaconda).**  The Python of conda is the
one recommended for APlot on a Mac: the Anaconda Distribution brings
Python together with numpy, pandas, matplotlib, pillow, openpyxl and a Tk
of its own - everything APlot needs is there at once, and conda keeps it
up to date and in step.

1. Install the Anaconda Distribution from
   <https://www.anaconda.com/download> (the graphical installer for macOS).
   It goes into `/opt/anaconda3` and sets up the Terminal for conda.
2. Make conda's Python the **default Python of the Terminal**: open a new
   Terminal window and type

        conda activate base
        conda config --set auto_activate_base true

   The first line switches the window to conda's Python at once, the
   second makes every new Terminal window start with it.  The prompt then
   begins with `(base)`, and `python3` is no longer the Mac's own
   `/usr/bin/python3` but conda's **`/opt/anaconda3/bin/python3`**, which
   is much better prepared for APlot:

        which python3            # /opt/anaconda3/bin/python3

   (Newer conda versions call the setting `auto_activate` -
   `conda config --set auto_activate true` - and accept the old name with
   a warning.  If `conda` itself is "command not found", run
   `/opt/anaconda3/bin/conda init zsh` once and open a new Terminal window.)
3. The packages APlot needs are already there; the optional ones that
   Anaconda does not bring come with pip, into conda's Python:

        python3 -m pip install tkinterdnd2 pyobjc-framework-Cocoa

4. Start APlot with `python3 aplot.py`, and install it with
   `python3 aplot.py --make-app` **from such a `(base)` window**:
   APlot.app then always starts with conda's Python, even without the
   Terminal (an APlot.app made earlier with another Python is switched
   over by running `--make-app` once more).

With the smaller **Miniconda**, or with **Miniforge** (conda-forge, free
for everyone), the same commands work after
`conda install numpy pandas matplotlib pillow openpyxl` (their Python lies
in `~/miniconda3` or `~/miniforge3` instead of `/opt/anaconda3`).  Anaconda is free
for individuals, universities and companies with fewer than 200
employees; a larger company needs a licence for it - or takes Miniforge.

**macOS - the Python of python.org** (the other way):

1. Download the macOS installer of the newest Python 3 from
   <https://www.python.org/downloads/macos/> (the *universal2* `.pkg`)
   and run it.  It brings `python3`, `pip3` and a Tk of its own, and it
   lets `python3 -m pip install` work as it is.
2. In `Applications > Python 3.x`, double-click **`Install Certificates.command`**
   once (Python then trusts https sites - the update check of APlot needs
   it, though it falls back on `curl`).
3. Open a **new** Terminal window and install the packages (the second
   line is optional, see below):

        python3 -m pip install numpy pandas matplotlib
        python3 -m pip install pillow openpyxl tkinterdnd2 pyobjc-framework-Cocoa

4. Start APlot once with `python3 aplot.py`, or install it at once with
   `python3 aplot.py --make-app` (see `The name under the icon on macOS`).

Leave Apple's own `/usr/bin/python3` alone, whichever way is taken: on a
fresh Mac it only offers to install the Command Line Tools, whose Python
is old and comes with an old Tk that macOS itself calls deprecated.
`which python3` should answer `/opt/anaconda3/bin/python3` (conda), or
`/usr/local/bin/python3` or `/Library/Frameworks/...` (python.org).

**Ubuntu, Debian and the like** - the packages of the system, no pip:

    sudo apt install python3-tk python3-numpy python3-pandas python3-matplotlib
    sudo apt install python3-pil python3-pil.imagetk python3-openpyxl    # optional
    sudo apt install tkdnd             # optional: dropping files onto APlot

then `python3 aplot.py` - its first start offers to install it, with its
menu entry (see `Installing APlot`).

**Any system - a Python of APlot's own (a virtual environment).**  For a
Homebrew Python (`brew install python python-tk`), for `tkinterdnd2` on
Linux (it has no system package), or to keep APlot's packages apart from
everything else:

    python3 -m venv ~/.aplot/python
    ~/.aplot/python/bin/python -m pip install numpy pandas matplotlib pillow openpyxl tkinterdnd2
    ~/.aplot/python/bin/python aplot.py --make-app            # macOS
    ~/.aplot/python/bin/python aplot.py --install-desktop     # Linux

On Ubuntu the first line needs `sudo apt install python3-venv python3-tk`
before it, and `python3 -m venv --system-site-packages ~/.aplot/python`
lets the environment use the apt packages above as well.  The installed
APlot (APlot.app, or the menu entry) remembers the Python it was installed
with and always starts with that one, so nothing has to be activated.

**Checking it.**  This prints the Python, the Tk and the three packages -
or the name of the one that is missing:

    python3 -c "import sys, tkinter, numpy, pandas, matplotlib; print(sys.executable, tkinter.TkVersion, numpy.__version__, pandas.__version__, matplotlib.__version__)"

### Optional packages

The program **starts and works without every one of these**.  Each of them
switches one convenience on, and when it is missing the program says so
quietly or simply leaves that one thing out.

| Package | What it adds when it is there | Without it |
| --- | --- | --- |
| **`tkinterdnd2`** | **dropping a picture** from the Finder onto a diagram (it brings the `tkdnd` extension of Tk, which Tk itself has no drop support without) | pictures still arrive by pasting (`Ctrl/Cmd+V`), through the picture button of the toolbar and through `Plot > Insert picture...` |
| `pillow` (`PIL`) | the drawn **toolbar icons**, reading a **picture** that is pasted or dropped, and the clipboard of the system | the buttons carry their names in words and pictures cannot be inserted |
| `openpyxl` | opening and saving **Excel** (`.xlsx`) files, one sheet per tab | CSV, TXT, DAT and the program's own `.aplt` files work as usual; opening an `.xlsx` says the command that installs it |
| `pyobjc-framework-Cocoa` | the bold application menu on **macOS** is called `APlot` | that menu keeps the name of the Python interpreter (the Dock label is settled by `--make-app` either way) |

    python3 -m pip install tkinterdnd2 pillow openpyxl
    python3 -m pip install pyobjc-framework-Cocoa        # macOS only

An optional package is always imported inside a `try`, so a missing one is
never an error.  An editor that checks the imports (VS Code with Pylance,
for instance) may still mark such a line as unresolved - that is the editor
saying the package is not installed in the interpreter **it** has selected,
not a fault in the program.

**Install into the interpreter that really runs APlot.**  A bare `pip` or
`pip3` often belongs to another Python than the `python3` that starts the
program; `python3 -m pip` always lands in the right place, and
`python3 -c "import sys; print(sys.executable)"` says which interpreter
that is.  `Help > About APlot` names the program file; an installed APlot
runs with the Python it was installed with (`--make-app`,
`--install-desktop`), so a package for it goes into that Python.

### The one file

Beside `aplot.py` the program writes `~/.aplot/config.json` the first time
the settings are saved, and for the updates the downloads and the kept old
versions in `~/.aplot/updates` and `~/.aplot/backups` - nothing else (an
install with `--make-app` or `--install-desktop` puts its copy where
`The installed APlot and the aplot.py you edit` says).  No `icons` folder, no data
directory: the toolbar icons are drawn by the program itself, and a graph
carries its data, its formulas and even its pictures inside its own `.aplt`
file.

### The icon, and the name in the Dock

The program **draws its own icon**: a spectrum, its blue body under an
orange outline, on a rounded square and nothing else on it.  It is drawn,
not carried as a picture file, so it is sharp at whatever size the system
asks for and the single file stays the only thing to copy.  Every window
wears it - on Linux and Windows in the task bar, on macOS in the Dock.

Three constants at the top of `aplot.py` decide how it is drawn:

| Constant | What it sets |
| --- | --- |
| `APP_ICON_SIZE` (512) | the number of pixels the icon is drawn at - how **sharp** it is, not how big it appears. |
| `APP_ICON_SIZES` | the sizes written into `APlot.app`'s `.icns`, each also at `@2x`. |
| `APP_ICON_MARGIN` (0.1) | the **free border** left around the rounded square, as a part of the whole picture. |

How large the icon *appears* in the Dock is not the program's to decide: it
is the size of the Dock tile, which is a setting of macOS itself.  What the
margin does is leave the same free border around the square that Apple's
own icons have, so APlot sits at the same size as its neighbours instead of
filling its tile edge to edge.  Setting it to `0.0` fills the tile
completely; the whole drawing - the square, its rounded corners and the
spectrum on it - scales with it.

`python3 aplot.py --icon aplot.png` writes it out, for a launcher, a
shortcut or a `.desktop` file of your own.

#### The name under the icon on macOS

The Dock shows the icon at once, but the **name above it** is a different
matter: a program started as `python3 aplot.py` *is* the Python interpreter
as far as macOS is concerned, so the label reads `python3.12`.  No setting
inside a running program changes that - the name comes from the application
the system thinks it launched.

The cure is a small **application bundle**, and APlot builds one for
itself: installing APlot on a Mac is exactly that (see `Installing APlot`
below - the window of the first start, or `APlot > Install APlot...`).
Only for you it is `~/Applications/APlot.app`, for every user
`/Applications/APlot.app`.  It is a folder that
holds the icon, the name, **a copy of `aplot.py`**
(`Contents/Resources/aplot.py`) and a short launcher that starts that
copy - nothing is compiled.  Start APlot from there (and keep it in the
Dock) and the label says `APlot`.  The app is an **installed program of
its own**: the `aplot.py` it was made from can be edited, moved or
deleted, and the app does not change; the updates replace the copy inside
it (see `The installed APlot and the aplot.py you edit`).  Running the
command again installs the `aplot.py` it is run with.  Without the window
(in a script, say) the same is done by

    python3 aplot.py --make-app                  # ~/Applications
    python3 aplot.py --make-app /Applications    # or a folder of your own

The app itself may be moved as well; it finds its copy wherever it is.

With `pyobjc-framework-Cocoa` installed the program also tells macOS its
name and its bundle directly, which is what the **bold application menu**
reads; the Dock label, though, only the bundle settles for good.

#### The graph files in the Finder

`APlot.app` also tells macOS about the **kind of file** APlot writes: the
`.aplt` extension is given the name `hu.feti.aplot.graph` and APlot as its
owner.  After `--make-app` (run it again if the bundle is older than
this) the Finder therefore

* shows an **icon of its own** for every graph - a sheet of paper with the
  spectrum across it - instead of the blank page with a question mark, and
* **opens a graph in APlot** with a double click, or when the file is
  dropped onto APlot in the Dock.  A graph that is open and edited is not
  replaced without the usual question about saving it.

From a terminal a graph can be opened the same way:

    python3 aplot.py "Zanax dose.aplt"

#### The picture of the graph in the Finder, and the Space bar

Every graph carries a **picture of itself** and a **PDF of all its
diagrams** (see `4. Files`).  To make the Finder show the picture - the
first diagram of the file - as the icon of the file, and show every
diagram, one page each, when the Space bar is pressed, macOS needs two
small **Quick Look extensions**.

**The APlot of the `.dmg` has them inside.**  It tells macOS about them at
its first start from the Applications folder (macOS 12 or newer), and
`Settings > Quick Look` switches them off and on.  They can also be
switched in System Settings > General > Login Items & Extensions > Quick
Look, and APlot leaves that choice alone.  When the separate `APlot Quick
Look.app` of an earlier version is still there, APlot offers once to remove
it.

**An APlot that runs on your own Python** (`aplot.py`, or the `APlot.app`
made from it) needs them beside it.
They cannot be written in Python: they are in the separate
`APlotQuickLook` folder, in Swift, with a script that builds and installs
them - Xcode (free in the App Store) is all it needs.  They go to
`~/Library/Application Support/APlot`, so that no second APlot appears
among the applications:

    cd APlotQuickLook
    sh build.sh
    sh install.sh

`APlotQuickLook/README.md` explains the rest, including what to do when
macOS does not take the extensions at once.  In the Space bar window the
pages are scrolled through like a PDF (the sidebar button shows them all
small); a graph saved before the PDF came in shows its one picture until
it is saved again.  Extensions built before that version show only the
picture as well: run `sh build.sh` and `sh install.sh` once more.

#### The graph files on a Linux desktop

Installing APlot on Linux (see `Installing APlot` below - the window of the
first start, or `Help > Install APlot...`) **installs APlot** - a copy of
the `aplot.py` that was started, which the menu entry and the `aplot`
command start (so the file it came from can be edited, moved or deleted
afterwards, and the updates replace the copy) - and writes the few small
files the freedesktop.org standards ask for - nothing is compiled.  Only
for you they all lie under `~/.local`; for every user under `/usr/local`:

| File | What it does |
| --- | --- |
| `share/aplot/aplot.py` | the installed APlot: the copy of the program that is started |
| `bin/aplot` | the command `aplot`, which starts it from a terminal (`~/.local/bin` is on the `PATH` of most systems) |
| `share/mime/packages/aplot.xml` | names the kind of file `application/x-aplot` - by the `.aplt` extension, and by the first bytes of the file, so a graph without its extension is known too |
| `share/icons/hicolor/.../application-x-aplot.png` | the icon of the graph files (the sheet with the spectrum), in eight sizes, and APlot's own icon beside it |
| `bin/aplot-thumbnailer` | a tiny program that copies the picture stored in a graph out of it, at the size the file manager asks for |
| `share/thumbnailers/aplot.thumbnailer` | tells the file managers to use it for the graphs |
| `share/applications/aplot.desktop` | APlot in the application menu, and as the program that opens a graph with a double click |
| `bin/aplot-preview` | opens the PDF of every diagram of a graph in the PDF viewer of the desktop |
| `share/applications/aplot-preview.desktop` | puts **Preview all graphs (APlot)** in the `Open With` list of the graphs (it is not in the application menu) |
| `share/kio/servicemenus/aplot-preview.desktop` | the same in the right-click menu of KDE's Dolphin (and under `kservices5/ServiceMenus` for Plasma 5) |
| `share/nautilus/scripts/Preview all graphs (APlot)` | the same under `Scripts` in the right-click menu of GNOME Files (only for one user: GNOME Files has no scripts for every user) |
| `share/sushi/viewers/aplot.js` | the Space bar preview of GNOME Files: every diagram, page by page (always in the home folder of a user, see below) |

The databases of the desktop are brought up to date at once
(`update-mime-database`, `update-desktop-database`, the icon cache), and
APlot is made the program that opens the graphs.  Then restart the file
manager (GNOME Files: `nautilus -q`) and, if it had given up on the graphs
before, remove its list of failures: `rm -rf ~/.cache/thumbnails/fail`.
Graphs saved by an older APlot carry no picture yet: open and save them
once.

The file managers that follow the standard - **GNOME Files** (Nautilus),
**Nemo**, **Caja**, **Thunar** (with its `tumbler` service) and others -
then show the picture of every graph as its icon.  GNOME Files runs a
thumbnailer in a sandbox that cannot look into the home folder, so if the
pictures do not appear there, install it **for every user of the
computer** instead (the second choice of the window), which writes the
same files under `/usr/local` - the installed APlot is then
`/usr/local/share/aplot/aplot.py`, and an update asks for the
administrator's password to replace it.  KDE's Dolphin has a
thumbnail system of its own and may need a plugin of its own.

**Every diagram of a graph.**  The icon is the first diagram of the file.
To see all of them without starting APlot, right-click the graph and
choose **Preview all graphs (APlot)** (in `Open With`, or under `Scripts`
in GNOME Files, or at the top of Dolphin's menu).  It copies the PDF
stored in the graph into a folder of its own and opens it with the PDF
viewer of the desktop (Papers, Evince, Okular...), one diagram a page;
choosing several graphs opens each of them.  A graph saved before the PDF
came in opens its one picture instead, and a plain JSON graph of an older
APlot is refused with a message.

**The Space bar in GNOME Files.**  Pressing the Space bar on a graph in
GNOME Files (the previewer called Sushi) shows every diagram of the graph
as well, one page each, with the page buttons and the `Open With APlot`
button of Sushi; a graph with only a picture shows the picture, and a
plain JSON graph what Sushi shows for any file.  Sushi takes extra viewers
from the home folder of each user only, so the install writes one there,
`~/.local/share/sushi/viewers/aplot.js`; installed for every user it goes
into the home of the user who installed it (anyone else installs APlot
once more, only for themselves).  Close a Space
bar preview that is still open after the install, so that Sushi starts
again with the new viewer.  It is tried with the Sushi of Ubuntu 20.04
(3.34) and 24.04 (46); the one of 22.04 (41) reads viewers the same way.  The
thumbnailer needs nothing but Python; with Pillow installed it makes the
picture exactly the size asked for, without it the file manager scales the
stored picture itself.

`python3 aplot.py --uninstall-desktop` (with `--system` for the other
kind) takes every one of these files away again, the installed copy too.
Installing again installs the `aplot.py` that was started.

Without the window - in a script - the same is

    python3 aplot.py --install-desktop                 # only for you
    sudo python3 aplot.py --install-desktop --system   # for every user

#### Installing APlot

The first start of a plain `aplot.py` - on a Mac and on Linux alike -
opens the window **`Install APlot`** with two choices:

| Choice | macOS | Linux |
| --- | --- | --- |
| **Only for me** (no password) | `~/Applications/APlot.app` | `~/.local` (`~/.local/share/aplot/aplot.py`, the menu entry, the `aplot` command...) |
| **For every user of this computer** | `/Applications/APlot.app` | `/usr/local` (the same files) |

For every user the system asks for the password of an administrator in a
window of its own - the usual dialog on a Mac, `pkexec` on Linux (an
administrator on a Mac who may write `/Applications` anyway is not asked).
`Install` installs, then says where and offers to **start the installed
APlot** at once (on a Mac that is what gives it its name in the Dock);
`Not now` leaves everything as it is.

The window comes **once**, whatever the answer, and not at all when APlot
is installed already or runs as the installed copy or from a package.
`Install APlot...` - in the `APlot` menu on a Mac, in the `Help` menu on
Linux - opens it at any time while a plain `aplot.py` is running, and
installing again puts that file in place of the installed one.  If the
password cannot be asked for (no `pkexec`, no desktop), the message gives
the `sudo` command that does the same in a terminal.


## 0. The name

APlot may mean AlphaPlot or AdvancedPlot or AgilePlot or ArticulatePlot
and maybe some other word composition can be looked for.  This software
is an easy to use start (alpha) to create good looking (articulate)
scientific (advanced) plots quickly (agile).


## 1. The spreadsheet window

The main window holds the data table.  The first column is normally the
independent variable (the X axis); every further column is drawn as a
separate curve.  Two cases do without an X column: a **histogram** counts
every column as a sample of raw values, and a sheet whose **first column is
the only filled one** draws that column against the **row numbers**.

The table is not one sheet but as many as are needed: the **tabs** along its
bottom edge each hold a table of their own (section 1.1).

A **light grey net** divides the cells, the way a sheet of squared paper
does: a one-pixel line along every row (beside the row numbers as well)
and every column.  It is only there to be seen - a click, a drag or the
wheel on a line reaches the cell under it - and it lies under the blue
outline of the selection.  Its grey is taken from the paper of the table
(a slightly lighter line on a dark theme); `SHEET_GRID_COLOR` near the
top of `aplot.py` sets a colour of its own (`"#d9d9d9"`, say), and
`SHEET_GRID = False` leaves the sheet plain.

### Toolbar

The toolbar has **two rows**.  The first one carries everything that acts on
the table, the second one the regression and the check button that draws two
sheets together:

| Button | Row | What it does |
| --- | --- | --- |
| Plot (split button) | first | The word `Plot` beside a picture of the style it will draw. Clicking it (or pressing `Cmd/Ctrl+P`) opens a NEW diagram with that style; clicking the arrow on its right opens the style menu to choose among 15 styles. |
| Update (green circular arrows icon) | first | Sends the current data to the diagrams that are already open, keeping every style setting (`Cmd/Ctrl+U`).  The diagrams come to the front, and the one used last **gets the keyboard** as well - the arrow keys move its selected object at once (a click into the sheet gives the keyboard back to the sheet). |
| Auto (switch) | first, beside `Update` | When switched on (the default), open diagrams follow edits to the sheet, axis ticks, `#` exclusions and `Plot with previous tab` automatically after a short pause (without stealing keyboard focus from the sheet or opening new diagrams).  Remembered in `Settings > Plot`. |
| Open graph (folder icon) | first | Opens a `.aplt` file: the data and every diagram in it.  `Cmd/Ctrl+O`. |
| Import data (arrow icon) | first | Reads one or more data files (CSV, TXT, DAT, TSV, ASC, XLSX) into the sheet - opening new tabs whenever the active sheet already holds data.  `Cmd/Ctrl+I` (files can also be dragged and dropped directly onto APlot). |
| Save graph (disc icon) | first | Writes the whole graph - the sheets and the diagrams - into the `.aplt` file.  `Cmd/Ctrl+S`. |
| (the Plot icon) | first | A picture of the style that will be drawn - it changes with the style chosen from the arrow. |
| Add row (icon, split button) | first | Inserts an empty row **around the selected cell** and starts editing it. The arrow chooses the place: above, below, or at the end of the sheet. |
| Delete row (icon) | first | Deletes every row the highlighted block touches (more than one after a question - see `Questions that can be switched off`). |
| Add column (icon, split button) | first | Asks for a name and inserts an empty column **around the selected cell**. The arrow chooses: before, after, or at the right end of the sheet. |
| Delete column (icon) | first | Deletes **every column the highlighted block touches** - one cell selected, its column; a block over three columns, all three - after a question (see `Questions that can be switched off`), in one step that `Undo` takes back.  One column always stays. |
| **Sort increasing / decreasing** (arrow down beside `1` over `9` / `9` over `1`) | first, after `Delete column` | **Puts the rows in order** - increasing (`1 → 9`) or decreasing (`9 → 1`).  One cell selected: the whole sheet, by the X column; a block of several rows: only those rows, by the column of the block.  Whole rows move, so every X keeps its Y values.  See `Sorting the rows`. |
| Gear (Settings) | first | Opens the settings editor (see section 5). |
| **Plot with previous tab** | second, under `Plot` | Glues this sheet to the one before it, so that they are drawn in the same diagram (see `Sheets that are drawn together`).  On the first sheet there is nothing before it, so it cannot be ticked. |
| **Regression** (scatter & fit-line icon) | second, beside `Plot with previous tab` | Fits a curve to the columns of this sheet - see section 1.2.  `Ctrl/Cmd+R`, or `Plot > Regression...`. |
| **Paint bucket** (split button) | second, under `Add row` | **Colours the selected cells** - pale yellow to begin with; the arrow at its right chooses another pale colour or `No color`.  Pressed again on cells of its colour, it takes the colour away.  See `Colouring cells (the paint bucket)`. |
| **`#` (Exclude values)** | second, beside the paint bucket | Leaves the selected values **out of the diagrams and the analysis** - they stay in the sheet, written `#value` in grey italics.  Pressed again on them, it takes them back in.  See `Leaving values out (the # button)`. |

#### Questions that can be switched off

Deleting more than one row and deleting columns ask first (`Delete 3
columns ('A', 'B', 'C') with their data?`).
Each of these steps can be taken back with `Undo`, so the question can be
switched off: tick **`Don't ask me again`** under it and press `Yes` -
from then on that step is done at once, without the window.  Each
question is switched off on its own (switching off the one for columns
leaves the one for rows), and `Settings > Questions` switches them on
again.  Deleting a whole sheet (a tab) always asks, because `Undo` cannot
bring a sheet back, and so does deleting a diagram (`Plot > Delete this
diagram...`).  The diagrams drawn from that sheet alone - closed ones
included - have nothing left to draw: the question names them, and they
are deleted with the sheet.  (A sheet glued to others with `Plot with
previous tab` keeps its diagrams: they still draw the other sheets.)

Clearing, copying and pasting cells are done with the keys (`Delete`,
`Ctrl/Cmd+C`, `Ctrl/Cmd+V`, `Ctrl/Cmd+X`) or with the `Edit` menu, which
also takes a change back (`Ctrl/Cmd+Z`, see section 3); `Random data` is in
the `File` menu.

### 1.1 Sheets (tabs)

Along the bottom of the table there is a **tab for every sheet** and a `+`
that makes a new one.  The tabs wear the dark grey of the toolbar buttons
with their names written in a light colour; the sheet in front has the
lighter tab and a bold name.  Each sheet is a full table of its own: its own
columns, its own values, its own formulas and its own check buttons.  The
sheet in front is the one every command of the toolbar and of the menus
works on.

* **A new sheet**: click `+`.  It opens empty, with **1000 rows**
  (`Settings > Spreadsheet > Number of rows at start`), and is called
  `Data 2`, `Data 3`, and so on.
* **Renaming**: click the tab of the sheet that is **already in front** a
  second time - exactly as a title or an axis label of a diagram is renamed
  - and the name can be written **on the tab itself**; `Enter` keeps it,
  `Esc` leaves it as it was.  A double click does the same, and
  `Rename tab` in the right click menu asks for the name in a little
  window.  The name of a sheet matters: it is what a curve of that sheet is
  called in a diagram that draws several sheets at once, and the diagrams
  follow the new name at once.
* **Colouring, duplicating and deleting**: right click (or Ctrl-click) a
  tab.  `Tab colour` paints a small square on it, which is useful for
  telling a fit, a measurement and a calculation apart at a glance.
  **`Duplicate tab`** puts a second sheet with the same contents after
  it - after the sheets glued to it with `Plot with previous tab` (its
  fits), never between them - and brings it to the front: the numbers, the formulas (random
  ones draw the very same numbers), the column names, which columns are
  plotted against which axis and the colour of the tab.  It is called
  after the original - `Signals copy`, `Signals copy 2` - and it is a
  sheet of its own from then on; its `Plot with previous tab` is left off.
  The last sheet is never deleted.  When a sheet with glued sheets after
  it is deleted, those stay together as a group of their own instead of
  being glued to the sheet before it.
* **Moving a sheet**: press on its tab and **drag it sideways**.  A blue
  line shows the gap it will land in, and it goes there when the button is
  let go; near either end of a long row the row scrolls along, so a far
  place can be reached as well.  The moved sheet stays in front, every
  diagram keeps drawing its own sheet, and `Undo` puts the tab back.  The
  sheets glued to it by `Plot with previous tab` - a `Fit` sheet, say -
  **move with it**, as one block, so its diagram keeps its fitted curves;
  and a sheet dropped between another one and its glued sheets goes after
  that whole group instead, so it cannot take them over.  A glued sheet
  dragged by its own tab moves alone and joins the sheet it is dropped
  after - that is how a fit is given to another sheet on purpose.  As
  always, the diagrams follow at the next `Update`.  A short movement is
  still just a click.
* **Many sheets, long names**: when the tabs no longer fit into the width
  of the window the row **scrolls**.  Two small arrows appear at its right
  end, with the `+` beside them, so the `+` never slides out of the
  window; the arrows scroll the row (hold one down to keep going), and so
  do the wheel of the mouse or a sideways swipe on a trackpad over the
  row.  The tab that comes to the front is always brought into view.  While
  everything fits the arrows are not there and the `+` stands right after
  the last tab.
* **Every sheet is written into the `.aplt` file** with its name, **its
  colour**, its data, its formulas, which of its columns are ticked, and
  whether it is drawn with the one before it.  A file written by an older
  version - one single table - opens as a single sheet.

**Sheets that are drawn together.**  Two data files loaded into two sheets
are often two measurements of the same thing.  Ticking **`Plot with
previous tab`** on the second sheet glues it to the first one, and the run
of sheets that are stuck together is a **group**: the X columns are matched
up and every curve of the group stands in the same diagram.

The X columns do not have to agree.  Whole numbers in one sheet and
fractions in the other are compared as fractions, and an X value that only
one of the sheets has simply carries **no point** for the other one - its
curve is not broken there.  A **word** among the numbers of an X column -
the column titles typed or pasted into the first row, say - is no number
to put on the axis: its row carries no point, just as when the sheet is
drawn on its own, and the other X values are still matched up and sorted
**as numbers**.  Only when an X column holds no number at all are its
values compared as words.  An **empty cell inside** a sheet is a
different matter: it stays a
real hole in that curve, exactly as it would be if the sheet were drawn on
its own.

The glue holds **in both directions**.  A diagram opened from **any** sheet
of a group draws the **whole** group, so it makes no difference whether the
box was ticked before or after the diagram was opened, or which sheet of
the group was in front at the time.

A sheet whose box is **not** ticked **begins a new group**.  With five
sheets and the box ticked on the second and on the fifth, the groups are
`1+2`, `3` alone and `4+5`: the fifth is drawn with the fourth, and not
with the first three.

Every curve keeps **its own column name**.  Only a name that is already
taken by an earlier sheet of the group gets the name of its own sheet after
it - `Signal` and `Signal (Tuesday)` - so that two curves never share one
name, and ticking the box does not rename (and so does not restyle) a
single curve that was already drawn.

**Ticking the box changes nothing on the screen.**  It says what the next
drawing will contain, and the diagrams that are open stay exactly as they
are until:

* **`Update`** brings every open diagram up to date - each of them from its
  own group; or
* **`Plot`** opens a **new** diagram of the group the sheet in front
  belongs to, as the boxes stand at that moment.

The one exception is a **regression**: the sheet it writes arrives with the
box already ticked, and the diagram of the measurements is refreshed at
once, so the fitted curve appears over the points without asking.

Every diagram remembers **which sheet it was opened from**, so `Update`
brings each of them up to date from its own group and one group never
overwrites the diagram of another.

### 1.2 Regression: fitting a curve to the data

The `Regression` button of the second toolbar row opens a window that fits a
curve to the columns of the sheet in front.  The **methods stand on the
left**; choosing one shows on the right exactly what it needs.

Eight methods are offered, and every one of them works out its own starting
values, so all of them fit **out of the box** - there is nothing to set up
before pressing `Fit`:

| Method | The curve | Its parameters |
| --- | --- | --- |
| Straight line | `y = a*x + b` | slope, intercept |
| Polynomial | `y = c0 + c1*x + c2*x^2 + ...` | the coefficients (the **order** is a setting) |
| Exponential growth | `y = Y0 * exp(k*x)` | Y0, rate (and the doubling time) |
| One phase decay | `y = (Y0 - Plateau)*exp(-K*x) + Plateau` | Y0, plateau, rate (and the half life) |
| Two phase decay | `y = Plateau + Fast*exp(-Kf*x) + Slow*exp(-Ks*x)` | plateau, two spans, two rates (and both half lives) |
| Logistic curve | `y = Bottom + (Top-Bottom)/(1 + exp(-k*(x-x50)))` | bottom, top, midpoint, steepness |
| Gaussian distribution | `y = Base + A*exp(-(x-Mean)^2/(2*SD^2))` | baseline, amplitude, mean, width (and the FWHM and the area) |
| Moving average | the running mean of n points | the window (a setting, not a fitted number) |

Everything but the moving average is fitted by **least squares**: the sum of
the squared distances between the data and the curve is made as small as it
goes.  The straight line and the polynomial are solved exactly; the four
curved ones are fitted with the **Levenberg-Marquardt** method, written into
the program itself, so nothing beyond numpy is needed.

**What the right hand side offers**

* **Settings** of the method that has them: the `Order` of a polynomial
  (1 to 10), the `Window` of a moving average.
* **Columns to fit**: every column after the first one.  The ones that are
  ticked for plotting are chosen to begin with; click, `Shift`-click or
  `Ctrl/Cmd`-click to choose others.  The **first column holds the X
  values** (a first column of names counts the rows instead).
  **A column that holds error bars is not chosen**, and neither is an
  **empty** one.  The scatter of a measurement is not a measurement of its
  own, so a curve fitted to it would be a curve fitted to the noise:
  whichever column a drawn curve reads its bars from (the one after it, or
  the one named in `Curve properties > Source`) is left unticked, and only
  the means are fitted and drawn.  Both are still in the list, so either
  can be ticked by hand.
* **Parameters**: one line for every parameter of the method.  Leaving the
  `Start value` empty lets the program work it out from the data, which is
  what usually happens.  Typing one in says where the fit should set out
  from - useful when a difficult fit runs away - and ticking `Hold` beside
  it **keeps that parameter fixed** at the value typed in while the others
  are fitted (a plateau that is known, a baseline that is zero).
  The list grows up to **seven parameters**; with more of them (a
  polynomial of order 7 to 10) it keeps that height and **scrolls**, with a
  scroll bar at its right edge - the wheel and `Tab` reach every line - so
  the window never grows taller and its `Fit` and `Close` buttons stay on
  the screen.  Values typed in stay when only the order changes.
* **The curve that is written**: how many `Points` it is drawn with (100)
  and how far `Past the data` it reaches (5 per cent of the range at both
  ends).  A moving average says nothing outside the measurements, so it is
  never drawn past them.

The answer under the settings - every parameter of every fitted column,
with R squared - shows six lines and scrolls the same way when it is
longer.  On a small screen both lists give up lines (down to a few) until
the whole window fits.

**What `Fit` does**

1. Every chosen column is fitted, and a **new sheet** appears right after
   the sheet that was fitted, called `Fit` (`Fit 2`, `Fit 3`, ...).
2. That sheet holds the **X values** of the curve in its first column and
   the fitted curve of every column beside it (`A fit`, `B fit`, ...) - 100
   points over the range of the data, widened by 5 per cent.
3. Then **one column is left empty**, and after it come the **parameters**:
   a column of names (`Parameter`) and one column of values for every curve
   that was fitted.  Under the parameters stand what follows from them (a
   half life, the FWHM...), then `R squared`, `RMSE`, the number of points
   fitted and the name of the method.
4. The parameter columns are **not data to draw**: their `y_L` / `y_R` check
   buttons are switched off, so they never become curves.
5. The new sheet has **`Plot with previous tab` ticked**, and the diagram is
   refreshed at once - the one place where a drawing is brought up to date
   without the `Update` button: the measurements keep their markers and the
   fitted curve is drawn over them as a **smooth line**.  Over an **error
   bar** diagram too, every ticked column of the `Fit` sheet is a line of its
   own - never the error bars of the fit before it.

Everything in the new sheet is an ordinary sheet: the numbers can be edited,
copied, saved with the graph and plotted in any style.

### The toolbar icons

Every icon of the toolbar is **drawn by the program itself** - there are no
picture files to carry around.  Each one is painted four times as large as
it is shown and then shrunk, which is what gives it smooth edges.  They
are drawn in **clear flat colours** - soft but saturated fills, each with a
darker edge of its own colour, on white paper - so they are easy to see on
a light toolbar and still stay quiet beside the table.

The icons are **24 pixels** large, and every outline is drawn a good pixel
wide, so that none of them fades away when it is shrunk.  The buttons of
the main toolbar fit tightly around them, with no wide empty rim, and all
of them are **equally tall**: a button with words only (`Update`,
`Regression`) carries an invisible picture as tall as an icon, so it
stands exactly as high as the ones with icons.  The settings are the
**gear** at the right end of the toolbar, as narrow as the other icon
buttons.  A few constants at the top of
`aplot.py` set the look:

| Constant | What it sets |
| --- | --- |
| `ICON_SIZE` (24) | how large the icons are, in pixels - the buttons grow with them |
| `ICON_LINE_WEIGHT` (1.6) | how much stronger the thin outlines are drawn |
| `ICON_STROKE_WEIGHT` (1.07) | ... and the strokes of the little curves |
| `TOOLBUTTON_PADDING` (1, 0) | the free room around a picture on its button of the main toolbar |
| `ICON_BLUE`, `ICON_SAGE`, `ICON_SAND`, `ICON_ROSE`, `ICON_LILAC`, `ICON_EDGE`, ... | the colours themselves |

The **Plot** button carries a little picture of the style it will draw, and
that picture **follows the style**: a line, a line with markers, scattered
points, bars, error bars, a histogram, a staircase, a grid of counts or a
pie.  Choosing another style from its arrow menu changes the icon at once,
so the button always shows what clicking it will open.

The four row and column tools are a tiny picture of a **sheet of three
bands** - lying down for the rows, standing up for the columns - with a
small badge in the corner:

* **Blue and a `+` add.**  The blue band is the new row or column,
  and it is drawn **where it will appear**: at the near end for
  *above* / *before*, at the far end for *below* / *after*, and standing
  **apart** from the other two for *at the end of the sheet*.
* **Red and a `-` delete.**  The red band in the middle is the row
  or column that goes away.

The three file tools beside them - an open folder, an arrow running into a
sheet and a disk - are drawn in the same shades.

**The diagram window uses the very same set.**  Its first toolbar row
is `Export image` (a graph with an arrow to a page marked PNG and PDF: the
figure as a picture, `Cmd/Ctrl+E`), then `Undo` and `Redo` (an
anticlockwise and a clockwise round arrow, `Cmd/Ctrl+Z` and
`Shift+Cmd/Ctrl+Z`: the steps of the whole program, as in the `Edit` menu,
grey while there is nothing to take back or to do again), then the tools
that put something on the diagram - the `T` of the text tool, the drawing
tool, the arrow tool and the picture button - then **`Bring to front`**
and **`Send to back`** (two overlapping squares, the blue one on top or
underneath: the selected object in front of all the others or behind
them, as in the menu of a right click), and the layout tools, `Align ▾`
and the padlock of `Lock`; each group stands apart from the next
by a thin line, and the `?` of the keyboard shortcuts sits in the right
corner.  The buttons are the same **chips** as the ones of the second row
(`B`, `I`, `U`...), in the colours of the buttons of the property windows:
a light plate with a thin grey edge - or, in dark mode, the dark grey of
those buttons with light writing and icons - and a 16-pixel icon
(`Export image` has a wider one), blue under the pointer, and pressed in,
deeper blue, while the tool is on and waiting for the diagram.  The
zoom to a region, the pan and the views - the previous, the next and the
original one - are in the **`Zoom` menu of a right click on the paper**
(see `Resizing the graph on the page`); the rectangle of the zoom is drawn
in **light grey**, so it shows on a white page, and `Esc` switches the
zoom and the pan off.

**The status line** at the bottom of a diagram window has the messages on
the left - where the pointer is on the axes, what was copied or pasted,
what a tool waits for - and the zoom slider in the right corner.

Resting the pointer on any of them brings a **popup text** that spells the
operation out in words - *"Insert row below (click arrow for options)"*,
*"Delete column"*, and so on.  The text follows the place that is chosen, so
the button always says what it is about to do.

The icons are painted with **Pillow** (one of the optional packages, see
`What it needs`).  Without it every button simply carries its name in words
and everything else works exactly the same.

**Adding around the selected cell.**  The two adding icons are **split
buttons**, like `Plot`:

* **Clicking the icon** inserts the row or column at the place the icon
  shows, measured from the **selected cell** (or from the highlighted
  block).  A new row pushes the rows below it down, a new column pushes
  the columns on its right to the right, and the formulas of those cells
  move with them - **references and all**, see below.
* **Clicking the arrow** opens the three places.  Choosing one does it
  right away **and** becomes the new default of the icon, so the next
  click repeats it.

| Place | Where the new row / column goes |
| --- | --- |
| Above / Before | Directly above the selected row, or directly to the left of the selected column. |
| Below / After | Directly below the selected row, or directly to the right of the selected column (the default). |
| At the end | The bottom of the sheet, or its right hand end - the old behaviour. |

A column inserted **before the first one** becomes the new X column: the
`x_B` / `x_T` check buttons move to it and the old first column becomes a
curve.  The same tools sit in the right click menus as well: `Insert Row
Above` / `Insert Row Below` on a cell, and `Insert Column Before...` /
`Insert Column After...` on a column heading.

### Plotting styles (Plot Split Button)

The **Plot** button in the main window toolbar is a split button that combines
an immediate action with a style menu:

* **Clicking the main button** opens a new diagram drawn with whichever style is
  currently active (indicated by its vector icon on the button face).
* **Every curve its own marker.**  When a diagram draws several curves
  with markers (Line + Symbol, Scatter, the error bars), each of them gets
  a **different kind**, in this order: circle, square, triangle, diamond,
  triangle down, pentagon, hexagon, star, thin diamond, x, plus.  With more
  curves than kinds they are used again from the start (the 12th curve has
  a circle again).  The first curve gets the marker of the settings
  (`Settings > Plot > Marker`), and the order goes on from there; a curve
  added later, or switched to markers in its own window, takes a kind that
  no other curve of the diagram has yet.  A marker chosen by hand, and every
  saved graph, keep theirs.  `A different marker for every curve` in the
  same settings, switched off, gives all of them the same marker.
* **Clicking the dropdown arrow** opens the menu of all the plotting styles,
  each line with the little picture of its diagram - the same picture the
  button shows once that style is chosen.  **Resting the pointer on a
  style** shows beside the list what the table has to look like for it:
  the columns it reads (`x | y1 | y2 | ...`, `x | mean1 | sd1 | ...`,
  `x | y | z`, ...), what they mean and a small example table.  The next
  style's hint follows the pointer at once; `Up`, `Down` and `Return`
  choose with the keys, and `Esc` or a click elsewhere closes the list:
  * **Line + Symbol**: A smooth or solid line connecting data points, with
    distinct marker symbols (circles, squares, diamonds, etc.).
  * **Line**: Clean continuous lines without markers, ideal for dense time
    series, spectra, and continuous functions.
  * **Scatter**: Discrete data markers without connecting lines (crosses `x`,
    plus signs `+`, circles, squares, etc.), ideal for point clouds and
    uncorrelated samples.
  * **Bar Chart**: Vertical rectangular bars for categorical, discrete, or
    binned data. Bar width, fill opacity (alpha), edge line width, and colors
    can be customized in Curve Properties.
  * **Stacked Bar Chart**: The bars of every column drawn in this style are
    piled on top of each other at the same X - the first column at the
    bottom, the next one on it, and so on, in the order of the legend.
    Columns on the left and on the right Y axis make two separate piles, and
    negative values hang below the zero line.  It has the same settings as
    the Bar Chart.
  * **Grouped Bar Chart**: The bars of every column drawn in this style
    stand side by side at each X - one equal place for each column, in the
    order of the legend.  Columns on the left and on the right Y axis make
    **one group**, because they stand at the same X values; the group
    closes up when a column leaves it.  The group has one width, set by
    `Group width` in Curve Properties for all its columns.
  * **Error Bar (Median, SD)**: Data points with vertical error bars and
    horizontal end caps, the **same length up and down**.  The columns are
    read **in pairs** - `x`, median, SD, median, SD, ... - so two Y columns
    make one curve.  The length can also be worked out by the program (a
    percentage, a fixed value, the standard deviation of the column) or
    taken from any other column; see `Error Bar properties`.
  * **Error Bar (Median, +error, -error)**: the same points with a bar that
    may be **longer one way than the other**.  Its columns are read **in
    threes** - `x`, median, error upwards, error downwards, median, ... -
    so three Y columns make one curve and the next three the one after it.
    Everything else (the marker, the caps, the colours) works exactly as in
    the other error bar style.
  * **Error Bar (Median, upper, lower limits)**: the bar reaches from the
    **lower to the upper limit**, given as values - a minimum and a maximum,
    say - and not as lengths.  Its columns are read **in threes**: `x`,
    median, upper limit, lower limit, median, ...  Everything else works as
    in the other error bar styles.
  * **Histogram**: The distribution of a column of raw values, counted by
    the diagram itself into a given number of bins (20 by default, set per
    curve in `Curve properties`). Every column is a sample of its own, and
    one single column is enough.
  * **Box Plot**: The median, the quartiles, the whiskers and the outliers
    of a column of raw values (`ax.boxplot`).  Every column - the first one
    too - is a sample with a box of its own; the boxes stand side by side,
    each over the name of its column.
  * **Violin Plot**: The same samples as smooth outlines (`ax.violinplot`),
    wide where the values crowd together.
  * **Stairs**: A stepped outline of the values (`ax.stairs`) - one flat
    tread per point instead of a straight line between two of them. The
    step may stand midway between two X values, at the X value itself or
    just before it, and the staircase can be left open or filled with a
    colour and a pattern.
  * **2D Histogram**: The X/Y **pairs** counted in a grid of cells
    (`ax.hist2d`): where the points crowd together the cell is brighter.
    The number of bins across X and up Y, the colour scale, the opacity and
    an optional colour bar are all settings of the curve.
  * **Colour Surface (pcolor)**: Three columns, **x, y, z**: the Z values
    painted as coloured cells over the X/Y plane (`ax.pcolormesh`, the
    `pcolor` of MATLAB) - a field over a cross-section, a map, a
    spectrogram.  The first column is X, the second Y and the third Z;
    further pairs of columns (`y`, `z`, `y`, `z`, ...) are further surfaces.
  * **Contour Lines**: The same x, y, z columns as the **lines of equal
    Z** (`ax.contour`), as the height lines of a map are drawn, with the
    values written on them if wanted.
  * **Filled Contours**: The **bands between** those lines, each in one
    colour (`ax.contourf`), with or without the lines themselves.
  * **Tricontour Lines** and **Filled Tricontours**: The same two pictures
    over the **triangles** that join the points (`ax.tricontour`,
    `ax.tricontourf`).  The points may lie anywhere; a grid of points is
    joined into triangles too, where the two styles above follow its cells.
  * **Streamplot**: The **streamlines** of a field of vectors
    (`ax.streamplot`) - a flow, an electric field.  Four columns, **x, y, u,
    v**: u and v are the X and the Y part of the vector at the point (x, y);
    further threes (`y`, `u`, `v`, ...) are further fields.  matplotlib
    needs an even grid: points that stand on one are taken as they are, an
    uneven grid and scattered points are interpolated onto one.
  * **3D Surface**: The same x, y, z columns as a **surface in space**
    (`ax.plot_surface`): Z is the height over the X/Y plane, z = f(x, y).
    The surface is turned with the pointer, each of its three axes can be
    made longer or shorter, and it is coloured by its height - see
    `3D surface properties` under `Curve properties`.
  * **3D Wireframe**: The same x, y, z columns as a **net of lines in
    space** (`ax.plot_wireframe`), on the very axes of the 3D Surface: it is
    turned, sized and given its axes, ranges and ticks the same way.  The
    lines are drawn in one colour, or each piece of a line in the colour of
    its height (with a colour bar); their number, width and style are set
    in its curve properties.  Points that stand on no grid are joined into
    the edges of triangles.
  * **3D Scatter**: The same x, y, z columns as **points in space**
    (`ax.scatter`), in any order, on the very axes of the 3D Surface.  Each
    point has the colour of its height or all have one colour; the marker,
    its size and its edge are set in the curve properties.
  * **Pie Chart**: The values of **one** column as slices of a circle
    (`ax.pie`). The first column of the table names the slices, the
    percentages can be written on them, and the pie may be turned, pulled
    apart or opened into a doughnut.  The names and the percentages can be
    switched off, moved in or out, laid along their own slice and given
    their own font size and colour, and every name can be changed on its
    own.

Selecting a style updates the button icon and immediately opens a diagram
rendered in that style. Any curve's style can also be switched individually at
any time from the **Curve properties** dialog.

### The formula bar and Excel-like operations

Directly above the table sits the **Formula Bar**, giving APlot full spreadsheet
capabilities similar to Excel:

* **Cell Address Box** (left): Displays the coordinate of the currently focused
  cell (e.g., `A1`, `B3`). You can type any valid cell reference here and press
  `Enter` to jump straight to that cell.
* **fx Symbol**: Indicates formula entry mode.
* **Formula / Value Entry**: Displays and edits either the raw formula (starting
  with `=`) or the plain text value of the active cell.
* **Commit (`✓`) button**: Confirms and saves the formula or value (`Enter`).
* **Cancel (`✕`) button**: Discards edits and restores previous content (`Esc`).

The bar carries nothing else: **filling down** and the **column operations**
live where they are needed and do not take room above the sheet.

* **Fill down**: the black fill handle of the selection, or `Fill Down` in
  the right click menu of a cell or a heading (`Ctrl/Cmd+D` now belongs to
  `Edit > Duplicate`, see section 3).  It copies the
  top cell's formula or value down across the selected block of rows,
  automatically adjusting relative row references (e.g. `=A1+B1` becomes
  `=A2+B2`, `=A3+B3`) while preserving absolute references (e.g. `$A$1`).
  Pulled with the **black square**, two selected numbers make a series
  instead of a copy - see `Pulling a series out of two numbers` below.
* **Column Math**: `Column Math...` in the right click menu of a cell, or
  `Calculate Column '<name>'...` in the right click menu of a heading.  It
  calculates entire columns at once using presets or mathematical formulas.

### Excel-style cell fill handle and row/column numbering

* **Interactive Fill Handle (black square)**:
  * When any cell or block of cells is selected, a solid black square handle appears at the bottom-right corner of the selection outline.
  * **Click and Drag Down**: Pulling the black square down carries the
    selection on across the rows below, with a real-time feedback outline,
    and computes the results at once.  What is written depends on what was
    selected - a **series**, a **formula** or a **copy**; see the next
    section.
  * **Option+Double-Click / Double-Click**: Double-clicking the fill handle (or pressing `Option`/`Alt` while double-clicking) automatically fills down all rows until the adjacent left or right column has empty cells, exactly like Microsoft Excel - and if there is no neighbouring column with data, down to the last row of the sheet.  Only the **columns of the selection** are filled: the handle of a single cell fills that one column, and a formula in the cell beside it is left as it is.
  * The handle has to be **pulled** by a few pixels before it fills
    anything, so a click on it - or the first click of a double click,
    with the little twitch of the hand that goes with it - never fills
    the neighbouring cell by accident (half of the square lies over the
    next column).
  * The handle is always **on top of the cell editor**, so it can be grabbed
    at once - also right after walking to the cell with the arrow keys,
    while the cell is still open for typing.

#### Pulling a series out of two numbers

Selecting **two or more cells** of a column before pulling the black square
turns the fill handle into a **series generator**: the step is worked out
from the numbers themselves and the series is continued for as many rows as
the handle is pulled over.

| Selected | Pulled down |
| --- | --- |
| `1` | `1, 1, 1, 1, ...` - one cell alone is copied, as before |
| `1`, `3` | `5, 7, 9, 11, ...` - the difference is the step |
| `10`, `8` | `6, 4, 2, 0, -2, ...` - a falling series counts down |
| `0.5`, `0.75` | `1.0, 1.25, 1.5, ...` - fractions are exact |
| `2`, `4`, `6` | `8, 10, 12, ...` - three or more cells work as well |

* The step of **two** cells is simply their difference.  With **more** than
  two it is their **average** difference, so an evenly spaced selection is
  continued exactly and an uneven one carries on from the last value with
  the average step.
* **`Option`/`Alt`+double click** (or a plain double click) on the black
  square writes the series all the way down: to the end of the data in the
  neighbouring column, or to the last row of the sheet if there is none.
* Every **column** of the selection decides for itself, so a block of two
  rows and three columns pulled down gives three series with three
  different steps.
* Whole numbers stay whole (`1, 3, 5`, never `1.0, 3.0, 5.0`).
* Anything that is **not a plain number** - a text, an empty cell - is
  copied, exactly as it was before, and a **formula** is still replicated
  with its row references moved along (`=A1*10` becomes `=A2*10`,
  `=A3*10`, ...).
* While the handle is being pulled, the **status bar** at the bottom says
  what will be written: *"Series, step 2:  5, 7, 9, ...   (7 rows)"* or
  *"Fill down: the value is copied into 3 more rows"* (or *"the formula is
  carried on into ..."*), and while the sheet is growing *"- the sheet
  grows by 25 rows"*.
* **Held against the bottom edge of the sheet, the table scrolls on by
  itself**, and the fill follows it down - so a series can be pulled far
  past the rows that happen to be on the screen without letting go of the
  button.  The further past the edge the pointer is, the **faster** it
  goes: one row per step at the edge, one more for every 12 pixels beyond
  it (40 at most).  The top edge does the same upwards.  Bringing the
  pointer back inside the table stops it at once.
* **Past the last row the sheet grows.**  When the last row of the sheet
  is on the screen and the handle is still held below it, **new rows
  appear** under the last one, step by step - faster the further down the
  pointer is - for as long as the button is held, and the fill goes on
  into them.  Letting go fills every row that was reached.  Pulled to the
  **right**, past the last column, the sheet gains **new columns** the
  same way (`Y10`, `Y11`, ...; they go on the first Y axis).  Rows and
  columns that were added but not reached in the end - the pointer was
  brought back before letting go - are taken away again, so the sheet
  only grows by what was filled.  The fill and the new rows are one step
  that `Undo` takes back.
* A **double click** on the black square never adds rows: it fills down to
  the end of the data in the neighbouring column, or to the last row the
  sheet already has.
* **Column Letters (A, B, C, ..., AA, AB, ...)**:
  * Displayed directly below the axis selection checkboxes in the axis check bar.
  * Also displayed in the column table headers (e.g. `A  (Time)`, `B  (Voltage)`).
  * **Clicking a letter selects that whole column**, exactly the way clicking
    a row number selects the whole row - see below.
* **Row Line Numbers (1, 2, 3, ...)**:
  * Displayed in a fixed left-side header column, painted with the very
    background of the table itself, so the strip of numbers never stands
    out against the cells (the themes of the systems differ - the one of
    macOS is a dark grey).
  * Stays pinned on the left when scrolling horizontally, while scrolling vertically in lockstep with the spreadsheet table data.
  * Clicking or dragging along row numbers selects full rows.
  * Clicking the top-left corner indicator (`◢`) selects all cells in the spreadsheet.

#### Selecting a whole column or a whole row from its heading

The letters above the columns and the numbers beside the rows work the same
way, so a whole line of the table is always one click away:

| Click | What is selected |
| --- | --- |
| a column letter (`A`, `B`, `C`, ...) | that **whole column**, from the first row to the last |
| a row number (`1`, `2`, `3`, ...) | that **whole row**, from the first column to the last |
| the corner (`◢`) | the **whole table** |

* **Dragging** along the letters (or along the numbers) takes a **range** of
  columns (or rows), and it may be dragged in either direction.
* **Held against an edge of the sheet, the table scrolls on by itself** -
  downwards and upwards along the numbers, sideways along the letters -
  and the block grows with it, so a range can reach far past the rows and
  the columns that happen to be on the screen without letting go of the
  button.  Bringing the pointer back inside stops it at once, and the
  scrolling ends at the last (or the first) row or column of the sheet.
  The black fill handle behaves the same way, in both directions.
* **`Shift`+clicking** another letter stretches the block from the one that
  was clicked first to that one.
* The letter of every column the block touches is **tinted**, just as the
  numbers of the rows it touches are - so it is always visible what the
  block covers, even where it has scrolled out of sight.
* What is selected is an ordinary block, so everything works on it:
  `Ctrl/Cmd+C` copies the column, `Delete` empties it, `Ctrl/Cmd+D`
  duplicates it under itself, and the arrow keys walk on from the cell the
  click left the cursor in.  `Ctrl/Cmd+Space` does the same thing from the keyboard.
* **`Shift`+an arrow key** stretches the block one cell at a time, and the
  sheet **follows the end of it in both directions**: down into the rows
  and sideways into the columns that were not on the screen, and back
  again.  A plain arrow key does the same for the cell the cursor moves
  to.  **Whole columns** (a letter clicked) grown with `Shift+Left` /
  `Shift+Right` stay whole columns and the sheet **stays at the rows on
  the screen** - it does not jump to the last row, the end of the block;
  whole rows grown with `Shift+Up` / `Shift+Down` keep the columns on the
  screen the same way.
* **Right clicking** a letter opens the menu of that column -
  `Calculate Column...`, `Sort`, `Insert Column Before / After...`,
  `Rename...`, `Delete Column` - the same menu as a right click on the
  column heading itself.

#### Formula syntax and functions

Formulas begin with an equals sign (`=`). Standard Excel cell coordinates (e.g.
`A1`, `B2`), absolute coordinates (`$A$1`, `A$1`, `$A1`), and ranges (`A1:A10`,
`B2:D10`) are fully supported:

* **Arithmetic**: `+`, `-`, `*`, `/`, `^` (exponentiation), `%`.
* **Comparisons**: `=`, `<>`, `<`, `<=`, `>`, `>=` - a single `=` compares,
  as in Excel (`=IF(A1=0, 1, 2)`); `==` and `!=` work too.
* **Math & Statistics**: `SUM(...)`, `AVERAGE(...)` / `AVG(...)`,
  `COUNT(...)`, `MIN(...)`, `MAX(...)`, `MEDIAN(...)`, `STDEV(...)`,
  `ABS(x)`, `ROUND(x, decimals)`,
  `INT(x)`, `SQRT(x)`, `POWER(base, exp)`, `EXP(x)`, `LN(x)` / `LOG(x)`,
  `LOG10(x)`, `LOG2(x)`, `MOD(n, d)`.  The statistics take ranges and
  single values, as many as needed: `=MIN(A1, B2)`, `=SUM(A1:A5, C1)`,
  `=MAX(A1:A10, C1:C10)`.  `ROUND` takes a 5 away from zero, as Excel does
  (`ROUND(2.5, 0)` is 3), and `INT` rounds down (`INT(-2.5)` is -3).  A
  function whose name ends in digits
  is read as a function, never as a cell (`LOG10(A1)` is the base-10
  logarithm of `A1`, not the cell `LOG10`).
* **Trigonometry**: `SIN(x)`, `COS(x)`, `TAN(x)`, `ASIN(x)`, `ACOS(x)`,
  `ATAN(x)`, `DEGREES(rad)`, `RADIANS(deg)`, `PI()`.
* **Constants**: `pi`, `e` and `tau` are numbers on their own, so they can be
  written straight into an expression - `=sin((B1+C1)+pi/6)`, `=2*pi*A1`,
  `=B1/e`. `PI()` and `E()` still work as functions as well. A column that
  really carries one of these names (or, for `e`, a sheet wide enough for a
  column `E`) keeps its own meaning: the column always wins over the constant.
* **Logic**: `IF(condition, value_if_true, value_if_false)`, `AND(c1, c2, ...)`,
  `OR(c1, c2, ...)`, `XOR(c1, c2, ...)`, `NOT(c)`; `and` and `or` may also
  stand between two conditions (`=IF(A1>0 and B1>0, 1, 0)`).  `IF` works out
  only the value it gives back, so `=IF(A1=0, 0, 1/A1)` is 0 and not
  `#DIV/0!`; without a third value it gives 0 (FALSE).
* **Small letters or capitals**: every function and every cell can be written
  in either - `=if(c8<0.5,0,1)` is `=IF(C8<0.5,0,1)`, and `=sum(a1:a5)` is
  `=SUM(A1:A5)`.  The arguments may be separated by `;` as well, as in a
  spreadsheet set to a language that writes decimal commas:
  `=IF(C8<0.5;0;1)`.
* **Random numbers**: `RAND()` draws a number with a **uniform**
  distribution between 0 and 1, `RAND(low, high)` one between `low` and
  `high`.  `RANDN()` draws one with a **normal** (Gaussian) distribution of
  mean 0 and standard deviation 1, `RANDN(mean, sd)` one of the mean and
  standard deviation given.  Filled down a column (the fill handle, or
  `Fill Down`), every row gets a number of its own, and they can be part
  of a larger formula: `=A1 + RANDN(0, 0.05)` adds noise to a column.

  Unlike Excel, the numbers **stay what they are** while the sheet is
  worked on - an edit elsewhere, Undo, saving and opening the file do not
  change them, so a diagram of them does not change under the user's
  hands either.  **`Edit > New random numbers`** (`F9`, as in Excel) draws
  all of them anew for the sheet in front; it is one step that `Undo`
  takes back.  Column Math knows `rand()`, `rand(low, high)`, `randn()`
  and `randn(mean, sd)` as well, with one number for every row.

#### Error reporting and safety

Formulas are evaluated using an AST-based calculation engine with cycle
detection. When an invalid expression or calculation issue occurs, Excel-style
error codes are displayed:

* `#DIV/0!`: Division by zero.
* `#NAME?`: Unrecognized function or variable name.
* `#CYCLE!`: Circular dependency detected between cells (e.g., `A1` depends on
  `B1` which depends back on `A1`).
* `#REF!`: A cell reference outside the table - or one whose row or column
  has been deleted.
* `#VALUE!`: Incompatible operand types.

#### The formulas follow the rows and columns that move

A formula does not only live in a cell, it also **points** at cells, and
inserting or deleting rows and columns moves both.  Every stored formula of
the sheet is rewritten so that it goes on saying what it said before:

* **Inserting a row** above row 14 turns `=log(A14)/log(10)` into
  `=log(A15)/log(10)` - in the formula that moved down with that row and in
  every other formula that referred to it.  A reference to a row **above**
  the new one is left alone.
* **Deleting rows** moves the references of the rows below them **up** by as
  many rows as were removed; a reference to a row that is **gone** becomes
  `#REF!`, so a broken calculation says so instead of quietly reading the
  wrong cell.
* **Inserting a column** in front of another shifts the letters: `=A1*100`
  becomes `=B1*100`.  **Deleting** one shifts them back, and a reference to
  the deleted column becomes `#REF!` as well.
* Ranges move with everything else, so a new row inside `=SUM(A1:A5)` makes
  it `=SUM(A1:A6)`.
* This is what a spreadsheet does, and unlike **pulling a formula down**
  (where `$A$1` stays put on purpose), a **fixed** reference moves here too:
  `$A$14` becomes `$A$15`, because it is the values themselves that moved.
* Whole columns of calculated cells therefore survive editing: pull
  `=log(A1)/log(10)` down over a thousand rows, insert or delete rows
  anywhere, and every cell still reads the value beside it.

#### Status bar summary

Whenever a block of cells is selected in the table, the status bar at the bottom
of the window immediately shows a live statistical summary of the numeric
cells.  The strip keeps the plain background of the window and writes in
the **blue of the row numbers and the column letters**, so the numbers at
the foot of the sheet plainly belong with the heads of the block they are
about:

> `Average: 24.50   Count: 12   Sum: 294.00   Min: 10.00   Max: 45.00`

#### Right-click context menus

Right-clicking inside the table opens a context menu:
* On any **cell**: `Cut`, `Copy`, `Paste`, `Fill Down`, `Duplicate`,
  `Column Math...`, `Clear Cells`, `Exclude / Include Values (#)`,
  `Cell Color` (the colours of the paint bucket and `No color`),
  `Sort Increasing (1 → 9)`, `Sort Decreasing (9 → 1)` (see
  `Sorting the rows`),
  `Use Row N as Column Names` (promotes that row to column headings and cleans away leading comment/header rows in one undoable step),
  `Insert Row Above`, `Insert Row Below`, `Delete Row(s)`.
* On any **row number**: `Use Row N as Column Names`, `Cut`, `Copy`, `Paste`,
  `Insert Row Above`, `Insert Row Below`, `Delete Row(s)`.
* On any **column header**: `Calculate Column '<name>'...`, `Sort Ascending`,
  `Sort Descending`, `Fill Down`, `Insert Column Before...`,
  `Insert Column After...`, `Rename '<name>'...`, `Delete Column '<name>'`
  (on a heading inside a selection of several columns:
  `Delete N Selected Columns`).

### Column Math dialog

The **Column Math** dialog (`Column Math...` in the right click menu of a
cell, or `Calculate Column '<name>'...` on a column heading) lets you
compute entire columns quickly without
having to drag formulas across every row:

* **Target column**: Choose an existing column to overwrite, or select `[New Column]`
  to create a new one automatically.
* **Presets**:
  * **Scale and Offset**: `a * x + b` (e.g., multiply by a gain factor and add a bias).
  * **Normalize**: Rescales values linearly into the range `[0, 1]`.
  * **Standardize (z-score)**: Subtracts the mean and divides by standard deviation:
    `(x - mean) / std`.
  * **Subtract Mean**: Centers the column around zero: `x - mean(x)`.
  * **Cumulative Sum**: Running sum down the column: `cumsum(x)`.
  * **Difference / Gradient**: Numerical derivative: `diff(x)`.
  * **Moving Average / Smooth**: Rolling window mean: `smooth(x, window=5)`.
  * **Linspace / Index**: Evenly spaced numbers or row index sequence:
    `linspace(0, 100)`.
* **Custom Expressions**: Write any algebraic expression referencing column
  names or letters directly (e.g., `A * 2 + B` or `col('Y1') / 1000`).

### What the columns mean

**Every** diagram reads the table the same way: the **first column is the X
axis** and the **second one is the value** of the first curve.  What follows
depends on the kind of diagram:

| Diagram | The columns |
| --- | --- |
| Line + Symbol, Line, Scatter, Bar Chart, Stacked Bar Chart, Grouped Bar Chart | `x`, `y1`, `y2`, `y3`, ... - one curve per column |
| Error Bar (Median, SD) | `x`, `mean1`, `std1`, `mean2`, `std2`, ... - **in pairs** |
| Error Bar (Median, +error, -error) | `x`, `mean1`, `up1`, `down1`, `mean2`, ... - **in threes** |
| Error Bar (Median, upper, lower limits) | `x`, `median1`, `max1`, `min1`, `median2`, ... - **in threes** |
| Colour Surface, Contours, Tricontours, 3D Surface, 3D Wireframe, 3D Scatter | `x`, `y`, `z`, `y2`, `z2`, ... - **in pairs** |
| Streamplot | `x`, `y`, `u`, `v`, `y2`, `u2`, `v2`, ... - **in threes** |
| Histogram | **every** column on its own: a sample of raw values that the diagram counts itself |
| Box Plot, Violin Plot | **every** column on its own, the first one too: a sample of raw values |
| Only the first column filled | that column is the **curve** and the X axis is the **row number** |
| The first column holds **names** (no numbers at all) | every other column is a curve and the X axis is the **row number** |

An **error bar** diagram therefore reads the columns two by two: the third
column is the length of the error bar of the second one, the fifth belongs
to the fourth, and so on.  Five columns give **two** curves with their own
error bars, seven columns give three, and so on.  The **(Median, +error,
-error)** style reads them three by three instead: the third column is how
far the bar reaches **up** from the second one and the fourth how far it
reaches **down**, then the fifth column is the next curve.  Seven columns
give **two** curves there.  Both lengths are taken as lengths, so a minus
sign in front of the downward error changes nothing.

The **(Median, upper, lower limits)** style reads the same threes, but its
two columns hold the **values where the bar ends**: a median of 5 with the
limits 7 and 4 has a bar from 4 to 7.  The larger of the two is the upper
limit, whichever column it stands in.  An empty limit leaves out that half
of the bar.

**An empty column never begins a pair (or a group of three).**  A sheet
nearly always carries a few blank columns at its end, and once a fitted
curve has been glued to that sheet they stand between the measurements and
the fit; counting them as curves would shift every group from there on and
swallow the fitted column as somebody's error bars.  So a group starts at
the first column that really holds numbers, and the one (or two) columns
after it are its errors, full or empty.  Type a value into a blank column
and it becomes a curve at the next `Update`, exactly as in every other
kind of diagram.  The `std` columns are used
up as the errors and are not drawn as curves of their own, so every one of
them has to stay ticked in the strip above the table.  A last `mean` column
with no `std` beside it still gets a curve (with a 5 % error, which can be
changed in `Curve properties`).

A **histogram** is the one diagram that does not read the first column as an
X axis, because it does not need one.  Each column is a **sample of raw
measurements** and the diagram makes the statistics itself, exactly as
`ax.hist` does: the range the values of that column cover is cut into
**bins** of equal width and the values are counted.  The X axis is then the
value of the measurement and the Y axis is how many of them fell into each
bin.

* **One column is enough.**  A thousand numbers in the first column alone
  give a histogram straight away - no second column, no counting by hand.
* **Every filled column gets its own histogram**, the first one included,
  and each of them is counted separately over its own range.  A column that
  is empty (or ticked off in the strip above the table) is simply left out.
* **The number of bins is 20 by default** and belongs to the curve: open
  `Curve properties` (double click the bars) and set `Bins` in the
  **Histogram properties** section.  The sample is counted again at once and
  the range follows.  Every histogram can have a different number of bins.
* Empty cells and text are not measurements, so they are left out of the
  counting: only the numbers are counted.
* The bars are exactly as wide as a bin, so they stand side by side with no
  gap, and the counts start at zero.

Bins that are already counted in the table (one row per bar, `x` = the
position of the bar and `y` = its height) are a **bar chart**, not a
histogram - that is what the `Bar Chart` style is for.

### Dates

A column whose every value is a **date** is a date column, and a diagram
draws it on a **time axis**: the curve stands at its days, and the ticks
carry dates - only as much of them as they need (`Mar`, `05`, `09`, ...
with `2024-Mar` at the end of the axis; months, years or hours, as the
range asks).  A date is typed, pasted or read as text, in any of these
forms (a time of the day may follow: `12:30`, `12:30:15`):

| Form | Example |
| --- | --- |
| year first (ISO) | `2024-03-01`, `2024-03-01T12:30`, `2024.03.01.`, `2024/03/01` |
| day first, with dots | `01.03.2024` |
| slashes, the year last | `3/1/2024` - month first; a column with a first number above 12 (`13/1/2024`) is read day first |
| with the name of the month | `15-Nov-1998`, `15 Nov 98`, `Nov 15, 2024`, `1998-Nov-15` |

* A single value that is no date - a word, a number, `2024-02-30` - makes
  the column an ordinary one again; empty cells are gaps, as everywhere.
* The **X column** of dates gives a time axis; so does a **Y axis** whose
  every curve is a column of dates (when something happened).
* **Axes properties**: `From` and `To` show and take dates (a number is
  read as a day number); `Major ticks interval` counts **days** - 7 for a
  week, and 28 or more are whole months, 360 or more whole years, the
  ticks standing on the first day of each.  The automatic range ends on
  whole days (whole hours or minutes for a short range).
* **Sorting** by a date column puts the rows in the order of time, in any
  of the forms above.
* **Sheets glued together** are matched up on the day, whatever form each
  of them writes its dates in.
* **Regression** fits against the days (the slope of a straight line is
  then per day, counted from 1970-01-01) and writes the fitted curve at
  its dates.
* An **Excel** workbook gives its dates as dates of the sheet
  (`2024-03-01`, with the time when a value of the column has one);
  **Export as matplotlib script** writes the day numbers with the same
  date ticks.

Inside a diagram a date is the day number of matplotlib - days since
1970-01-01, the time of the day as the fraction - so the `.aplt` file
keeps the dates of the sheet as they were typed, and an axis range as
day numbers.

### One single column: the row number is the X axis

A column of numbers on its own is a **series of measurements**, not an X
axis, so it does not need a second column to be plotted:

* Type (or load) values into the **first column only** and press `Plot`:
  that column becomes the curve and the X axis becomes the **row number of
  the table** - `1` for the first row, `2` for the second, exactly the
  numbers standing beside the cells.  The X axis is called `Row`.
* It works for **every style**: line, line with symbols, scatter, bar chart
  and error bar all draw the values against the row numbers.  (A histogram
  needs no X axis at all: it counts that column, see above.)
* The other columns of the sheet may be there as long as they are **empty** -
  the blank columns a fresh sheet fills the window with change nothing.
* As soon as a **second column is filled**, the first one goes back to being
  the X axis and the diagram is drawn against it - and the label of the X
  axis follows, unless a text was written into it by hand.
* Empty cells stay **gaps**: the row numbering keeps counting, and the curve
  is simply broken at the missing point.
* This is a fallback for a sheet that has nothing else, not a way around the
  check buttons: if a filled column was **switched off** on purpose, the
  program asks for a tick instead of quietly drawing the first column alone.

**A first column of names counts the rows too.**  A table like
`Solar, Wind, Hydro | 24, 19, 15` is the natural shape of a pie or a bar
chart, but its first column holds not a single number, so it is no X axis
either.  Every column after it then becomes a curve drawn against the **row
number**, and the X axis is again called `Row`.  That is what makes a pie of
such a table switchable to a line or a bar chart and back without an empty
frame in between.  A number typed into the first column makes it the X axis
again at once.

**The names are written under the X axis.**  With such a first column the
ticks of the X axis stand at the row numbers and carry the **names** -
`Solar`, `Wind`, `Hydro` - instead of 1, 2, 3, so a bar chart of categories
reads as one.  Long names can be turned upright with `Number angle [°]`
(see `Axes properties`).

### Which columns are plotted, and against which axis

Above the column headings there is a strip with **two check buttons for
every column**, side by side:

| Above | The two boxes | What they mean |
| --- | --- | --- |
| the first column | `x_B` and `x_T` | the **bottom** and the **top** X axis |
| every other column | `y_L` and `y_R` | the **left** and the **right** Y axis |

Resting the pointer on any of them pops up its full name - `Bottom x-axis`,
`Top x-axis`, `Left y-axis`, `Right y-axis` - so the short labels never have
to be guessed.  A column is never made **narrower than its two check
buttons**: pulling the window in stops there and the horizontal scroll bar
takes over, so neither the switches nor the numbers under them can be
squeezed out of sight.  `Settings > Spreadsheet > Column width` sets the
starting width; anything smaller than that minimum is raised to it.

**A column is made wider or narrower** by dragging the right edge of its
heading, and it **keeps that width**: it no longer stretches with the
window, so neither a redrawing of the sheet nor a resized window pulls the
edge back.  The other columns still share out the rest of the window, and
when the columns are wider than the window, the table scrolls sideways.
The width follows the column when it is renamed, is copied with
`Duplicate tab` and is written into the `.aplt` file.

The rules are simple:

* **each box is a switch of its own.**  A Y column with `y_L` ticked is
  drawn against the left scale, with `y_R` alone against the right scale.
  With **both** ticked the curve is drawn against the **left** scale, and
  that scale is drawn on the **right side as well** - tick marks and
  numbers on both sides, the axis label on the left - the way both X boxes
  draw the X scale below and above.  A curve whose only box is `y_R` has a
  scale of its own, and then the right side is that scale's: the left
  scale is repeated there only while no curve is on the right scale.
* the **first column** always feeds at least one of the two X axes: `x_B` is
  ticked when the data arrives, and ticking `x_T` instead moves the whole X
  scale - its numbers and its label - **above** the plot area.  With
  **both** boxes ticked the same X scale is drawn **below and above** the
  plot area: tick marks and numbers on both sides, the axis label below.
  The last ticked box cannot be switched off; the data has to have an X
  axis.  In a
  **histogram** that column is a sample like any other and is counted as
  well, while its `x_B` / `x_T` tick still decides whether the value scale
  is drawn below or above the bars.
* every **other column** may have **both boxes empty**: then that column is
  simply not plotted.  The data stays in the table, it is only left out of
  the diagram.
* ticking `y_R` gives that curve **its own scale on the right**, with its
  own range, its own numbers and its own label.  This is what makes two
  quantities of completely different size - per cent and counts, degrees and
  volts - readable in one diagram.
* `Plot` opens a diagram of the ticked columns, and `Update plot` follows
  every change: a column that was unticked disappears, one that is ticked
  again comes back **with the look it had** (colour, line style, marker,
  filling, legend text; the saved graph remembers it too), and moving the tick from `y_L` to `y_R` (tick `y_R`,
  then untick `y_L`) **moves that curve to the other scale** while it keeps
  its colour, its line style and its legend box.
* with nothing ticked the program says so instead of drawing an empty
  diagram - as long as there really is a filled column that was switched
  off.  **One single filled column** needs no tick of its own: it is drawn
  against the row numbers (or counted, in a histogram).
* the ticks are kept while the table is edited (adding rows, renaming a
  column, adding a column - a new column starts on `y_L`) and are reset to
  the first axis of every column whenever new data is loaded.

The colours are handed out per curve, not per axis, so the first curve on
the right is **not** painted in the same colour as the first one on the
left.

A saved `.aplt` file always contains the **whole** table, and the diagrams
in it keep exactly the curves they had when they were saved, each one on
the axis it was drawn against.

### How many columns there are

The **blank sheet the program starts with** is filled with as many columns
as the window can show: the names from
`Settings > Spreadsheet > Column names` come first (`X`, `Y1`, ...) and the
rest are added as `Y2`, `Y3`, ... until the width of the window is used up.

* **Widening the window brings more columns**, one for every column width
  that fits.
* **Narrowing it keeps every column** that is there and lets the horizontal
  scroll bar take over, so nothing can be lost by making the window small.
* As soon as **one value is typed** into the sheet - or a data file is
  loaded - the columns stop appearing by themselves: from then on the table
  is your data and only `Add column` (or the fill handle pulled past the
  last column) changes its shape.
* A sheet that is emptied again (a fresh start) fills the window again.

`Add column` and `Delete column` work at any time, and a column that is
empty from top to bottom is simply not plotted, so a few spare columns cost
nothing.

### Editing cells

* The sheet has the keyboard **as soon as the window opens**: cell `A1` is
  already marked, the arrow keys walk from cell to cell and typing starts
  writing - nothing has to be clicked first.  The sheet that is brought to
  the front, and the one left in front by an opened graph, take the
  keyboard the same way.
* **Coming back to the window** - a click on its title bar, on its icon in
  the Dock, `Cmd+Tab` - gives the keyboard back to the sheet as well, so
  the arrows and the typing work at once, without clicking a cell first.
  The same happens after a toolbar button was clicked.  A cell that is
  being written, the formula bar and the name of a tab keep the keyboard,
  and a key that would otherwise have gone nowhere is handed to the sheet,
  so even the very first arrow or digit is not lost.
* **Just start typing**: the first character opens the cell under the
  cursor and is the first character in it, as in a spreadsheet.  `Enter`
  or `F2` opens it with the value that is there instead.
* Click a cell to edit it.  The text is selected, so typing replaces it.
* `Enter` or `Down` moves one row down, `Shift+Enter` or `Up` one row up.
* `Tab` moves right, `Shift+Tab` moves left; at the end of a row the cursor
  wraps to the beginning of the next one (and `Shift+Tab` back to the end
  of the row above).  Before the very first cell there is nothing, so the
  cursor stays there.
* Leaving the last row appends a new row automatically, so the table grows
  as long as you keep typing.  This can be switched off in the settings
  (the cursor then stays in the last row).
* **Nothing typed is lost, however fast**: the next cell opens within the
  same key press, and keys that come in before it is on the screen - a
  quick `1`, `Tab`, `2`, `Tab`, `3`, `Enter`, or a moment the computer is
  busy redrawing a diagram - go into the cells they were meant for.  (Up to
  1.3.7 such keys could go missing, or end up in the cell just left.)
* `Left` and `Right` move the text cursor inside the cell, and step to the
  neighbouring cell once the cursor has reached the end of the text (at the
  end of a row they wrap to the next one, exactly like `Tab`).
* `Ctrl`, `Cmd` or `Alt` together with any arrow key always jumps to the
  neighbouring cell, whatever the text cursor is doing.
* `Esc` cancels the edit and keeps the previous value.
* Text can be selected **with the pointer**: press in the cell and drag
  across the characters - the editor opens with the press, so the drag
  highlights exactly the part you sweep over (leaving the cell during the
  drag selects a block of cells instead).  A plain click selects the whole
  text, a double click a word.
* While a block is dragged out, holding the pointer at the bottom (or the
  top, or a side) of the table keeps scrolling it row by row, and the block
  follows - the selection is not limited to what is on the screen.
* `Shift+Left/Right` extend the selection inside the cell, `Ctrl+A`
  (`Cmd+A` on macOS) selects the whole text of the cell and `Ctrl+C`
  (`Cmd+C`) copies it.
* `Esc` closes the editor and leaves the keyboard on the table itself,
  where the arrow keys walk from cell to cell - and `Tab` and `Shift+Tab`
  as well, along the row.
* `Enter` (or `Esc`) in the **formula bar** gives the keyboard back to the
  sheet, and so does jumping to a cell with the address box: the arrows walk
  on from there at once.

Values that look like numbers are stored as numbers; everything else is
kept as text and is ignored when plotting.

### Selecting several rows and columns

The table always has a **highlighted block** of cells, marked by a blue
rectangle around it.  It can be one cell or a whole rectangle of rows and
columns.  Rows are **tinted** light blue only when the block covers every
column of them - that is, when whole rows were selected on purpose (with
`Shift+Space`, `Ctrl/Cmd+A`, or by taking the selection across all the
columns).  Clicking or editing a single cell marks that cell alone and
leaves its row quiet.

| Action | What happens |
| --- | --- |
| Click a cell | That cell alone is the block, and it is opened for editing. |
| Drag with the pointer | Inside the pressed cell it highlights its text; leaving that cell it selects the block between the pressed and the released cell.  Dragging to the edge of the table **scrolls it on** as long as the pointer stays there, so rows and columns below or beside the window can be selected as well. |
| `Shift`+click a cell | Stretches the block from where it started to that cell. |
| Click a column letter (`A`, `B`, ...) | Selects that **whole column**; dragging along the letters takes a range of them, and `Shift`+click stretches the block. |
| Click a row number (`1`, `2`, ...) | Selects that **whole row**; dragging along the numbers takes a range of them. |
| Click the corner (`◢`) | The whole table. |
| `Shift`+click a heading | Selects that whole column. |
| `Shift`+arrow keys | One row or column more (or less) in the block - this also works while a cell is being edited, where `Shift+Up/Down` leaves the editor at once and `Shift+Left/Right` first select the text of the cell. |
| Arrow keys (no Shift) | Walk from cell to cell; the block collapses to that one cell. |
| `Tab` / `Shift+Tab` | One cell to the right / to the left, on to the next row (the previous one) at the end of a row - the keyboard stays on the table. |
| `Shift+Space` | The whole rows the block touches (they become tinted). |
| `Ctrl/Cmd+Space` | The whole columns the block touches. |
| `Ctrl/Cmd+A` | The whole table. |
| `Enter` or `F2` | Opens the cell under the cursor for editing. |
| Any letter, digit or sign | Opens the cell under the cursor and writes that character into it (what was there is replaced).  `Ctrl`, `Cmd` and `Alt` together with a key stay commands and never write. |

The open cell always carries a **blinking blue cursor** and always has the
keyboard, even when a diagram window was the one in front a moment before
(after a graph was opened, for instance): the cell takes the keyboard back
for itself, and a diagram window never takes it away from a cell that is
being edited.  Clicking in the diagram, as always, gives the keyboard back
to the diagram.  **The keyboard follows the window in front**: going back
and forth between the sheet and a diagram (a click on a title bar, the
Dock, `Cmd+Tab`), editing cells in between, `Update`, or the axes window
opened and closed again - the window that comes to the front has the
keys, and in a diagram the arrows move the selected object.

The block is what the data operations work on:

| Keys | What happens |
| --- | --- |
| `Ctrl/Cmd+C` | Copies the block as tab separated text - several rows and columns at once, ready for a spreadsheet program. |
| `Ctrl/Cmd+V` | Writes tab separated text (from this program or another one) into the table, starting at the **top left cell of the block**; the shape of the text decides the shape of what is written, so a block of two columns fills two columns even when only one cell is selected.  The table grows if the text is larger than the table: it gets new rows at the bottom and new columns on the right, so nothing pasted is cut off, and `Undo` takes the paste and the new rows and columns back in one step.  This also works while a cell is being edited - only a single value (no tabs, no line breaks) is pasted into the text of that cell. |
| `Ctrl/Cmd+X` | Copies the block and empties it (inside a cell editor it cuts the selected text instead). |
| `Ctrl/Cmd+D` | `Edit > Duplicate`: the block again, in the rows just under it.  (Filling down keeps the fill handle and the `Fill Down` line of the right click menu.) |
| `Ctrl/Cmd+Z` | Takes the last change back; `Shift+Ctrl/Cmd+Z` does it again (see section 3). |
| `Delete` or `Backspace` | Empties the cells of the block. |
| `Delete row` button | Removes every row of the block. |

**Copying carries the values, not the formulas.**  What goes on the
clipboard is what the cells **show**: copying a calculated column and
pasting it somewhere else gives the numbers there, not the expressions
behind them.  That is what makes it possible to hand a result to another
program, or to freeze a calculated column into plain data.

**An emptied cell is really empty.**  A cell that is **cut**, **cleared**
(`Delete`) or **written over** with a pasted value loses the formula that
stood in it, together with its value: it is not a calculated cell any more.
Every other formula of the sheet is then worked out again at once, so a
formula that read one of those cells shows its new result immediately.

### Leaving a gap in a curve

An **empty cell is a gap, not a zero**: the curve is cut there instead of
being drawn straight across the missing point.  So a range of data can be
plotted in pieces:

1. select the cells that should not be plotted - a block, a whole row, or
   parts of a few columns,
2. press `Delete` (or `Clear cells` in the toolbar),
3. press `Update plot`.

Every curve whose cells were emptied is now drawn in two (or more) separate
pieces, with the markers of the remaining points where they belong.  Filling
the cells again joins the curve back together.

Nothing is thrown away and nothing is bridged: an empty cell in the Y
column, an empty cell in the X column and a **completely empty row** all
break the curve at that place.  So simply leaving a row empty in the middle
of the data is enough to cut the curve in two.

The only case with no curve at all is a column that is empty from top to
bottom.

### Leaving values out (the # button)

A value that should not count - an outlier, a reading that went wrong - does
not have to be deleted.  Select it (or a block of cells) and press the **`#`
button**, the one right of the paint bucket (or `Exclude / Include
Values (#)` in the right click menu of a cell):

* the value **stays in the sheet**, written as **`#value` in grey
  italics** - `#100.0` - so it is plain to see which values are left out,
  and nothing is lost;
* the **diagrams do not draw it** (after `Update`, as after any edit): the
  point is simply not there, and the line runs on from the point before it
  to the point after it - unlike an empty cell, which cuts the curve (see
  `Leaving a gap in a curve`).  A left out **X value** takes the whole row
  with it: that point is gone from every curve;
* the **regression does not fit it** (section 1.2);
* a **formula** that reads it gets `#N/A`, and a range goes without it:
  `SUM(B1:B10)` and `AVERAGE(B1:B10)` count only the values that are in.
  (`Column Math` works on the values as they stand.)
* a left out cell that **holds a formula** keeps showing its own number -
  `#0.5403` - even when the cells it reads are left out with it (a whole
  row selected and left out, say): it is worked out as if nothing were left
  out, since its number is shown but used nowhere.

**Pressing `#` again** on values that are all left out takes them back in.
For a block that is partly in and partly out, the first press leaves all of
it out and the second one takes all of it back.  Empty cells are never left
out.

The values left out move with their rows and columns - a row inserted above
them, a column deleted beside them, the sheet sorted - as the formulas do.
`Undo` takes the step back, and the `.aplt` file keeps them.  Typing a new
value into such a cell keeps it left out; copying it copies the value
itself.

### Colouring cells (the paint bucket)

Cells can be coloured to make them easy to find again - the values that
matter, the rows of one measurement, a column to check.  Select the cells
(a block, whole rows or columns) and press the **paint bucket**, the button
under `Add row`, left of the `#` button (or choose `Cell Color` in the
right click menu of a cell):

* the cells are painted **pale yellow** - empty cells too - and the values
  stay as they were, in dark letters on the colour;
* the **arrow** at the right of the button opens the list of the colours:
  yellow, orange, red, pink, purple, blue, green and grey, all of them
  pale so that the numbers stay easy to read.  Choosing one paints the
  selected cells at once, and the bucket keeps it: the strip under the
  bucket shows the colour the next press pours.  `No color` takes the
  colour away from the selected cells;
* **pressing the bucket again** on cells that all have its colour takes
  the colour away; a block that is only partly of that colour is painted
  all over.

The colour is a mark for the eye only: the diagrams, the regression and
the formulas do not see it.  A value left out with `#` keeps its colour
under the grey `#value`.  The colours move with their rows and columns - a
row inserted above them, a column deleted beside them, the sheet sorted -
and a deleted row or column takes its colours with it.  `Undo` takes a
colouring back, and the `.aplt` file keeps the colours of every sheet.
Copying cells copies their values, not their colours.

### Sorting the rows

The two buttons after the column tools, in the first row of the toolbar,
put the rows of the sheet in order: **Sort increasing** (an arrow pointing down beside `1` over `9`)
and **Sort decreasing** (the arrow beside `9` over `1`).  Reading down the
sheet, the values go as the digits on the button go.  The same two
commands are in the right click menu of a cell (`Sort Increasing (1 → 9)`,
`Sort Decreasing (9 → 1)`).

What is sorted depends on what is selected:

* **one cell** selected (wherever it is): the **whole sheet**, by the
  **first (X) column** - the usual case: the measurements in the order of
  X;
* a **block of several rows**: **only those rows**, by the **column of
  the block**; for a block over several columns, the column it was started
  from.  The rows above and below it stay where they are;
* **whole rows** (row numbers clicked): those rows, by the X column;
* a **whole column** (its letter clicked): the whole sheet, by that
  column.

**Whole rows move**, never one cell alone, so every X keeps its Y values
and their errors.  **Numbers come first** (smallest or largest first),
then the **words** in alphabetical order (the same way round), and the
rows whose cell is **empty stay at the bottom** both ways, in the order
they were - the empty rows at the end of a sheet never come to the top.
Equal values keep their order.

The formulas, the values left out with `#` and the colours of the paint
bucket move with their rows.  The **references of the formulas follow the
values they read**: `=A3*2` in a row that moves from 3 to 5 becomes
`=A5*2`, and a formula that reads a cell of another row goes on reading
the same value wherever that row went.  A range (`=SUM(A1:A10)`) is left
as it is - sorted inside, it still holds the same values.

A sort is **one step** that `Undo` takes back.  When the rows are in that
order already nothing changes, and the line under the sheet says so; it
says what was sorted otherwise (`Sorted the sheet by 'x' (increasing)`).
`Sort Ascending` and `Sort Descending` in the menu of a column heading sort
the whole sheet by that column the same way.

### Column names

Click a column heading to edit its name.  The name is used

* as the legend text of that curve, and
* for the first column, as the label of the X axis.

Renaming a column later also renames the legend entry and the X axis label
in the open diagrams **of that sheet** - the ones opened from it, or from a
sheet glued to it with `Plot with previous tab` - unless you gave them your
own text, which is never overwritten.  A diagram of another sheet is never
touched, even when that sheet happens to have a column of the same name
(two sheets easily both have a `Y4`).  When the first column is drawn as a curve of its own (a
histogram, or a single filled column against the row numbers), renaming it
renames that curve and its legend box as well.


## 2. The diagram window

### The page

A diagram is a **page**, like a slide: it has a size of its own - the
`Page width` and `Page height` of the settings - and it keeps that size
whatever happens to the window.  The window is only a view of the page:

* **Resizing the window never changes the diagram.**  The proportions, the
  lengths of the axes, the font sizes and everything else stay exactly as
  they are; only more or less of the desk around the page becomes visible.
* When the window is **larger** than the page, the page sits in the middle
  of the desk.
* When the window is **smaller**, scrollbars appear and the page can be
  moved about: with the **wheel** (`Shift`+wheel sideways), by dragging with
  the **middle button**, or with the scrollbars themselves.
* **Zooming** changes how large the page is drawn, not what is on it.
  There are three ways to it:
  * `Ctrl/Cmd` held while the **wheel** turns, which is also what two
    fingers sliding on a trackpad send - it zooms around the **pointer**,
    the point under it stays under it;
  * the **zoom slider** in the bottom right corner of the window, as in
    an office program: a grey line with **`-`** and **`+`** at
    its ends and a round knob on it.  Slide the knob to the **right** to
    zoom in, to the **left** to zoom out (or click on the line); its middle
    is the true size, 100%, where the knob stops for a moment, and its
    right end 600% (a page larger than A4 stops a little sooner).  It
    zooms around the **middle of the window**: the point of the page there
    stays there.  `-` and `+` zoom one step, and the number after them opens a little menu of the
    usual zooms, `Fit the window` and `True size`;
  * `Ctrl/Cmd`+`+` and `Ctrl/Cmd`+`-` from the keyboard, with `Ctrl/Cmd+0`
    for the true size of the page.

  The zoom starts at 15%, and is written both after the slider and in
  its message line.
* The zoom is a property of the **view**, so it changes nothing that is
  saved or exported: a picture, a copy on the clipboard and an exported
  matplotlib program are always of the page itself.

The size of the page is stored in the `.aplt` file together with the zoom,
so a graph opens looking exactly as it was left.

#### Zooming smoothly

The whole page is drawn again at every step of a zoom, and that drawing is
the slow part.  Three things keep it from stuttering:

* **Every push is worth a fraction of a notch.**  A mouse wheel clicks once
  and sends a big number; a trackpad sends a run of small pushes as the
  fingers slide.  Each push moves the zoom by its own small share, so two
  fingers glide instead of jumping.
* **The pushes are gathered up.**  They arrive far faster than a page can be
  drawn, so they are added together and the page is drawn **once**, at the
  value the fingers have reached by then - never at a value they have long
  passed.  The wait before that drawing grows with what the last one really
  cost, so a heavy diagram keeps answering the fingers.
* **One drawing, not three.**  Resizing the canvas used to make matplotlib
  repaint the diagram two or three times for a single push; now the asking
  is held back and one drawing is made at the end.

These constants at the top of `aplot.py` set the feel of it:

| Constant | What it sets |
| --- | --- |
| `ZOOM_STEP` (1.035) | how much **one notch** zooms.  Raise it for coarser, faster steps, lower it for finer ones. |
| `ZOOM_WHEEL_UNIT` (4.0) | what counts as **one notch** when the system sends small numbers instead of the 120 a mouse wheel clicks (macOS does this for both the wheel and the trackpad).  **Raise it if the zoom runs away under two fingers**, lower it if it is too slow to answer. |
| `ZOOM_MAX_NOTCHES` (2.0) | the most a **single** push may zoom, so one flick cannot jump across the whole range. |
| `ZOOM_SETTLE_MS` (15) and `ZOOM_SETTLE_MAX_MS` (120) | the shortest and the longest wait before the gathered pushes are drawn. |
| `ZOOM_MAX_PIXELS` (40 million) | the largest the page is ever drawn.  However far you zoom in, the page stops here - enough for an A4 page at 600%, which already takes most of a second to draw; a larger page stops sooner.  It is why `Ctrl/Cmd`+`+` stops at a different place for a large page than for a small one. |
| `ZOOM_BUTTON_STEP` (1.25) | one press of `-` or `+` on the toolbar. |
| `SCROLL_NOTCH` (0.05) | how far the desk **scrolls** for one notch of the wheel or one push of a trackpad: a twentieth of what the window shows - half of the tenth it moved before.  A fast spin counts for up to two notches. |
| `ZOOM_PRESETS` | the percentages the zoom button's menu offers. |

**Why there is no pinch gesture.**  macOS sends a pinch to **Cocoa**, and
Tk never sees it.  It can be picked up from Cocoa with `pyobjc`, and an
earlier version of this program did exactly that - but the gesture then
calls back into Python from inside Tk's own event loop, where Python has
let go of the interpreter lock, and the program dies on the spot:

    Fatal Python error: PyEval_RestoreThread: the function must be called
    with the GIL held ... the GIL is released

There is no way to make that safe while Tk runs the loop, so APlot does not
listen for the gesture at all.  What a trackpad *does* send to Tk is the
wheel: **two fingers sliding with `Ctrl`/`Cmd` held zoom exactly as a pinch
would**, and the `-` and `+` of the toolbar are always there.

**A new diagram starts at a set place on the page**, the one the `Frame`
tab of the settings holds (`left`, `bottom`, `x_length`, `y_length` as
fractions of the page) - and `Default layout` in `Frame and origin` puts
that place back.  It is deliberately modest, so that there is room to work
around the graph; `Resize graph > Fit to page` is the one command that
blows the whole diagram up to fill the page.  A size and origin of your
own, typed in `Frame and origin` or set in the settings, is used as it
stands.

### Clicking

Every text, label, axis and object reacts to the mouse, and all of them
follow the same rule:

> **One click selects, a second click opens the properties.**

A selected object can be moved with the pointer or with the arrow keys,
copied, pasted and deleted, so a whole diagram can be arranged without
opening a single dialog.  What is selected is always visible:

* a **text** - the title, an axis label, a legend box or a text box - is
  covered with a light **blue veil** in a blue frame,
* a **drawing** or an **arrow** shows its **control points** instead,
* clicking an empty part of the diagram deselects everything, and
  dragging there chooses several objects at once (see `Choosing several
  objects at once`).

The single exception is a **curve**: it is never selected, because there is
nothing to move or copy on it by itself.  A curve is opened by clicking it
**twice**; one click takes hold of the whole graph and carries it to
another place (see `Moving the whole graph`).

| Action | Result |
| --- | --- |
| Drag a curve, an axis line or the numbers of an axis | **Moves the whole graph** to another place in the window (see `Moving the whole graph`). |
| Drag on the empty background | Draws a **rectangle**: every legend box, text box, title, axis label, drawing and arrow it touches is chosen, and they then move together (see `Choosing several objects at once`).  `Shift` adds to what is already chosen. |
| Click a curve twice | Curve properties: line and marker settings separately.  One click does not open it - it grabs the graph. |
| Click twice on the **sample** of a legend box (the little line, marker or patch in front of its text) | The curve properties of that curve, the same window as clicking the curve itself twice. |
| Click twice on the **text** of a legend box | The legend editor of that entry (its text, size, colour and frame).  Only the text opens it. |
| Click the title, an axis label, a legend box, a text box, a drawing or an arrow | Selects it (a text turns blue, a drawing shows control points). |
| Click the selected object again | Its property window: text, font, colours, distances - whatever belongs to that object. |
| Drag any selected-able object | Moves it (the title, the axis labels, the legend boxes, text boxes, drawings and arrows all move freely). |
| Drag a control point | Resizes a drawing, moves the tip or the tail of an arrow or of a line, or makes an axis longer or shorter.  On a **picture** the four **corner** points keep its proportions and the four **side** points squeeze or stretch it (see `Resizing with the control points`). |
| Drag the round control point above a drawing or a text box | Turns it around its centre (a text box around its own anchor); `Shift` keeps 15 degree steps.  A line has no such point: its two ends give the direction. |
| Arrow keys | Move the selected object by one pixel, with `Shift` by ten.  They also do so while one of the diagram's property windows is in front - after `Apply`, say - unless a field of that window (a number, a text, a list) has the keyboard and needs them itself. |
| Right click (`Ctrl`+click on a Mac) | The menu of that object: `Copy`, `Cut`, `Paste`, `Duplicate`, `Bring to front`, `Bring forward`, `Send backward`, `Send to back` (see `Which object is in front`).  On the **paper** the same menu ends with `Resize graph`.  It works while a property window is in front of the diagram as well: the diagram comes to the front and its menu opens a moment later. |
| Wheel / `Ctrl/Cmd`+wheel | Scrolls the page in the window / zooms the view around the pointer; the toolbar's `-`, zoom and `+` do the same (see `The page`). |
| `Ctrl/Cmd+C`, `Ctrl/Cmd+X`, `Ctrl/Cmd+V` | Copies or cuts out the selected text box, drawing, picture or arrow with all of its properties, and pastes another copy of it.  Of the two things that can be waiting - an object copied here and a picture on the clipboard of the system - `Ctrl/Cmd+V` takes the **newer** one. |
| `Ctrl/Cmd+D` | `Edit > Duplicate`: a second copy of the selected object at once, a little to the lower right, without touching the clipboard. |
| `Ctrl/Cmd+Z` | Takes the last change back; `Shift+Ctrl/Cmd+Z` does it again (see section 3). |
| Drop a picture file on the diagram | Lays that picture where it was dropped (see `Pictures in the diagram`). |
| `Delete` / `Backspace` | Removes the selected text box, drawing, picture or arrow. |
| Click an axis line (the frame) | Selects that axis: a control point appears on each of its two ends. |
| Drag the axis line itself | Moves the whole graph, the same as dragging a curve. |
| Drag one of those two points | Makes that axis longer or shorter - the other end stays where it is. |
| Click the selected axis line again | Frame and origin settings. |
| Click twice beside an axis (on the numbers or the label) | Axes properties, opened on the tab of that axis (the window also carries the title page and both Y axis pages). |
| Hold Shift while drawing or resizing an arrow or a line | Keeps it horizontal, vertical or at 45, 135, 225, 315 degrees. |
| Plot menu | The axes dialog (axes, frame and origin), the title/fonts dialog, copy, cut, paste and delete of the selected object, the four stacking commands, plus closing this diagram (it stays in the graph) and deleting it. |
| Toolbar | `Save` (the figure as an image), `Zoom` (to a rectangle), then the **T** button that adds a text box, the drawing tool, the arrow tool and the picture button.  The views and `Pan` are in the `Zoom` menu of a right click on the paper. |

The blue veil and the control points are only on the screen: they are left
out of the image that the save button of the toolbar writes.

The control points are small, slightly see-through squares (25 %
transparent), so the tip of an arrow or the corner of a picture shows
through the point that moves it.  Near the top of `aplot.py`,
`TRANSPARENT_HANDLES = False` makes them solid white squares instead, and
`HANDLE_ALPHA` beside it is how much of a see-through point shows (0.75).
They keep **the same size on the screen at every zoom**: at 200 % they are
no larger than at 100 %, while the diagram under them is twice as large -
which is the comfortable way to place a tip exactly.  A point grabbed a
little off its centre does not jump onto the pointer: it keeps that small
distance and moves exactly as far as the mouse does.

**Dragging is fast at any zoom.**  When a drag begins, the page is drawn
once without the object that moves; every step of the drag then paints
only that object (with its control points) over the still page and sends
just the few pixels that changed to the screen.  When the mouse is let
go, the whole page is drawn again as it really is.  During the drag the
moving object is shown on top of everything; its real place in the stack
(see below) is back as soon as it is dropped.  Moving the whole graph and
pulling an axis end still draw the whole page at each step, since they
change all of it.  `FAST_DRAGS = False` near the top of `aplot.py` goes
back to drawing the whole page at every step.

**Large pictures** - a scan or a photograph of 300 dpi has millions of
pixels - are kept whole in the graph and in its file, but they are not
shrunk from all those pixels at each drawing: a few smaller copies, each
half as large as the one before, are made once, and the smallest one that
still has at least as many pixels as the picture's box on the screen is
drawn.  An exported picture, a copied figure or the thumbnail asks for as
many pixels as it needs, and gets a larger copy or the whole picture.

### Which object is in front

Everything drawn inside the plot area stands in one **stack**: the curves,
the drawings, the pictures, the arrows, the text boxes, **the three
axes and the title** together.  The title starts at the very back, so
anything laid over it covers it; `Bring to front` lifts it out again.  What is higher in the stack is painted over what is
lower, and every one of them can be moved up and down in it - so a picture
can be pushed **behind** the curves as a background, one curve can be
brought out **in front of** another one, and a drawing can be laid over the
frame or sent back under it.

* A **right click** on any of them (`Ctrl`+click on a Mac, or the right
  button of the mouse) opens a small menu.  Its first line names what was
  found under the pointer - `Curve`, `Drawing`, `Picture`, `Arrow`,
  `Text box`, `Title`, `Bottom X axis` and the other axis names, or `The
  paper of the diagram` when the pointer was on the empty paper.
* Four commands move it: **Bring to front** and **Send to back** take it
  the whole way in one click, while **Bring forward** and **Send backward**
  lift it past the next object that **overlaps** it on the page - and past
  the curves, axes and objects before that one which it does not touch, so
  every click shows.  With nothing overlapping in that direction it goes
  the whole way.  Clicking the same line again and again walks it through
  the objects it covers, and the toolbar says at every step what it has
  just passed.  All four are in the **Plot** menu as well, for
  whatever is selected, and the first two are buttons of the toolbar
  (after `Picture`).  An axis label moves with its axis.
* **Copy** and **Cut** put a text box, a drawing, a picture or an arrow
  aside - `Cut` takes it out of the diagram as well.  A **curve** belongs
  to the spreadsheet, so those two lines are greyed out over a curve; it
  can still be moved in the stack.
* **Paste** lays the copied object - or a picture waiting on the clipboard
  of the system - exactly **where the right button was pressed**, on top of
  everything.  This is what the empty paper is for: right click anywhere in
  the diagram and paste.
* What the pointer finds is what is **in front** at that point, so after a
  curve has been moved over a drawing the same click reaches the curve.
* A newly drawn object always appears in front of everything, and so does
  a **curve drawn for the first time** - a fitted curve above all, which
  lands on top of the measurements it was fitted to and is never crossed by
  their markers or error bars.  The whole order is written into the `.aplt`
  file and into the exported matplotlib program.
* **Every object has a place of its own.**  Two objects at the same height
  are painted in whatever order matplotlib happens to hold them, which is
  no order at all to a reader and none the user can change; and since the
  parts of a curve are drawn a little above its own line, a tie can let one
  curve's error bars cross another curve, which makes a line look dashed
  where it passes them.  A graph written before this was so opens with its
  stack spread out again - nothing that can be seen changes - and
  `Bring to front` on an object that is tied with its neighbours breaks the
  tie instead of reporting that there is nothing to do.
* The stack reaches **across both Y scales**.  Matplotlib draws one set of
  axes completely before the other, so a drawing could otherwise never
  stand over a curve of the **right hand** scale, whatever its place in the
  stack said.  APlot therefore lays the two axes themselves in the order
  the stack asks for and hands every drawn object to the one it has to be
  on - all of it by itself, so an ellipse really does come out in front of
  a curve of the right scale, and that curve really does go behind it.
* A curve is more than one drawn thing - its line, the **filled area**
  under it, its error bars, its bars.  They keep their own order among
  themselves but move as **one** object, so something pushed behind a
  filled curve disappears under the filling completely, not only under the
  line.
* **An axis is one object too**, and all of it moves together: its line on
  the plot area, its **tick marks, its numbers and its label** - and the
  **grid lines** of that axis, which matplotlib draws with it.  Each of the
  three axes has a height of its own, and all three stand **in front of
  the diagram** to begin with, which is where the frame has always been
  drawn.  Two things follow from that:
  * the numbers and the tick marks are no longer stuck **behind**
    everything: a drawing laid over the axis hides them only if it is
    brought in front of that axis on purpose;
  * a **grid** now stands in front of the curves with its axis.  One
    `Send to back` on that axis puts the grid (and its numbers) under the
    curves again, which is the classic look.
  Right click the axis **line** to reach its menu, and the height is kept
  in the `.aplt` file and written into the exported matplotlib program.
* Something newly drawn is placed in front of the other **objects** but
  still **behind the axes**, so adding a drawing never hides the frame by
  itself.

### Drawing rectangles, triangles, circles, ellipses, stars and lines

The button next to **T** is the drawing tool.  Its icon shows the shape
that will be drawn, with a small arrow in its lower right corner:

* clicking the **icon** starts drawing with the shape that is shown (a
  rectangle at the first start, later whatever was used last),
* clicking the **arrow** opens the list `Rectangle`, `Triangle`, `Circle`,
  `Ellipse`, `4-pointed star`, `5-pointed star`, `6-pointed star`, `Line`,
  each line with a little picture of its shape; after choosing one the tool
  is armed with it and the icon changes to that shape.

A **star** stands with one point straight up and is stretched to fill the
box it is drawn in, so its points touch the control points of the box:
dragging a side makes it wider or taller, a corner with `Shift` keeps its
proportions, and like the other areas it has a fill, a line and a
rotation in its properties.

While the tool is armed the button stays pressed and the pointer becomes a
cross.  Press in the diagram and drag: the object is drawn between the
press and the release point with the default line and fill.  A plain click
without dragging gives an object of a comfortable default size.  `Esc` or
clicking the icon again cancels.

An object that was drawn behaves like the other decorations:

* it is **selected** by one click, and eight small square **control
  points** appear on its corners and on the middle of its sides; dragging
  one of them **resizes** the object (the pointer becomes a resize cross),
* dragging the object itself **moves** it, and so do the arrow keys,
* a **second click** opens its **properties**, where the name of the `Line`
  and of the `Fill` section is its own **check button**: switched off, that
  part of the object is simply not drawn (so the style lists have no "None"
  entry, and the settings are remembered while a section is off).  The
  sections hold the line style (solid, dashed, dash-dot, dotted), the line
  thickness and colour, the fill colour with an opacity, the rotation, and
  a `Delete` button,
* clicking an empty part of the diagram deselects it,
* a circle keeps its round shape: its height follows its width and the
  proportions of the plot area,
* a **line** is drawn between the two points of the drag and is clicked on
  the stroke itself, not anywhere in its bounding box.  It behaves like an
  arrow: it has **two control points**, one on each end, dragging either of
  them changes the length and the direction, and holding **Shift** while
  drawing it or while dragging an end keeps it at 45 degree steps (exactly
  horizontal, vertical or diagonal).  It has no fill and no rotation of its
  own, so its property window has only the `Line` section,
* it can be **turned** to any angle: see below.

The positions and sizes are kept in the coordinates of the plot area, so
the objects follow the graph wherever it is moved or resized on the page,
and they are stored in `.aplt` files.  The starting line and fill of new objects come
from the `Drawings` tab of the settings.

### The second Y axis and the top X axis

The `y_R` and `x_T` check buttons of the spreadsheet (see `Which columns are
plotted, and against which axis`) give the diagram two more axes:

* the **right hand Y axis** is a scale of its own.  It appears as soon as a
  curve is drawn against it and goes away again when the last such curve is
  unticked.  It has its own range, its own numbers, its own label and its
  own automatic scaling, so a curve of a few tenths and one of tens of
  thousands can share a diagram and both be readable.
* the **top X axis** is the same X scale drawn above the plot area instead
  of below it: the numbers and the axis label move up together, and with
  `No frame` the line above the plot area is the one that is drawn while
  the one below it stays away.  With `x_B` and `x_T` **both** ticked the
  scale is drawn on both sides - tick marks and numbers below and above,
  the label below - and `No frame` draws both lines; a double click above
  or below the plot area opens the `X axis` page.
* the same holds for the **left Y scale**: with `y_L` and `y_R` **both**
  ticked on a Y column, the left scale is drawn on the left and on the
  right - numbers and tick marks on both sides, the label on the left -
  `No frame` draws both lines, and a double click on the right numbers
  opens the `Left Y axis` page.  A curve on the right scale (`y_R` alone)
  keeps the right side for that scale.

Everything else works exactly as on the two original axes:

* `Axes properties` always carries a **`Right Y axis`** page beside
  `X axis` and `Left Y axis` - range, step, minor ticks, label, fonts,
  colours, direction, scale and distances, all of it separately from the
  left axis.  While no curve is drawn there its `Direction` box reads
  `No right Y axis`; choosing `Standard` brings the axis out with a free
  0 ... 1 scale.  Its grid is left to the main axes, so no line is drawn
  twice.
* a **double click** next to the right hand numbers opens that page, just
  as a double click under the X numbers opens the `X axis` page; with `x_T`
  the X region is above the plot area instead of below it.
* the **right axis label** is a text like any other: one click selects it
  (blue veil), a slow second click rewrites it in place, a double click
  opens its dialog, and the arrow keys move it.
* a **filled area** under a curve on the right is filled on the right hand
  scale, and `Fill down to the bottom of the axes` means the bottom of that
  scale.
* both new lines are **resized by the pointer** exactly like the two
  original ones: click the line, drag one of its two ends (see `Resizing
  the axes with the pointer`).
* the whole arrangement - which side the X axis is on and which curve
  belongs to which Y axis - is stored in `.aplt` files.  Files written by
  an older version load with everything on the bottom and the left, as
  before.

### Resizing the axes with the pointer

The plot area does not have to be sized in a dialog: **click any axis
line** and a small square control point appears on each of its two ends.
All four sides work, each with the points on its own line:

| Clicked line | Its two points | Dragging them |
| --- | --- | --- |
| bottom X axis | the lower two corners | the width |
| top X axis | the upper two corners | the width |
| left Y axis | the left two corners | the height |
| right Y axis | the right two corners | the height |

* The **horizontal** lines carry the width of the diagram: dragging the
  right point makes it wider or narrower and leaves the origin where it is,
  dragging the left one moves the origin and keeps the right end in place.
  The **vertical** lines work the same way upwards, with the height.
* So a diagram drawn against the **top X axis** and the **right Y axis** is
  sized exactly like any other one - by the two lines that are actually
  there.
* Only a line that is really **drawn** can be clicked, and a line that
  disappears (because the X axis moved to the other side, or the last curve
  of one Y axis was unticked) drops out of the selection by itself.
* Dragging an axis **line** (anywhere but its two ends) moves the whole
  graph - see `Moving the whole graph` just below.
* The arrow keys move the **whole plot area** while an axis is selected
  (`Shift`: ten pixels), keeping its size.
* Everything in the diagram - the curves, the legend boxes, the text
  boxes, the drawings and the arrows - keeps its place inside the plot
  area and follows it.
* **While an end is pulled, its length is written beside it**: a small
  label next to the control point that moves gives the length of the axis
  in centimetres, in inches and in per cent of the page (`7.97 cm · 3.14 in
  · 26.8 %`), and the message line of the toolbar says it in full.  These
  are the units of `Frame and origin`, so the same size can be typed into
  another diagram exactly.  The label is gone when the button is let go -
  it is never part of the picture - and the message stays a moment.
* **Double clicking** an axis line opens `Frame and origin`, where the same
  numbers can be typed in fractions, centimetres or inches; the dialog
  always shows what the pointer has made.
* The size is kept in fractions of the **page**, so it is the same
  whatever the window does and at any zoom, and it is stored in `.aplt`
  files.

### Moving the whole graph

The plot area does not have to stay where the program put it.  **Grab a
part of the graph itself and drag**, and the whole graph travels with the
pointer:

* any **curve** - grabbing a line no longer opens its properties, it takes
  hold of the graph (the properties are two clicks away now),
* any **axis line** of the frame - the same line whose two ends resize the
  axis, so its middle moves the graph and its ends stretch it - and the
  other lines of a closed frame,
* the **numbers** of an axis.

The **empty background** - the paper around the graph and the empty inside
of the plot area - does not move the graph: dragging there draws a
rectangle that chooses objects (see `Choosing several objects at once`).

Only the two distances of the origin change.  The length of both axes, the
ranges, the ticks and everything drawn inside - the curves, the legend
boxes, the text boxes, the drawings, the pictures and the arrows - stay as
they are and travel along.  The pointer turns into a four way arrow over
everything that can carry the graph, and the graph is kept inside the
**page**, so it cannot be pushed off it.

The whole drag is **one step**: `Edit > Undo` (`Ctrl/Cmd+Z`) puts the graph
back where it was.  So is every drag of a title, an axis label or a text
box, and every change made in a property window of the diagram (`Curve
properties`, a text, a label, a legend box, a drawing, an arrow); changes
made one right after the other in the same window - the keys of a number
being typed - are one step together.  The arrow keys still move it by single pixels while an
axis is selected, and `Frame and origin` still takes the same two distances
as numbers.

While `Zoom to the selected region` waits for its rectangle, or `Pan` is
switched on (both in the `Zoom` menu of a right click on the paper), the
canvas belongs to that tool, and dragging does what the tool says instead;
`Esc` switches it off.

### Resizing the graph on the page

**Right click the paper** - anywhere that is not an object - and the menu
has a **`Zoom`** menu for the ranges the axes show:

| Item | What it does |
| --- | --- |
| `Zoom to the selected region` | Drag a rectangle over the part to look at.  It is good for **one** rectangle: the zoom goes off when the button is let go (a click that drew no rectangle ends it too), or after 30 seconds without a rectangle, or with `Esc` - so a later click never zooms by surprise.  The rectangle may start on a curve or a drawing: while the zoom waits, a press neither grabs nor moves anything. |
| `Pan (drag the curves)` | Dragging moves the curves inside the axes (on while ticked). |
| `Previous view`, `Next view` | Back to the ranges before the last zoom or pan, and on again. |
| `Original view` | The ranges the diagram had before the first zoom or pan. |

It also has `Resize graph`:

| Item | What it does |
| --- | --- |
| `Smaller` | Takes **ten per cent** off the length of both axes. |
| `Larger` | Puts **ten per cent** on. |
| `Fit to page` | The diagram is made **as large as the page allows**: the whole of it - the plot area *and* the numbers, the axis labels, the title and the legend boxes - is grown and centred until only a narrow strip of white is left around it (half a centimetre, `PAGE_FIT_MARGIN`). |

`Fit to page` measures the **whole drawing**, not the plot area alone:
the numbers, the axis labels, the title, the legend boxes and every text
box, drawing or arrow count, exactly as they do when a picture is
exported.  The two directions are fitted separately, so the same narrow
strip of white is left on all four sides, and the diagram is put in the
middle of the page.  Asking for it twice does nothing the second time -
the program says `The graph already fills the page` - and on a small page
a long title may keep a millimetre or two of the strip for itself, because
a font size is a whole number of points and cannot shrink any further.

`Smaller` and `Larger` keep the **middle** of the graph where it is, so it
grows and shrinks in place, and the graph is kept inside the page.
Everything drawn in the plot area - the curves, the legend boxes, the text
boxes, the drawings, the pictures and the arrows - keeps its place inside it
and follows.  Each choice is **one step** of `Edit > Undo`.

This changes the **graph on the page**, not the page and not the window:
`Resize graph` makes the drawing itself bigger or smaller, the zoom only
changes how large the page is shown, and the size of the page is set by
`Page width` and `Page height` in the settings.

#### The whole look is scaled with the graph

`Resize graph` does not only move the four sides of the plot area: it
scales the **whole drawing**, the way a picture is scaled.  Every size
that is a length or a font on the paper is multiplied by the same factor
as the axes, so a graph whose axes are **twice as long** is drawn with

* a title, axis labels, numbers and legend texts of **twice the font
  size** (12 pt becomes 24 pt),
* curves **twice as thick** and markers twice as large (a line width of
  1.5 becomes 3.0), with their edges to match,
* **tick marks twice as long** - major and minor - and a frame and grid
  lines twice as thick,
* the numbers, the axis labels and the title standing **twice as far**
  from the axes (`Number offset`, `Label offset` and `Title distance`),
* the drawings, the arrows and the text boxes carrying twice as thick
  lines, twice as large arrow heads and twice as large a font.

Nothing else changes: the data, the ranges, the number of ticks, the
colours and the **places** of everything in the plot area stay exactly as
they are.  A place is kept as a fraction of the plot area, so it follows
the plot area by itself and a text box that stood in the top right corner
stands there afterwards too.  Font sizes are whole points, so they are
rounded to the nearest point (and never fall below one).

`Fit to page` scales the sizes in the same way, by however much it had to
grow the axes, so the diagram that fills the page is the same picture, only
larger.  When the two axes did not change by the same amount - `Fit to
page` fits the two directions on their own, and one of them can reach the
edge of the page first - the factor the fonts and the lines follow is the
average of the two, the square root of their product.

**Only this menu does it.**  Dragging the end of an axis, typing an axis
length into `Frame and origin`, moving the graph about, resizing the
window and zooming the view all leave the fonts and the line widths
exactly where the user set them.  And every `Resize graph` choice is a
single step of `Edit > Undo`, sizes included.

### Which frame lines are drawn

`Frame and origin` offers four frame styles.  `Full frame` and the two
`Frame with ticks` styles always draw **all four** lines, as before.
`No frame (X and Y only)` draws exactly the axes that are **in use**:

| In use | `No frame` draws |
| --- | --- |
| `x_B` + `y_L` | the bottom and the left line (the classical pair) |
| `x_T` + `y_R` | the top and the right line - and nothing else |
| `x_B` + `y_R` | the bottom and the right line; the left and the top stay away |
| `x_B` + `y_L` + `y_R` | the bottom line and **both** vertical lines |
| `x_B` + `x_T` + `y_L` | **both** horizontal lines and the left one |
| `x_B` + `y_L` and `y_R` on one column | the bottom line and **both** vertical lines, the left scale on both |

An axis that carries no curve is not only left without a frame line: its
**numbers, tick marks and label disappear** as well, so a diagram whose
every curve is on the right hand scale has no empty left axis standing
next to it.

**`No X axis` (and `No left / right Y axis`) in the `Direction` box now
takes the line away too.**  Switching an axis off leaves *nothing* of it:
no line, no tick marks, no numbers, no label.  `Standard` and `Reverse`
always draw at least the **line**, even with the
`Tick range, labels and fonts` section switched off, and the numbers, the
ticks and the label come with it as their own switches say.  A **closed**
frame style (`Full frame`, `Frame with ticks`) is a frame around the plot
area rather than an axis, so it keeps all four of its sides whatever the
`Direction` box says.  The Y **grid** follows the Y axis whose numbers are shown, so
it is drawn once, on the scale it belongs to.

### Turning the drawings and the text boxes

A selected drawing shows one more control point: a **round** one on a short
line above it.  Dragging that point turns the object around its centre, and
holding **Shift** while dragging keeps the angle in 15 degree steps.  A
selected text box has the same round point above it and turns around its
own anchor, so it stays where it was put.

The exact angle is in the property window of the object as
`Rotation > Angle [deg]`, with an `Upright` button that puts it back to
zero.  Angles are counted counter-clockwise and any value is accepted;
negative angles and angles above 360 are wrapped.

The rotation is measured on the **screen**, so an object keeps its shape
and its size whatever the proportions of the plot area: a rectangle stays a
rectangle with square corners, a circle stays round, and a text stays
readable.  Everything else keeps working on a turned object:

* the eight square control points turn with it, and dragging one of them
  keeps the opposite corner exactly where it is (a line has two control
  points instead, one on each end),
* the pointer finds the object where it is really drawn, so a turned
  rectangle is not clicked by the empty corner beside it,
* moving with the pointer or with the arrow keys, copying, pasting and
  deleting leave the angle alone - a copy is turned like its original,
* the angle is stored in `.aplt` files (older files simply open upright).

### Arrows

The third button of the group is the arrow tool.  Its icon is an arrow head
pointing to the right - the head that will be drawn - with the same small
arrow in its lower right corner:

* clicking the **icon** arms the tool with the head that is shown (a
  triangle head at the first start, later whatever was used last),
* clicking the **arrow** in the corner opens the list `Triangle head`,
  `Chevron head`, `Concave head`, `Convex head`, each with a little arrow
  wearing that very head beside its name; the icon changes to the chosen
  one.  Under them, **`Both ends`** can be ticked: the new arrows then get
  the same head at the tail too (the icon shows a head at each end).  The
  choice is kept, like the head, until it is unticked.

Press in the diagram at the **tail** of the arrow and drag: the arrow
follows the pointer, so its length and its direction are drawn immediately,
and it is finished by releasing the button at the **tip**.  A plain click
without dragging gives a short horizontal arrow.  `Esc` or clicking the
icon again cancels.

Holding **Shift** while the arrow is drawn - or later while its tip or tail
is dragged - snaps it to the nearest 45 degrees, so it becomes exactly
horizontal, exactly vertical or an exact diagonal (45, 135, 225, 315
degrees).  The angle is measured on the screen, so the arrow really looks
that way whatever the proportions of the plot area.  The end that is not
dragged stays where it is.

An arrow behaves like the drawn objects:

* it is **selected** by one click, and two **control points** appear, one on
  the tip and one on the tail; dragging either of them changes the length,
  the direction and the position of that end,
* dragging the shaft or the head **moves** the whole arrow (the arrow keys
  move it by one pixel, with `Shift` by ten),
* a **second click** opens its **properties**: the arrow head
  (`Triangle`, `Chevron`, `Concave`, `Convex`), the head size in pixels,
  **`Heads at`** (`Tip only` or `Both ends` - an arrow already drawn is
  turned into a double arrow here, and back), the line style, the line
  thickness, the colour and a `Delete` button.  The two heads of a double
  arrow have the same shape and size; on a very short arrow each takes at
  most half of its length,
* clicking an empty part of the diagram deselects it.

The tip and the tail are kept in the coordinates of the plot area, so the
arrows follow the graph wherever it is moved or resized on the page, while
the head keeps its size in points.  They are stored in `.aplt` files (a file of an older
APlot opens with one head per arrow), and the head, the ends, the size,
line and colour of new arrows come from the `Arrows` tab of the settings.

### Pictures in the diagram

A picture - a logo, a photograph of the sample, a sketch, a screenshot -
can be laid on a diagram in three ways:

* **Paste it.**  Copy a picture anywhere (a browser, a photo program, the
  Finder) and press `Ctrl/Cmd+V` in the diagram window.  If the clipboard
  holds a picture it is laid in the middle of the plot area; when it holds
  no picture, the same keys paste the object that was copied inside the
  program, exactly as before.
* **Drop it.**  Drag a picture file from the Finder (or from any file
  manager) onto the diagram: it is laid **where it was dropped**, and
  several files at once become several pictures, one beside the other.  A
  file that is not a picture is quietly ignored.
* **Choose it.**  The **picture button** of the toolbar - the little framed
  landscape beside the arrow tool - and `Plot > Insert picture...` open a
  file dialog.

A picture is one of the **drawn objects**, so everything that is true of a
drawing is true of it:

* one click **selects** it and shows its eight control points, a second
  click opens its **properties**,
* dragging it **moves** it, dragging a control point **resizes** it, and
  the arrow keys move it by one pixel (with `Shift` by ten),
* `Ctrl/Cmd+C` copies it and `Delete` removes it.

It is laid at its **own proportions** to begin with, taking about a third
of the width of the plot area, and `Its own proportions` in its properties
undoes a squeeze at any time, keeping the width.  A picture is never
rotated, so it has no round handle above it.

#### Resizing with the control points

The eight control points of a selected object do two different things, and
which is which is the same everywhere in the program:

* the four points at the **corners** resize the object **diagonally**, and
* the four points in the **middle of the sides** move that one side only,
  so they squeeze the object or stretch it.

For a **picture** the corners also **keep its proportions**.  A photograph
pulled by a corner therefore stays the photograph it was - never a little
taller or a little wider than it should be - however far the corner is
dragged, and in whatever direction: the object follows the longer of the
two directions the pointer went, and the corner opposite the one being
dragged stays exactly where it is.  The side points are left free on
purpose: they are the way to compress or elongate a picture deliberately.

Holding **Shift** while dragging a corner **turns the rule around**.  On a
picture `Shift` lets the corner resize it freely, and on the drawings -
rectangles, ellipses, triangles and the rest, whose corners resize freely
by default - `Shift` makes the corner keep the proportions the object has
at that moment.  So a circle is kept a circle by holding `Shift`, and a
logo is squashed on purpose in the same way.

The proportions are measured **on the screen**, not in the coordinates of
the axes, so a picture stays undistorted whatever the shape of the plot
area, and it stays undistorted after the graph itself has been made
smaller or larger.

Its **properties** are short: `Frame` draws a line around it (style,
thickness, colour - switched off to begin with) and `Opacity (0-1)` lets
the diagram show through it, which is what a watermark needs.

The picture itself is **written into the `.aplt` file** and into the
**exported matplotlib program**, so a saved graph carries its pictures with
it and the exported program runs anywhere without the original files.  A
photograph larger than 1600 pixels is made smaller first, which keeps the
files a sensible size and is still sharper than any screen.

**Dropping needs one extra package.**  Tk itself cannot take a drop; the
`tkdnd` extension does it, and it comes with `tkinterdnd2`
(`python3 -m pip install tkinterdnd2`).  Without it everything else works as usual and
pictures arrive by pasting or through the button.

### Choosing several objects at once

Moving the legend boxes of five curves one by one is tedious, so several
objects can be taken together.  **Press on the empty background and drag**:
a dashed rectangle follows the pointer, and every object it **touches** -
it does not have to cover it whole - is marked with a light blue box at
once.  When the button is let go, those objects are chosen together:

* **drag any one of them** and all of them move by the same amount, so
  they keep their places relative to each other; the whole move is one
  step of `Undo`,
* the **arrow keys** move all of them (`Shift`: ten pixels),
* **`Delete`** removes the text boxes, drawings, pictures and arrows among
  them in one step; legend boxes and the axis texts cannot be deleted, so
  they simply stay chosen,
* **`Shift`** held while drawing the rectangle **adds** what it touches to
  the objects already chosen,
* a click on the empty background, `Esc`, or a click on any single object
  lets the group go.

Legend boxes, text boxes, the title and the axis labels, drawings,
pictures and arrows can be chosen this way.  The curves and the axes are
not: they belong to the graph, which is moved by grabbing it.  A rectangle
that touches only one object simply selects it, as a click would.  The
light blue boxes are never part of a saved picture, a copied figure or the
thumbnail of the file.

### Selecting, copying, moving and deleting the objects

One click selects; what is selected is shown by the **blue veil** on a text
(the title, an axis label, a legend box, a text box) or by the **control
points** of a drawing or an arrow.  Everything that is selected can then be
worked on from the keyboard:

| Keys | What happens |
| --- | --- |
| `Ctrl+C` / `Cmd+C` | The selected object goes to the clipboard with every one of its properties - and with **nothing** selected, a picture of the whole diagram. |
| `Ctrl+V` / `Cmd+V` | Another copy appears a little to the lower right of the original and is selected; each further paste steps further, so a series of copies does not pile up. |
| Left / Right / Up / Down | Moves the selected object by one pixel. |
| `Shift` + an arrow key | Moves it by ten pixels. |
| `Delete` or `Backspace` | Removes it. |

The same commands are in the `Plot` menu as `Copy object`, `Paste object`
and `Delete object`.

A text that is selected can also be **rewritten on the spot** with a slow
second click - see `Writing a text in place` below.

The keys always belong to the window that was clicked last, so after a
property window has been used, **one click anywhere in the diagram** brings
them back - the click also keeps or changes the selection, so nothing is
lost.  The property window stays open while this happens.

Copying, pasting and deleting work on **text boxes, drawings and arrows**.
The title, the axis labels and the legend boxes belong to the diagram and
are not copied or deleted - but they are selected and moved with the arrow
keys just like everything else.

So a circle that has its final line style, thickness, line colour, fill and
opacity does not have to be built again: select it, `Ctrl/Cmd+C`, then
`Ctrl/Cmd+V` as many times as needed and move the copies where they belong
- with the pointer or with the arrow keys.  The same holds for arrows (head
type, head size, thickness, colour) and for text boxes (text, font, frame,
background).

The clipboard belongs to the program, not to one window, so an object can
be copied in one diagram and pasted into another one.  It is not the
clipboard of the operating system: `Ctrl/Cmd+C` in the diagram does not
disturb text that was copied elsewhere.

`Edit > Duplicate` (`Ctrl/Cmd+D`) is the short way of the same thing: one
key makes the copy, places it a little to the lower right and selects it,
and what was on the clipboard before stays there.

**Two things can be waiting, and the newer one wins.**  An object copied
here is kept inside the program; a picture lies on the clipboard of the
system - put there by `File > Copy figure to the clipboard`, or by any
other program.  `Ctrl/Cmd+V` always takes the one that was copied **last**:

* Between the two ways of copying inside the program the time of the copy
  decides, so copying the figure and then an object pastes the object, and
  the other way round pastes the picture.
* A picture copied in **another** program - a slide in PowerPoint or
  Keynote, a picture in a browser, a drawing in a photo editor - carries no
  time of its own.  For that one the clipboard itself is looked at: if it
  no longer holds what it held when this program last copied, then
  something newer is on it, and that is what is pasted, even when an object
  is still being kept here.  On macOS this is read from the counter the
  system keeps for it; elsewhere the picture is compared with the one that
  was there before.

So copying an ellipse here, then a picture in another program, and pressing
`Ctrl/Cmd+V` lays the **picture** into the diagram - and it goes on doing
so until something is copied here again, which puts the object back in
front.

### Scientific colour palettes and quick colour picker

APlot includes built-in publication-ready colour palettes alongside a fast
quick-swatch colour popover:

* **Built-in palettes**: *Default (Matplotlib)*, *Okabe-Ito (Colorblind-safe)*,
  *Nature (NPG)*, *Science (AAAS)*, *Paul Tol Bright*, *Paul Tol Muted*,
  *Viridis (Discrete)*, and *Grayscale (Print)*.
* **One-click recolouring**: **Right click on the background** of any diagram
  and choose **`Apply colour palette`** (or open **`Title and fonts`** and
  use the **Curve colour palette** selector + **`Apply to curves`**).  Every
  curve (lines, markers, bars, histograms, error bars, stairs, wireframes, and
  curve-following fills) updates together in one **`Undo`** step, and the
  chosen palette is saved with the `.aplt` file and carried by
  `Copy graph style`.
* **Default palette for new diagrams**: set **`Settings > Plot > Curve colour
  palette`**.
* **Quick-swatch popover**: clicking any colour swatch or **`Choose...`**
  button across property dialogs opens a compact popover showing the active
  palette's swatches, essential grayscale & publication colours, recently used
  colours, a direct `#RRGGBB` hex input, and a **`More...`** button for the
  native system colour chooser.

### Copying the style of a graph to another one

When many diagrams have to look alike, one of them is set up and its look
is carried over to the others.  **Right click on the background** of the
finished graph (anywhere no object is) and choose **`Copy graph style`**;
then right click on the background of another graph and choose **`Paste
graph style`**.  The other graph takes over:

* the page and its size, the frame and its line, the **lengths and the
  place of the axes**;
* every axis: its line, thickness, ticks, numbers, **range** (or the
  automatic range), scale, direction, grid, its **label** and the fonts;
* the **title**, the legend settings and the font of the diagram;
* the **curves, one by one in their order** - the first curve takes the
  style of the first curve of the copied graph, the second that of the
  second, and so on: the plot style, the line, the marker, the colours, the
  fill, the error bars, the bars, the colour scale and the font size,
  colour and place of the legend box.

What the other graph **shows stays its own**: its columns, the legend texts,
its text boxes, drawings, arrows and pictures, and every setting that names
a column (the Z column of a surface, the error column).  A curve it has
beyond the curves of the copied graph keeps its own style; the message line
says how many curves took the copied one.  `Paste graph style` is greyed
out until a style was copied, it can be pasted onto any number of graphs,
and `Undo` takes a paste back in one step.

### Scientific text formatting, Greek alphabet & symbol palette

A dedicated **second toolbar row** at the top of every diagram window — as
well as every text dialog (plot title, axis labels, colour bar labels,
legend boxes, and free text boxes) — provides instant scientific text
formatting and symbol insertion:

* **Diagram formatting row (Row 2)**: click any title, axis label, legend, or
  text box (or while editing text in place) and use **`B`** (Bold), **`I`**
  (Italic), **`U`** (Underline), the three **alignment buttons** (left,
  centre and right, drawn as lines of text, for multi-line titles and text
  boxes - the one in force is pressed in), **`Ω Symbols ▾`**, **`x²`**,
  **`x₂`**, and one-click quick symbols (`±`, `°`, `μ`, `λ`, `Δ`, `α`, `β`, `Ω`).  Clicking **`Ω Symbols ▾`**
  or a quick symbol while nothing is selected creates a new text box right on
  the diagram ready for typing.  To change the words of a text, **double
  click** it (or click it a second time, slowly, to write on the diagram
  itself - see `Writing a text in place`).

* **`Ω Symbols ▾` palette**: opens a tabbed symbol picker containing:
  * **Greek**: all 24 lowercase (`α`–`ω`) plus math variants (`ς ϑ ϕ ϖ ϱ ϵ`)
    and all 24 uppercase (`Α`–`Ω`) Greek letters.
  * **Alphabet**: full Latin uppercase (`A`–`Z`), lowercase (`a`–`z`), and
    scientific/accented letters (`Å`, `Ø`, `ø`, `ß`, `Æ`, accented vowels).
  * **Math**: arithmetic & relational operators (`±`, `×`, `·`, `≠`, `≈`,
    `≤`, `≥`), calculus & logic (`∞`, `∂`, `∇`, `∆`, `∑`, `∫`, `√`), and
    arrows & geometry (`→`, `↔`, `⇌`, `⊥`, `∥`, `∠`, `°`, `′`, `″`).
  * **Units & Scripts**: physical/typographic units (`℃`, `℉`, `Å`, `Ω`,
    `µ`, `‰`, `ℏ`, `ℓ`, `ℝ`, `ℂ`, `—`) plus one-click Unicode superscripts
    (`⁰`–`⁹`, `⁺`, `⁻`, `ⁿ`) and subscripts (`₀`–`₉`, `₊`, `₋`, `ₐ`, `ₓ`).
  * Hovering over any button shows its full Unicode name; clicking inserts
    at the cursor without closing the palette so multi-symbol expressions can
    be composed smoothly.
* **Superscript (`x²`) & Subscript (`x₂`)**: turn the selected characters
  into the **Unicode superscript / subscript characters** - `m2` → `m²`,
  `s-1` → `s⁻¹`, `vmax` → `vₘₐₓ` - the same kind of characters the symbol
  palette offers, so they are ordinary letters of the text that can be
  edited, styled and copied like any other.  Pressed again on such
  characters they become plain again.  Where Unicode (or the font of the
  diagram) has no such character - a space, a `q`, a Greek letter - the
  selection is wrapped in Matplotlib mathtext (`$^{...}$` / `$_{...}$`)
  instead; with nothing selected an empty pair is put in with the cursor
  inside the braces.
* **Bold, Italic & Multi-line Alignment**: toggle **Bold** and **Italic** on
  titles, axis labels, legend boxes, and free text boxes - the whole text, or
  only the part selected while writing it (`Cmd/Ctrl+B` / `Cmd/Ctrl+I`, see
  `Writing a text in place`); free text boxes
  provide a multi-line editor (`Enter` adds a line, `Cmd/Ctrl+Enter` applies)
  with **Left / Center / Right** multi-line alignment.  All styles are saved
  in `.aplt` files, copied by `Copy graph style`, and emitted in exported
  Matplotlib Python scripts.
* **Underline (`U`)**: underlines the whole selected title, axis label,
  legend box or text box - every line of it, turned with the text - and
  takes the line away again.  Matplotlib itself cannot underline, so APlot
  draws the line; it is in the pictures and PDFs exported from the window,
  and saved in `.aplt` files, but an exported Matplotlib Python script
  leaves it out.  Unlike `B` and `I` it is always the whole text, never a
  part of it.

### Precision diagram layout (Align, Distribute, Smart Snap, Lock & Group)

The first toolbar row of every diagram window (`Align ▾` and the padlock,
after the picture button) and the object right-click menu include
precision layout tools for publication-quality annotations and diagrams:

* **Align & Distribute (`Align ▾`)**: select two or more objects (drag a
  selection box on the background or **`Shift+click`** objects) and choose
  **Align Left / Center / Right / Top / Middle / Bottom**, or select three or
  more objects and choose **Distribute Horizontally / Vertically**.  With a
  single object selected, **Align** aligns it cleanly against the plot axes
  box.  Every alignment or distribution is undone in one **`Undo`** step.
* **Smart Snap Guides**: always on.  Dragging any
  shape, arrow, text box, legend, title, axis label, or multi-selection
  snaps within 6 pixels to the plot axes edges/centers and other objects'
  edges/centers, displaying crisp dashed magenta guide lines while dragging
  (automatically cleared on release and excluded from exported figures).
  Hold **`Cmd`** (macOS) or **`Ctrl`** while dragging to move an object
  freely, without snapping; let it go and snapping is back.
* **Object Locking (padlock button / `Cmd/Ctrl+L`)**: locks selected object(s)
  against accidental dragging, resizing, rotating, arrow-key nudging, or
  deletion (locked items display an amber dashed border in groups; the
  padlock of the first toolbar row is shut and pressed in).
  Unlock any object with `Cmd/Ctrl+L`, the padlock button, the
  right-click menu, or right-click paper → **`Unlock
  all objects`**.
* **Persistent Grouping (`Cmd/Ctrl+G` / `Shift+Cmd/Ctrl+G`)**: groups two or
  more selected objects persistently so clicking any member selects and moves
  the whole group together.  Locks and persistent groups are saved in `.aplt`
  files and support `Undo`/`Redo`.

### Writing a text in place

The title, both axis labels, the label of a colour bar, the legend boxes
and the text boxes can be rewritten **on the diagram itself**, without
opening any dialog.  It works
exactly like renaming a file in the Finder of macOS or in a file manager:

1. **click** the text once - it is selected and turns blue,
2. **click it a second time**, slowly - about half a second to one and a
   half seconds after the first click, clearly slower than a double click,
3. a small white box appears over the text with a **blinking blue cursor
   where the pointer was**, and the text can be edited there,
4. `Enter` starts a **new line**, as in any text field (the editor grows
   taller with it); `Esc`, `Cmd/Ctrl+Enter` or a click anywhere else
   **finishes** the writing and keeps what was written - `Undo` takes it
   back in one step.

| Click | What happens |
| --- | --- |
| one click | selects the text (blue veil) |
| a second click within 1.5 seconds | writes the text in place |
| a double click (two fast clicks) | opens the property window |

So nothing is lost: the property window - with the font size, the colour,
the distance, the frame and the background - is still one double click
away, and the fast way of fixing a typo or a unit is the slow second click.

The editor **grows with the text** while it is being written: it is
always as wide as what it holds plus one letter, centred on the text it
replaces, so a one-letter label such as `X` can be rewritten into a long
one with every letter in view.  It shrinks again when letters are taken
away, gets taller with a second line, and never grows wider than the
window.

The cursor is a vertical line in the colour of the selection, as thick as
the text is big, and it blinks - so it can be found at a glance even in a
large title.  It is drawn by the program itself and not by the operating
system, so it stays visible in a dark desktop theme as well.

Moving the text is not disturbed either: the editor waits for the button to
be **released** on the same spot, so pressing on a selected text and
**dragging** it moves it, exactly as before.

While the little editor is open the arrow keys, `Delete`, `Ctrl/Cmd+C` and
`Ctrl/Cmd+V` belong to the **text**, not to the selected object, so the
text is edited the way any text field is edited.  Only the text is changed; the font size, the
colour, the position, the distance from the axis, the frame and the
background all stay as they were.

Two texts are special, in the same way as in their dialogs:

* writing **nothing** into a text box deletes that box,
* writing **nothing** into a legend box hides that legend, exactly as an
  empty text does in the legend dialog,
* writing **nothing** into the label of a colour bar takes the label away;
  `Colour bar label` of the curve properties brings it back.

**A part of the text can be bold or italic**: select it in the editor (with
the mouse or `Shift+arrows`) and press `Cmd/Ctrl+B` or `Cmd/Ctrl+I`, or `B` /
`I` of the second toolbar row.  Only the selected part changes - **it is
shown bold or italic right in the editor**, just as it will be drawn - and
pressed again it is plain again; `B` and `I` light up when the selected
part is bold or italic.  Letters typed right after a bold word go on in
bold, as in a word processor; `Cmd/Ctrl+B` / `Cmd/Ctrl+I` with nothing
selected switch the style of what is typed next.  The second row's `B` and
`I` with nothing selected style the whole text, as before (as do the
`Bold` and `Italic` boxes of the property windows).

Matplotlib draws a text in a single font, so when the writing is finished
a styled part is stored in its mathtext - `$\mathbf{...}$` (bold),
`$\mathit{...}$` (italic), `$\mathbfit{...}$` (both) - which is also what an
exported matplotlib script holds:

    Electric $\mathbf{field\ strength}$ $\mathit{E}$ (V/m)

The editor never shows this markup, but **mathtext written by hand still
works**: whatever is typed between `$` signs - `$^{2}$`, `$\alpha$`, or a
`$\mathbf{...}$` of one's own - is kept exactly as written, and a hand-written
bold or italic part is shown in its font the next time.  A text that is
only opened and closed is kept exactly as it was.

The styled parts are drawn in the font of the diagram, not in the font of
the formulas, so they fit into the rest of the text; in a title that is
bold (or italic) as a whole, its formulas and exponents are bold (or
italic) as well.  The characters `" # ' \ ^ ~` keep their plain look.  The
text fields of the property windows (title, axis labels, legend boxes,
colour bar labels and text boxes) show bold and italic parts the same way
and take the same keys.  These fields grow with the lines written into
them (up to six), so a title or label of two lines is seen whole when its
window opens: `Enter` starts a new line there too, `Cmd/Ctrl+Enter`
applies and `Tab` moves to the next field.

Writing in place is a command like any other: `Undo` takes it back.  A
property window that is open at the same time shows the new text at once
(see `The property windows`).

Drawings and arrows hold no text, so a second click on them does nothing -
they are simply selected.

### Text boxes on the diagram

The **T** button on the right end of the toolbar, a little apart from the
save button, adds free text to the diagram:

1. press **T** - the button stays pressed and the pointer becomes a
   vertical line,
2. click in the diagram where the text should be - a text box appears there
   and its dialog opens,
3. type the text and press `OK`.

`Esc` or pressing **T** again cancels the placement without adding
anything.

A text box behaves like a legend box:

* **click** it to select it - it turns blue - and **drag** it with the
  pointer to move it (the pointer becomes a move cross over it), or move it
  with the arrow keys,
* **click it a second time, slowly** to rewrite the text right there (see
  `Writing a text in place`), or **double click** it to open its dialog:
  text, font size, font colour, and the `Surrounding box` section - the name
  of that section is a **check button**, so switching it off leaves the
  frame away, while its colour and the background (a colour, or fully
  transparent) stay inside it.  A new text box is **only its text**: the
  surrounding box is off and the background transparent, unless the
  `Text boxes` tab of the settings says otherwise,
* `Delete` in that dialog - or an empty text - removes the box,
* **turn** it with the round handle above it or with `Angle [deg]` in its
  dialog; it turns around its own anchor point, so it stays in place,
* the position is kept in the coordinates of the plot area, so the box
  follows the graph wherever it is moved or resized on the page,
* any number of text boxes can be added, and they are all stored in
  `.aplt` files.

The starting font, frame and background of new boxes come from the
`Text boxes` tab of the settings.

### Moving the title and the axis labels

The title and both axis labels can be dragged with the pointer, just like
the legend boxes: press on the text, move it, release it.  The pointer
becomes a move cross over them.  Pressing and releasing without moving is a
click, so it only selects the text (it turns blue); a slow second click
writes the text in place (see `Writing a text in place`) and a double click
opens its dialog.  A selected label also moves with the arrow keys, one
pixel at a time, or ten with `Shift` - handy for the last bit of fine
tuning.

The drag is stored as a shift **on top of** the automatic placement,
measured in **points of the page** - the unit the fonts are measured in -
however far the view happens to be zoomed when the text is moved.  So a
label moved inside the plot area stays exactly there at every zoom, in a
copied or exported picture at any resolution and in the thumbnail of the
file, just as a text box does.  (Files saved before this kept the shift in
pixels of the page; they are converted when opened.)  The distances of the
settings - `Label offset [px]`, `Number offset [px]`, the title distance -
are pixels of the page at 100 % zoom, so they stay the same on paper
whatever the zoom as well.  This has two further useful consequences:

* the text keeps following the diagram - it stays in place when the window
  is resized, when the axes are moved in `Frame and origin`, or when longer
  numbers appear next to the axis,
* the **distance** setting still works: it moves the text with respect to
  the axis, and the drag is added to that.

`Plot > Title and fonts... > Reset dragged texts` puts the title, both
labels and the label of a colour bar back to their automatic places.

### Legend boxes

Every curve has its **own** legend box, so they can be placed
independently.

* Click a box anywhere - on its frame or on its text - to select it: it is
  covered with the blue veil.  Then drag it to a new place with the
  pointer, or move it with the arrow keys (`Shift`: ten pixels).
* Click the selected box a second time, slowly, to rewrite its text on the
  diagram itself (see `Writing a text in place`).
* **Double click** it to open its own dialog: the text, the font size and
  the font colour, the **frame** around the box (its colour, or no frame at
  all) and the **background** (its colour, or fully transparent).  An empty
  text hides the box.
* The boxes keep their position when the data is updated, when the curve
  style changes and when a column is renamed, and they are stored in
  `.aplt` files.
* **Every box stays where it can be seen.**  The boxes APlot places
  itself are stacked from the chosen corner by their real size; when
  the next box would leave the plot area, a **new column** starts beside
  the first one, towards the middle.  Many curves (48, say) give several
  columns; when they do not fit side by side, the rows come closer
  together - never so close that the words touch - and only when even
  that is not enough do the last columns go on beyond the plot area,
  still on the page.
* A box **moved by hand** (dragged, pushed with the arrow keys, moved
  with a group) is yours: it stays where it was put - beside or above
  the plot area too - and the stack goes on past it instead of covering
  it.  The boxes nobody moved **close up** when curves are taken away
  (fewer columns ticked, then `Update`), and a new curve takes the next
  free place.
* A box that lies **wholly off the page** - where it could not be seen
  or reached - is taken back into the stack as soon as the diagram is
  opened or drawn again.  The `.aplt` file notes which boxes were moved
  by hand; in a file of an older APlot a box standing exactly on the old
  stack counts as never moved.
* `Plot > Title and fonts...` sets one font size for every box, the corner
  where new boxes start, and can stack all boxes again with
  `Reset positions`.

### The property windows

The dialogs (curve properties, axes properties, title and fonts, legend)
are ordinary windows:

* they open **next to** the diagram window, not on top of it (to the right
  if there is room on the screen for the whole window, otherwise to the
  left, and when there is room on neither side at the right edge of the
  screen), their top level with the top of the diagram,
* they appear **right at their place** - they are kept hidden until they
  are complete and placed, so they no longer flash up in the middle of
  the screen first,
* they always open **fully on the screen**: never out past its edge, and
  clear of the menu bar and the **Dock** of a Mac (or the panel of a Linux
  desktop).  A diagram window is never made larger than the screen leaves
  room for either - a file saved on a larger screen opens fitted to this
  one,
* the diagram can be **clicked in front of them** while they stay open, so
  a change can be looked at without a dialog covering the curves,
* clicking the same curve, axis or legend twice again brings its window
  back to the front,
* they stay open until they are closed, and several of them can be open at
  the same time.

If the old behaviour is preferred, `Property windows always on top` in the
`Windows` tab of the settings keeps them above the diagram again.

**The size of the text in the windows** is `Text size of the windows [%]`
in the same tab.  A Mac draws its text larger for the size of its screen
than Linux or Windows does - 13 points on a screen of 1512 x 982 points,
which is what a MacBook with a 3024 x 1964 Retina display offers - so
there it is **85 %** by default, the size macOS itself uses for small
controls; elsewhere it is 100 %.  Every window, the property windows
included, becomes that much smaller (or larger).  The change is applied as
soon as the settings are saved.

**An open window always says what the diagram says.**  The diagram and its
windows can be used side by side: a title or an axis label written on the
graph itself, a legend renamed there, a text box or a drawing turned by its
handle, `Resize graph`, a step of `Undo` or `Redo` - all of it appears at
once in every window that shows it (`Axes properties` with all its pages,
`Title and fonts`, `Curve properties`, the title, label, legend, text box,
drawing and arrow windows).  So `Apply` never puts an old text or an old
size back next to the one thing that was really changed: with `Axes
properties` open, write a new title on the graph, then change the number
of minor ticks and press `Apply` - the new title stays.

A field that has been **changed in the window and not applied yet** is the
user's own: the diagram does not write over it, and `Apply` (or, in the
windows that apply at once, the change itself) sends it to the diagram.
From then on the field follows the diagram again.

The `Font size (all)` and `Font colour (all)` of the legends in `Title and
fonts` reach every legend box when they are **set** there; applying the
window for anything else leaves a legend that was given a size or a colour
of its own in its curve window as it is.

### Curve properties

**Click a curve twice** to open it: line, bar, slice, filled area, the
staircase - anything drawn for that column.  A single click grabs the graph
and moves it (see `Moving the whole graph`), so the properties need the
second click, exactly like a text box or a drawing.

**One window for every curve.**  The very top of the window, `Curve`, lists
every curve of the diagram - by its legend text, with its column in
brackets where the two differ.  Choosing another one shows that curve in
the window: its own window opens in the same place, and the one before
closes.  So the curves of a diagram are set one after the other without
opening a window for each of them; the title of the window names the curve
it shows.

At the top of the dialog, a **Plot Style** dropdown selector allows switching the
representation of any individual curve between all 24 styles: **Line +
Symbol**, **Line**, **Scatter**, **Bar Chart**, **Stacked Bar Chart**,
**Grouped Bar Chart**, **Error Bar (Median, SD)**,
**Error Bar (Median, +error, -error)**,
**Error Bar (Median, upper, lower limits)**, **Histogram**, **Box Plot**,
**Violin Plot**, **Stairs**,
**2D Histogram**, **Colour Surface (pcolor)**, **Contour Lines**,
**Filled Contours**, **Tricontour Lines**, **Filled Tricontours**,
**Streamplot**, **3D Surface**, **3D Wireframe**, **3D Scatter** and
**Pie Chart**.  A single curve switched to an error
bar style by hand reads the column after it (or the two columns after it)
for its errors, and one switched to a surface or contour style reads the
column after it for its Z values (a streamplot the two after it, for U
and V).  The dialog shows exactly
the sections that style can use, and nothing else:

| Style | Sections |
| --- | --- |
| Line + Symbol | Legend, Line, Marker, Fill under the curve |
| Line | Legend, Line, Fill under the curve |
| Scatter | Legend, Marker, Fill under the curve |
| Bar Chart | Legend, Bar properties |
| Stacked Bar Chart | Legend, Bar properties |
| Grouped Bar Chart | Legend, Bar properties |
| Error Bar (Median, SD) | Legend, Marker, Line, Error bar properties |
| Error Bar (Median, +error, -error) | Legend, Marker, Line, Error bar properties |
| Error Bar (Median, upper, lower limits) | Legend, Marker, Line, Error bar properties |
| Histogram | Legend, Histogram properties |
| Box Plot | Legend, Box plot properties |
| Violin Plot | Legend, Violin plot properties |
| Stairs | Legend, Stairs properties |
| 2D Histogram | Legend, 2D histogram properties |
| Colour Surface (pcolor) | Legend, Colour scale (Z values), Colour surface properties |
| Contour Lines | Legend, Colour scale (Z values), Contour properties |
| Filled Contours | Legend, Colour scale (Z values), Contour properties |
| Tricontour Lines | Legend, Colour scale (Z values), Contour properties |
| Filled Tricontours | Legend, Colour scale (Z values), Contour properties |
| Streamplot | Legend, Colour scale (speed), Streamplot properties |
| 3D Surface | Legend, Colour scale (Z values), 3D surface properties |
| 3D Wireframe | Legend, Colour scale (Z values), 3D wireframe properties |
| 3D Scatter | Legend, Colour scale (Z values), 3D scatter properties |
| Pie Chart | Legend, Pie properties |

The dialog sections each have **their own check button as the title**: switched
off, that part of the curve is simply not drawn.  The settings that belong
together share a line, and the sections share their column widths so everything
lines up cleanly.  Whatever style is chosen, the **`Close` button stays at the
bottom** of the window, under the sections that come and go with the style.

Changing the style also gives the **axes** to whatever is drawn on them.  A
pie needs no axes, so switching a curve to `Pie Chart` takes the axis labels,
the numbers **and the axis lines** away and keeps the square the circle
needs; switching it back to any other style gives the labels, the numbers,
the frame (whatever style it had - two lines or a closed box) and the
automatic range straight back, so the curve appears again exactly where it
was.  The **values
of the curve are worked out again** at the same time, which matters for the
two styles that read the table differently: a histogram carries the counts of
its bins and a pie reads no X column at all, so a curve leaving either of
them is given its own points back.

* **Legend**: the `Text` of this curve's legend box, then its `Font size`
  with the `Colour` of the text next to it.  An empty text removes the box.
  A **pie** is the one exception: its box has one row per slice, so there is
  no single text to type and the `Text` field is switched off (see
  `Pie properties` below).
* **Line**: `Style` (solid, dashed, dash-dot, dotted), then `Width` with
  the `Colour` of the line next to it.
* **Marker**: `Hollow (no fill)` at the top of the section - an outlined
  marker has no fill colour at all - then `Style` (12 shapes), `Size` with
  `Fill colour` next to it, and `Edge width` with `Edge colour` next to it.
The **legend** of every kind of diagram shows what that diagram really
looks like in front of the text: a line with its marker for a curve, a
**coloured bar** for a bar chart and a histogram, a marker with an
**error bar** through it for an error bar plot, the **staircase** itself for
a stairs plot, one **slice** for a pie and a patch of the **colour scale**
for a 2D histogram, a colour surface and filled contours (a piece of line
for contour lines).  A diagram opened as a surface or as contours starts
**without** a legend box - its colour bar is its legend - and the box can be
switched on in `Curve properties` like any other.

* **Bar properties** (visible for Bar Charts, Stacked Bar Charts and
  Grouped Bar Charts):
  * `Width`: up to 1 a share of the step between the X values (0.8 leaves
    a fifth of it between the bars), above 1 a width in X-axis data units.
    A Grouped Bar Chart has `Group width` in its place: the width of the
    whole group, which every column of the group shares.
  * `Opacity (0-1)`: transparency of the bar fill (0.0 transparent, 1.0 opaque).
  * `Edge width`: thickness of the bar outline.
  * `Bar colour` and `Edge colour`: independently selectable colours for the
    bar body and border.
  * `Pattern`: a hatching over the colour - the same choice a filled area
    has, which is what makes bars tell each other apart in a black and
    white print.
  * *Tip:* Clicking any bar directly inside the diagram window opens this dialog.
* **Histogram properties** (the same section, for Histograms): the bars of a
  histogram touch, so there is no width to set - the **number of bins** takes
  its place.
  * `Bins`: how many equal parts the range of the sample is cut into, `20`
    to begin with and anything from 1 to 1000.  Changing it counts the
    column again at once and the range follows the new counts.  Every
    histogram carries its own number of bins, and it is written into the
    `.aplt` file with the rest of the curve.
  * `Opacity (0-1)`, `Edge width`, `Bar colour`, `Edge colour` and
    `Pattern` work exactly as they do for a bar chart (the edges start out
    white, which is what separates bars that touch).
* **Box plot properties** and **Violin plot properties** (one section, for
  the two styles):
  * `Width` (1 fills the whole place of a column), `Fill colour`,
    `Opacity (0-1)`, `Edge colour`, `Edge width` and `Pattern`.
  * `Median line` with its colour and width, and `Mark the mean value`: a
    white diamond in a box, a dotted line in a violin.
  * Box plot: `Whiskers to` - the last value within 1.5 times the height of
    the box (Tukey), the minimum and the maximum, the 5th and 95th or the
    2nd and 98th percentile; `Cap width`, `Notches` (the confidence interval
    of the median), and `Outliers` with their marker and size.
  * Violin plot: `Smoothing` - 1 is matplotlib's own choice, less follows
    the values more closely; `Mark the ends` - a line from the minimum to
    the maximum; and a thick line from the lower to the upper quartile.
  * The legend box is off to begin with, since the names stand on the X
    axis.  In a diagram that also draws other styles the X axis keeps its
    numbers, and the boxes stand at 1, 2, 3, ...
* **Error Bar properties** (visible for Error Bars):
  * `Source`: determines how error bars are calculated:
    * `Next column (x, mean, std)` **(default)**: the column standing right
      after this one holds the length of the error bars - see
      `What the columns mean` above.  On a curve drawn as
      **(Median, +error, -error)** this one source means the **two**
      columns after it: the error upwards and the error downwards - and as
      **(Median, upper, lower limits)** the upper and the lower limit.
    * `Percentage`: symmetric error computed as a percentage of the Y value (e.g. ±5%).
    * `Fixed value`: constant symmetric error across all points (e.g. ±0.5).
    * `Standard deviation`: column standard deviation used as uniform error bounds.
    * `From column`: select any other column from the table to specify individual error values for each row.
  * `Value / Column`: sets the percentage or fixed value, or selects the error column.
  * `Cap width`: width of the horizontal end caps.
  * `Line width`: thickness of the error bar stems.
  * `Cap thickness`: how thick the end caps themselves are drawn.
  * `Colour`: colour of the error bars.
  * *Tip:* Clicking on any error bar stem or horizontal cap directly opens this dialog.
  * The bars are read from the **rows of their own curve**.  When a diagram
    holds more than one sheet - a fitted curve beside its measurements, for
    example - the table has rows that belong to the other sheet and are
    empty here; the curve skips them and the bars skip exactly the same
    ones, so fitting a curve through a measurement leaves every one of its
    error bars where it was.
* **Stairs properties** (visible for Stairs):
  * The **place of the step** (a list at the top): midway between two X
    values - every value is valid around its own X - or at the X value
    itself, with the step after it or before it.
  * `Line width` with the `Colour` of the staircase next to it.
  * `Fill it` with `Opacity (0-1)` next to it: a filled staircase keeps a
    crisp outline over a see-through face.
  * `Pattern`: the same choice of hatchings a filled area has.
  * `Close it down to the zero line`: an open staircase is a line and may
    hang in the air; closed, it stands on zero like a bar chart.
  * **Empty cells.**  A step needs a place to stand, so a point whose cell
    in the **X column** is empty is left out and the treads beside it widen
    over it.  An empty cell in the **value** column stays a gap, exactly as
    it breaks any other curve: the staircase - filled or not - is cut there
    instead of dropping to zero.
* **2D histogram properties** (visible for 2D Histograms):
  * `Bins across X` and `Bins up Y`: the grid the pairs are counted into
    (20 x 20 to begin with, up to 500 either way).
  * `Colour scale`: 21 colour maps, from `Viridis` to `Greys`.
  * `Opacity (0-1)` with a `Colour bar` switch next to it.  The colour bar
    is drawn **beside the plot area, in axes of its own**, so it follows the
    frame wherever it is dragged and never takes room away from the diagram.
    It can be moved and resized with the pointer, as described under
    `Colour scale (Z values)` below.
  * `Lowest count` and `Highest count`: the range of the colours.  An
    empty field follows the data; a number typed in lays the colour scale
    over that range instead.  A double click on the colour bar sets the
    same two numbers in the window of the bar.
  * `Leave the empty cells white`: on (the default) a cell with nothing in
    it is not painted at all, so the background stays visible; off, it is
    painted with the lowest colour of the scale.
* **Colour scale (Z values)** (visible for Colour Surfaces, Contour Lines
  and Filled Contours - the three styles share these settings, so a
  surface switched to contours keeps its colours):
  * `Z values from`: the column that holds Z.  `(the next column)` - the
    column standing right after this one in the table - to begin with; any
    other column can be chosen.
  * `Colour scale`: the same 21 colour maps, and `Turn the colour scale
    round` to run any of them the other way.
  * `Lowest Z` and `Highest Z`: the **range of the colours** - the two
    ends of the colour scale.  An empty field follows the data; a number
    typed in fixes that end.  The whole colour scale is laid over the
    range: a narrower one than the data spreads the colours over the part
    that matters (what lies outside wears the first or the last colour),
    a wider one squeezes them - and it is how two diagrams are given the
    same scale.  The same two numbers are set in the window of the colour
    bar, see below.
  * `Logarithmic colour scale`: for values that span several decades.
    Values that are zero or negative have no logarithm and are left out.
  * `Opacity (0-1)` with a `Colour bar` switch next to it (on to begin
    with), the `Colour bar label` written along the bar and its
    `Label colour`.
  * An end of the colour scale left to follow the data begins (or ends)
    on a **major tick** of the colour bar, as the range of an axis does:
    the data are rounded out to the next round number (a step of 1, 2,
    2.5 or 5), or to the next power of ten on a logarithmic scale.  A
    logarithmic bar writes every power and the minor ticks between them
    (up to ten decades), whatever range is typed in.
  * **The colour bar** is an object of the diagram, like a legend box:
    * **one click** selects it and shows its control points; **dragging**
      it moves it to any place of the page, and the arrow keys move it by
      small steps,
    * dragging a **control point** resizes it.  A narrow bar shows the
      four corners and the two ends only, so that its middle is free to be
      grabbed; a bar made **wider than it is tall lies down** - a
      horizontal bar, with its numbers and its label under it,
    * a **double click** on the bar opens the `Colour bar` window: the
      **range of the colours** (`Lowest` and `Highest` value), the
      `Logarithmic colour scale` switch, the label of the bar and its
      `Label colour`.  The two fields show the range the bar follows to
      begin with - the data, rounded out to its ticks; type another
      number and press `Apply` (or Enter) to compress or stretch the
      colour scale.  An end that was not changed goes on following the
      data, and `Whole range of the data` lets both ends go again.
      `Curve properties...` opens the rest of the settings,
    * its **label** is edited like an axis label: one click selects it, a
      slow second click (within 1.5 seconds) writes it in place, a double
      click opens a window with its text, font size and colour.  The
      label is a text of its own: **dragging it moves the label only**,
      as the label of an axis is moved, and the arrow keys move it by
      small steps.  It keeps following its bar - as far from it as it was
      put - and `Plot > Title and fonts... > Reset dragged texts` puts it
      back beside the bar.
    The place and the size of the bar are fractions of the plot area, so
    the bar follows the graph when that is moved or resized; they are
    saved with the diagram, taken back by `Undo`, and the exported
    matplotlib program draws the bar in the same place.
  * `Exchange the X and Y axes (turn the picture)`: the Y column runs
    across and the X column runs up.  The labels, the ranges and the steps
    of the two axes change places with it, and every surface of the
    diagram is turned together.
* **Colour surface properties** (visible for Colour Surfaces):
  * `Shading`: `Flat` paints one cell of one colour around every point,
    `Smooth` blends the colours from point to point.
  * `Draw the edges of the cells`: a thin black line around every cell.
* **Streamplot properties** (visible for Streamplots; the section above it is
  called `Colour scale (speed)` there, and its first field names the U
  column):
  * `V values from`: the column with the Y part of the vectors - the one
    after U to begin with.
  * `Density`: how close the lines lie (1 to begin with, up to 6).
  * `Line width`, `Arrows` (filled, open or none) and `Arrow size`.
  * `Draw every line in one colour`, the `Line colour`; switched off (the
    default), the lines take the colour of the speed.
  * `Thicker lines where the flow is faster`.
* **3D surface properties** (visible for 3D Surfaces; **3D wireframe
  properties** for a 3D Wireframe, with the same view and axes).  The
  surface is drawn on **axes of its own**, laid over the plot area; the
  title, the legend boxes, the text boxes, the drawings and the colour bar
  stay where they are and lie in front of it.
  * A **3D Wireframe** has, instead of the shading, the light and the
    edges of the cells: `Lines along a side` (40 to begin with; a grid of
    fewer points draws all of its own lines - matplotlib takes every n-th
    row, so the number may come out one less), `Line width`, `Line style`,
    `Line colour`, and `Draw every line in one colour` - switched off, every
    piece of a line takes the colour of its height from `Colour scale (Z
    values)`, and the colour bar can be switched on there.
  * A **3D Scatter** (`3D scatter properties`) has the `Marker`, its `Size`,
    `Edge width` and `Edge colour`, `Point colour` with `Draw every point in
    one colour` - switched off (the default), every point takes the colour
    of its height - and `Fade the points that are further away`.
  * `Elevation [deg]` and `Azimuth [deg]`: the two angles of the view -
    how high the eye stands over the X/Y plane (-90 to 90), and how far it
    has walked around the Z axis (-180 to 180).  30 and -60 to begin with.
  * **Dragging the surface turns it**: sideways around the Z axis, up and
    down over it.  The pointer becomes a round arrow over the surface, the
    toolbar tells the two angles while it turns, and the two fields follow
    - so a view found with the pointer can be read off and typed into
    another diagram.  `Undo` takes a turn back.
  * `Axis lengths X : Y : Z`: how long the three axes are compared with
    one another, `4 : 4 : 3` to begin with.  **With the pointer**: one
    click on the line of an axis selects it and shows a control point at
    each of its ends; dragging a control point makes that axis longer or
    shorter, exactly as an axis of any other diagram is resized.  The box
    is always drawn as large as the plot area allows, so a longer axis
    makes the other two look shorter.  While an end is pulled, a label
    beside the pointer tells the three lengths (`X : Y : Z = 6 : 4 : 3`),
    as this field writes them.
  * **Dragging the line of an axis** carries the whole graph on the page,
    and the arrow keys move it by small steps while an axis is selected.
    The size of the graph on the page is set by `Plot > Resize graph` and
    in `Frame and origin`.
  * **The three axes** are set in `Axes properties`.  X and Y have the
    pages every diagram has, and while the diagram is in space the window
    has a **`Z axis` page** between them and the right Y axis - **the
    same page, with the same settings**:
    * `Direction`: `No Z axis` (no line, no ticks, no numbers, no label),
      `Standard` or `Reverse`;
    * `Axis label and fonts`: the switch of the label, its text (the name
      of the Z column until another one is typed), font size, colour and
      `Label offset`;
    * `Tick range, labels and fonts`: the switch of the ticks, the switch,
      the font size, the colour, the `Number offset` and the
      `Parallel offset` of the numbers,
      `Automatic range and ticks`, `Begin and end on a major tick`,
      `From` and `To`, the `Major ticks interval` and the `Axis colour`;
    * `Grid of this axis`: the lines that the numbers of this axis draw
      on the walls of the box, with their style, colour and width.  A 3D
      surface opens with the grid of all three axes switched on.
    All of this acts on the X and the Y axis of the box in the same way.
  * **Minor ticks** (since 1.6.0): `Minor ticks` of each of the three
    pages draws that many between two major ticks.  They are shorter than
    the major ones - by what `Minor tick length` is of `Major tick length`
    in `Frame and origin` - and carry no numbers.  The net on the walls is
    drawn from the major ticks alone; `Minor grid lines` adds the lines of
    the minor ticks, in the style of the grid of that axis.
  * **`Parallel offset [px]`** (since 1.6.2), to the right of `Number
    offset [px]` on each of the three pages: it slides the numbers of that
    axis **along** the axis - a positive value towards the end where the
    numbers grow, a negative one the other way, 0 leaves them where
    matplotlib puts them.  `Number offset` moves them away from the axis
    or towards it; with the two together the numbers can be put right
    beside their tick marks at any view.  The value is saved with the
    diagram; the exported matplotlib program leaves the numbers where
    matplotlib puts them.  On a flat diagram the box is grey.
  * **How many numbers** an axis without a `Major ticks interval` gets
    (since 1.6.1) follows the length that axis has in space - its share of
    the box, whichever way the box is turned - and the size of its
    numbers: a smaller font or a longer axis makes room for more of them.
  * **Logarithmic axes** (since 1.6.0): the `Scale` box of the X, the Y
    and the Z page spreads that axis of the box logarithmically (`Log 10`,
    `Log 2`, `Log (natural)`).  Everything is as on a flat diagram: the
    numbers are written as powers, `Major ticks interval` counts powers of
    the base, and the minor ticks stand on the whole numbers in between
    (2, 3 ... 9 inside a decade).  A value at or below zero has no place
    on such an axis: those points are left out of the surface, and a
    range typed in that reaches zero is moved above it.  The colour
    scale, and the colour bar, go on counting in the values themselves.
    *How it is drawn depends on the matplotlib the program runs on*, which
    is looked at once, when APlot starts: matplotlib **3.11 and later**
    draws a logarithmic axis in space itself; on an **older** matplotlib
    APlot draws the logarithms of the values on a linear axis and writes
    the numbers as powers.  The picture is the same either way.  The
    exported matplotlib program always writes it the second way, so that
    it runs on every matplotlib; it leaves the minor ticks out, because
    matplotlib alone draws them as long as the major ones, each with a
    grid line of its own.
  * **A range smaller than the data cuts the surface**: only the part
    inside the three ranges is drawn, so nothing hangs out of the box.
    Along X and Y the surface ends at the last row of points inside the
    range; along Z it is cut cell by cell, which leaves a toothed edge.
  * The **labels of the three axes** are handled like every other label:
    one click selects, a drag moves it (it goes on following its axis
    when the view is turned), a slow second click writes it in place and
    a double click opens a window with its text, font size and colour.
    `Reset dragged texts` puts them back.
  * `Shading`, as for a colour surface: `Flat` paints every cell of the
    grid in one colour; `Smooth` draws more points between the points of
    the grid - up to four times as many each way, on straight lines - so
    that the steps of colour become too small to be seen.  (matplotlib
    cannot blend the colours across a cell in space as it does on a flat
    surface.)  A grid that is already as fine as the surface is drawn,
    150 cells each way, looks the same either way; points that stand on
    no grid are always drawn flat.
  * `Light and shadow on the surface`: a lamp to the upper left makes
    every cell lighter or darker by the way it faces the light, over the
    colour of its height - the shape of the surface shows, where colour
    alone would leave it flat.  The colour bar goes on showing the
    colours of the heights.
  * `Draw the edges of the cells`: a thin black line around every cell.
  * The **colour scale** is that of the colour surface - `Colour scale`,
    `Lowest Z` and `Highest Z`, `Logarithmic colour scale`, `Opacity` -
    and so is the **colour bar**, which is **off to begin with** here:
    `Colour bar` in `Colour scale (Z values)` switches it on.
  * **A double click** on the surface opens these properties; on the
    **numbers** or on the **line** of the X, the Y or the Z axis it opens
    the page of that axis in `Axes properties`.  A single press on the
    numbers carries the graph, as it does in every other diagram.
  * **The frame** (`Frame and origin`): `No frame` draws the three axes
    without the walls of the box; `Full frame` - what a 3D surface opens
    with - draws the walls; the two styles `with ticks` draw the walls
    and turn the ticks into the box or out of it.  The thickness of the
    frame is that of the three axis lines, the length of the major ticks
    is followed, each axis wears the colour of its own page, and the
    walls have the colour of the plot area.  The net on the walls is not
    a part of the frame: it is the grid of the three axis pages.
  * What is different in space:
    * the whole diagram is in space as soon as one of its curves is a 3D
      surface, so every curve of it should have this style: a curve left
      in a flat style is drawn flat, on the paper in front of the box;
    * the axes are linear: a logarithmic X or Y axis is not drawn as one
      (the **colour** scale can be logarithmic);
    * the top X axis and the right Y axis belong to the flat diagrams,
      and so do the minor ticks and the minor grid lines;
    * a surface of more than 150 x 150 cells is drawn with every n-th
      point, so that it still turns smoothly;
    * the exported matplotlib program draws the surface, the view, the
      ranges and the labels - but not the places the labels were dragged
      to, which matplotlib works out again.
* **Contour properties** (visible for Contour Lines, Filled Contours and the
  two Tricontour styles, which can also `Draw the edges of the triangles`):
  * `Levels`: how many lines (or bands) are drawn, 10 to begin with.  They
    stand at round numbers, as the ticks of an axis do - or exactly evenly
    between `Lowest Z` and `Highest Z` when those are typed in.
  * `Line width`, `Line style` and `Line colour`.
  * `Draw every line in one colour` (Contour Lines): off, each line has
    the colour of its level on the colour scale; on, all of them have the
    `Line colour`.
  * `Draw the lines between the bands` (Filled Contours): the contour
    lines over the coloured bands, in the `Line colour`.
  * `Values on the lines` with their `Font size`: the Z value of each line
    written into a gap of the line itself.
* **How the x, y, z points become a picture.**  Points that stand on a
  **rectangular grid** - every Y for the first X, every Y for the second,
  in any order of the rows - are drawn as that grid; a few missing points
  stay empty cells.  Points **scattered freely** over the plane are joined
  into triangles and drawn from those.  A column that holds one single
  value cannot be an axis: of `x, y, z, value` data taken on the plane
  `x = constant`, delete the `x` column so that `y`, `z` and the value
  are left.  The automatic range of such a diagram begins and ends on a
  major tick, as that of every other diagram does; where the surface
  ends between two ticks a narrow strip stays empty beside it.  Switch
  `Begin and end on a major tick` off in `Axes properties` and the range
  ends at the edge of the surface instead.
* **Pie properties** (visible for Pie Charts):
  * `Slice colours`: the colour map the slices are taken from - `Tab10` and
    `Tab20` give distinct colours, the others a smooth scale.
  * `Start angle` (90 degrees is the top) with the `Edge colour` beside it.
  * `Hole (0-0.9)` turns the pie into a **doughnut**, `Edge width` sets the
    line between the slices.
  * `Pull out the first` moves the first slice out of the circle.
  * The two texts of a slice - its **name** and its **number** - form two
    little groups of their own, and **the title of each group is a check
    button**: switched off, that text is not written at all.  A pie with no
    text around it (names off) or a plain pie of bare slices (both off) is
    one click away, and the slices themselves are of course untouched.
  * **The names of the slices** (the texts standing around the pie):
    * A list says **where the names come from**: the text of the first
      column of the table, or the row number.
    * `Distance`: **where they stand**.  `1.0` is the rim of the circle,
      less puts the name on the slice, more beside the pie; they start at
      `1.1`, just outside.
    * `Font size` and `Colour`: their own font, independent of the numbers.
    * `Turn them` lays every name along its own slice instead of standing
      it upright.
  * **The numbers on the slices** (the percentages) have the same:
    * `Distance` (they start at `0.6`, inside the slice), `Font size` and
      `Colour` - white numbers on strong slice colours read best.
    * `Turn them` lays each number along its own slice, which is what makes
      many thin slices readable at all.
    * `Decimals` says how precisely the percentage is written.
  * `Go round anticlockwise` reverses the direction.  Changing the
    direction - or any other setting here - never touches the **names typed
    into the legend rows**; they belong to their slices and stay there.
  * Only **one** column can be a pie, and one pie fills the whole plot
    area: the first ticked column with numbers in it is the one that is
    drawn.  (A pie that stands **beside an ordinary curve** - one curve
    switched to `Pie Chart` while another stays a line - leaves the axes to
    that curve and is drawn as a small circle around the origin instead.)  Empty cells and zeros are not slices, and a negative number is
    taken by its size.  A pie has no axes at all - no numbers, no labels,
    no frame lines - and it stays round whatever the shape of the window.
  * **The circle is as big as the plot area.**  The range of the axes is
    the square the pie needs, so it is drawn as large as any other diagram
    and grows when a slice is pulled out.  A range typed into `Axes
    properties` by hand is never overruled, so the pie can be made smaller
    (or bigger) there if that is wanted.
  * **The legend box starts switched off.**  A pie of five slices in one
    colour with one name says nothing, so there is no box to begin with -
    the names stand beside the slices instead.  Switching the names off and
    the box on moves them from around the pie into the box, which is what a
    crowded pie of thin slices wants.  Switching `Legend` on gives
    a box that lists **every slice** with its own colour and its own name,
    which is the useful form of a legend for a pie.
  * **Every row of that box is a name of its own.**  Because a pie has no
    single legend text, the `Text` field of the `Legend` section is switched
    off for it.  To rename one slice, click its row in the box, wait a
    moment and click it again: a little editor opens **on that row alone**,
    and what is typed there belongs to that slice - beside the pie and in
    the box.  An empty text gives the slice the name the table gives it
    back.  The names that were typed in are written into the `.aplt` file
    and into the exported program with the rest of the curve, and **no other
    setting of the dialog takes them away** - not the direction of the
    slices, not the colour map, nothing.
  * The `Font size` and the `Colour` of the `Legend` section belong to the
    **box**; the font and the colour of the texts standing around the pie
    are set in `Pie properties`, under `The names of the slices`.
  * **A pie is clicked like any other curve.**  It has no line to hit, so
    the slices *and* the names and percentages written on them all open
    `Curve properties` on the **second** click - which is where their font,
    their colour and their distance are.
* **Fill under the curve**: `Same colour as the curve` at the top, then
  `Fill colour` with `Opacity (0-1)` next to it, a **pattern** (diagonal,
  vertical, horizontal, crossed, circles, dots, stars and their dense
  variants), and finally `Fill down to zero line`.
  * That last check button is **off** to begin with: the area is then
    filled all the way down to the axis, and it follows the axis when the
    range is changed.
  * Switched **on**, the area is filled between the curve and the **zero
    line** instead, so positive and negative parts are shown separately.
  * The pattern is drawn in the full colour over the semi-transparent area,
    so both stay visible.  The filled area never changes the automatic
    range of the axis: it is a picture of the curve, not data of its own.
* **Marker colour = line colour** copies the line colour into both marker
  colours.

The line and the marker are independent: a red line with green markers is
perfectly possible.  The legend always mirrors what the curve looks like.

### Axes properties

One window with five tabs: **Title and fonts**, **X axis**, **Left Y
axis**, **Right Y axis** and **Frame and origin**.  All of them are always
there - the right hand page too, even while no curve is drawn against it.
A diagram in space (`3D Surface`, `3D Wireframe`, `3D Scatter`) has three axes and no
left or right side: its tabs are **X axis**, **Y axis** and **Z axis**,
with no page for a right Y axis.

The first page, **Title and fonts**, is exactly the window that
`Plot > Title and fonts...` opens: the title with its font, colour and
distance, and the legend boxes.  Whichever of the two is used, the settings
are the same ones.

#### Direction and Scale

Every axis page begins, just under the tabs, with **two drop-down boxes
side by side** that decide what the axis is at all:

| Direction | What it does |
| --- | --- |
| `No X axis` / `No left Y axis` / `No right Y axis` | That axis is not drawn: no line, no numbers, no label. |
| `Standard` | The usual direction, values growing to the right and upwards. |
| `Reverse` | The axis runs the other way - useful for a wavelength that falls, a depth that grows downwards, an inverted scale. |

| Scale | The spacing of the numbers |
| --- | --- |
| `Linear` | Equal steps (the usual one). |
| `Log 10` | Powers of ten. |
| `Log 2` | Powers of two. |
| `Log (natural)` | Powers of `e`. |

A logarithmic axis cannot reach zero: a range that starts at or below it is
lifted onto the first positive decade.

**A `Log (natural)` axis is read in powers of `e`**: its numbers are
written `e⁰`, `e¹`, `e²` ... rather than 1, 2.718, 7.389, which is what
such an axis is for.  `Log 10` and `Log 2` keep the powers of ten and of
two matplotlib writes for them.

**`Major ticks interval` and `Minor ticks` work there too** - they simply
count in ratios instead of distances.

* **`Major ticks interval`** is how many **powers of the base** lie between
  one major tick and the next, and the line under the box says which base
  that is - `powers of 10`, `powers of 2`, `powers of e`.  On a `Log 10`
  axis `1` gives the usual 1, 10, 100; `2` gives 10⁻⁴, 10⁻², 10⁰ ...;
  `0.5` gives 1, 3.16, 10.  It works with an automatic range as well as
  with one of your own - on a logarithmic axis the spacing of the ticks
  and the range are two separate questions.
* Because a hundred is a sensible interval on a linear axis and an absurd
  one in powers of ten, **each scale keeps its own number**: switching to a
  logarithmic scale offers `1`, switching back brings the linear number
  you had.
* **`Minor ticks`** stand on the **whole numbers** inside the interval -
  2, 3, ... 9 within a decade - because that is what a reader of a
  logarithmic axis looks for.  The number says how many are drawn, and the
  ones kept are those that come nearest to standing at even distances on
  the paper:

  | Between 1 and 10 | The minor ticks |
  | --- | --- |
  | `1` | 3 |
  | `2` | 2 and 5 |
  | `3` | 2, 3 and 6 |
  | `8` | 2, 3, 4, 5, 6, 7, 8, 9 - the whole decade |

  An interval that holds **no whole number** - a `Log 2` axis holds none
  between 1 and 2 - or fewer than were asked for is divided into equal
  parts of the **value** instead: one minor tick is then the half (1.5 on
  a `Log 2` axis), three are the quarters (1.25, 1.5, 1.75).

  As on a linear axis, the minor ticks carry no numbers of their own.

One limit keeps a number typed in haste - or left in an older file, where
the interval meant nothing on a logarithmic axis - from asking the
impossible: an interval **wider than the axis itself** would leave a single
tick or none, so it is read as one power.

The **right hand Y axis** is the one whose Direction says the most:

* while nothing is drawn against it the box reads `No right Y axis`,
* choosing `Standard` or `Reverse` **makes it appear** even with no curve
  of its own - it then simply carries a free scale from **0 to 1**, ready
  for an arrow, a text box or a second reading,
* a curve moved to `y_R` draws that axis whatever the box said, and taking
  the last such curve away lets it disappear again.

#### The three sections of an axis page

Every axis tab has the same three sections, and **the name of each section
is its own check button**:

The three sections share their column widths - the labels **and** the
boxes behind them - so every second setting of a shared line (`To`,
`Minor ticks`, and all three `Colour` boxes) starts at exactly the same
place on the page.

**Axis label and fonts** (switched on)

* the label **text**, then its **font size** with the **Colour** of the
  label next to it on the same line, and `Label offset [px]` - the distance
  from the axis: larger values push the label away from the diagram,
  negative values pull it inwards.
* Switching the section **off** makes the label disappear; the text is
  remembered, so switching it on again brings it back unchanged.

**Tick range, labels and fonts** (switched on)

* the **font size** of the numbers with their **Colour** next to it, and
  `Number offset [px]` (measured from the end of the tick marks).  A new
  diagram starts with the numbers **7** away from the X axis and **5** away
  from the two Y axes - the `X axis numbers distance` and `Y axis numbers
  distance` of the `Fonts` tab of the settings,
* **Automatic range and ticks**, or an explicit range - `From` and `To`
  side by side on one line - and `Major ticks interval` with `Minor ticks`
  (how many minor ones sit between two major ones) on the next line.  On a
  **logarithmic** axis the interval counts powers of the base, and a short
  line under the box says which base; see `Direction and Scale` above,
* **Begin and end on a major tick** (on): the automatic range is rounded
  out to the major ticks around the data, so the **first and the last
  number stand exactly at the two ends of the axis** - the way diagrams
  for print are drawn, and the values are easier to read.  On a linear
  axis it is the next whole step (data from 3.2 to 47.9 gives 0 ... 50,
  from 0.3 to 9.7 gives 0 ... 10), on a logarithmic one a whole power of
  its base (0.37 ... 4200 gives 0.1 ... 10000 on `Log 10`, 0.25 ... 8192
  on `Log 2`; with `Major ticks interval` 2, the powers of 100).  No extra
  air is added around the data: a value that is itself a tick touches the
  end - unless the curve has **markers**: a marker would be cut in half by
  the frame there, so the range takes in the markers as they are drawn
  and that end moves out to the next tick (points 0 ... 10 with markers
  give -2 ... 12; a line without markers keeps 0 ... 10).  It holds for
  both Y axes and a reversed axis, and the ticks are
  chosen again when the window changes size so that the ends keep their
  numbers.  A range **typed in** that is a whole number of a nice step
  (`From` 0, `To` 7) gets that step, with both numbers; any other range
  is left exactly as typed.  Switched **off**, the axis is matplotlib's
  own: the data plus five per cent on both sides, the ticks wherever they
  fall.  The switch is saved with the graph; new diagrams take it from
  the setting `Axes begin and end on a tick` (`Plot` tab, on),

  **`From` and `To` always say what the axis says.**  While the range is
  automatic the two boxes are a *report*, not a setting: the axis works
  its two ends out from the data, and the boxes are read again whenever
  the diagram changes - new data, a curve carried to the other scale, a
  step of `Undo`, even the zoom and the pan of the `Zoom` menu, which
  move the ends without going through the program at all.  Each of the
  three pages reports its own axis, so the left and the right Y scale can
  never be mistaken for one another.

  **Switching `Automatic range and ticks` off** hands the two boxes to
  you, starting from the range that is on the screen, and nothing writes
  in them again until you switch it back on.  **Switching it back on**
  puts the range the data gives into them straight away, so the numbers
  standing there are the ones the axis is about to take; the axis itself
  changes when `Apply` or `OK` is pressed.  It **empties `Major ticks
  interval`** as well: the ticks are automatic again, too.  An interval
  typed for the range of then would otherwise come back with the next
  range - and a small one over a much wider range of new data would ask
  for a tick at every step.  For the same reason an interval that would
  put **more than 50 ticks** on a linear axis is never used: the axis
  chooses its own ticks instead (in the exported program as well), and
  you are told - the line under the interval box turns red and says it
  while you type (`Interval 0.1 would give 241 ticks on this range -
  automatic ticks are used`), and after `Apply` the message line of the
  diagram says it too.  50 leaves room for intervals such as an hour on
  a day (25 ticks) or 5 nm over 100 nm (21 ticks).  After every `Apply` the boxes
  are read from the axes once more, so what they show is what was really
  taken - a range that had to be tidied (a logarithmic axis, say) shows
  as it ended up, not as it was asked for.
* **Number angle [°]** turns the numbers (or the names) of this axis, from
  -90 to 90 degrees, counter-clockwise: `90` stands them upright, which
  keeps long names under narrow bars from running into each other; `0` is
  the usual level writing.
* **Named ticks (N)** is there only when the axis writes **texts** at its
  ticks instead of numbers - names a program gave it (`tick_labels`, see
  `APlot from a program`), such as the positions of the planes of a model
  with a true minus sign (`−179`, `−75`, `0`).  N says how many.  Switched
  off, the numbers come back; the texts are not typed here.  A first column
  of names gives its names to the X axis by itself (see `One single column:
  the row number is the X axis`).  Both settings are saved with the graph
  and written into the exported matplotlib script.
* **Axis colour** at the end of the section: the colour of *this* axis line
  and of *its* tick marks.  Each of the three axes has its own, so a black
  bottom axis and a red right axis - matching a red curve - are one click
  apart.  It is deliberately not the colour of the numbers: the number
  colour is the row above it, so a black axis can carry grey numbers.
* Switching the section **off** removes the **numbers and both the major
  and the minor tick marks** of that axis.  The axis line itself and the
  label stay.

**Grid of this axis** (switched off)

* the section title itself draws the **major grid lines**; inside it,
  **Minor grid lines** adds the finer ones,
* **Style** with its **Colour** next to it, and the **Width** of the lines.
* The Y grid is drawn by the Y axis whose numbers are shown, so it appears
  once even when both Y axes are in use.

### Frame and origin

The last tab of the axes dialog, also reachable with
`Plot > Frame and origin...`.

**Frame**

* **Style**:
  * `No frame (X and Y only) (default)` - only the sides that carry an axis
    in use are drawn (see `Which frame lines are drawn`),
  * `Full frame` - all four sides, ticks on the bottom and on the left, as
    matplotlib draws it by default,
  * `Frame with ticks (inward)` - all four sides with ticks on every side,
    pointing into the diagram,
  * `Frame with ticks (outward)` - all four sides with ticks on every side,
    pointing outwards.  A diagram that **opens** as a Colour Surface, as
    Contour Lines or as Filled Contours has this style to begin with: a
    surface fills its plot area to the very edge, and the ticks would be
    lost on it.
* **Thickness** of the frame lines; the tick marks follow it.
* The **colour** is not here: every axis paints its own line and its own
  tick marks with the `Axis colour` of its page (see `Axes properties`).
  In a full frame the two horizontal sides take the colour of the X axis,
  the left side that of the left Y axis and the right side that of the
  right Y axis.
* **Major tick length** and **Minor tick length** in points.  Zero hides
  that kind of tick mark.

**Background**

* **Plot area**: the colour behind the curves, or **Transparent plot area**
  to let the colour around the axes show through.
* **Around the axes**: the colour of the paper the graph sits on, or
  **Transparent around the axes** to leave it away altogether.  This one
  is **ticked to begin with**, so a copied or saved picture drops onto a
  slide or a page with nothing around the graph; untick it (here or in the
  `Frame` tab of the settings, for every new diagram) to get the white
  paper back.

Both switches travel into the picture: with the second one ticked, a copied
or saved **PNG, PDF or SVG has no background at all**, so the graph can be
dropped onto a coloured slide or a printed page without a white box around
it.  (JPEG has no transparency of its own and fills it with white.)  The
starting state of both comes from the `Frame` tab of the settings, so every
new diagram can begin transparent if that is what you want.

Clicking any side of the frame on the diagram (the X axis line, the Y axis
line, or the top and right sides when they are drawn) opens this dialog;
the pointer becomes a hand over the frame.

### The menu bar of the diagram window

A diagram window carries the same menu bar as the spreadsheet window
(`APlot`, `File`, `Edit`, `Plot`, `Window`, `Help`), so files can be opened and
saved, open windows can be switched (`Window`, or `F6` to cycle between the
spreadsheet and open diagrams), closed diagrams opened again (`Window`), and the settings, keyboard shortcuts
(`Help > Keyboard shortcuts`, or the `?` button at the top right of any
diagram) and documentation can be reached without going back to the main
window.  Each diagram window is titled `Graph N — <Title or Tab Name>` so
multiple open diagrams are easy to tell apart.  The `Edit` menu acts on the window it was opened from, so
the very same `Cut`, `Copy`, `Paste` and `Duplicate` work on the selected
object here and on the block of cells there (section 3).  This matters on macOS, where the menu bar always belongs to
the window that has the focus.  In a diagram window the `Plot` menu holds
the commands of that diagram after a separator: `Axes properties...`,
`Frame and origin...`, `Title and fonts...`, `Close this diagram` and
`Delete this diagram...` (see `Closed diagrams stay in the graph`).

**Origin**

* **Set origin**: `Automatic` draws the axes on the edges of the plot area.
  `Custom` lets them cross each other at chosen values:
  * **Y intersects with X axis at X =** - where the Y axis stands,
  * **X intersects with Y axis at Y =** - where the X axis stands.  With
    `0` here the X axis runs along zero, and positive and negative bars
    stand on its two sides.

  A diagram in space (`3D Surface`, `3D Wireframe`, `3D Scatter`) asks for three values,
  X, Y and Z: the point all three axes run through.  matplotlib paints the
  axes in space before the surface, so a surface can hide a part of them.
* The boxes start at `0` (at the low end on an axis of dates or a
  logarithmic one).  A value outside the range of its axis puts the line on
  the nearest end of it, and an empty box leaves it on the edge.
* The tick marks, the numbers and the label move with their axis, and the
  line stays at its value when the diagram is zoomed or gets new data.
  Where the numbers cover the bars or the curves, `Number offset` on the
  page of that axis moves them away from the line.
* A closed frame keeps all four of its sides; the axes that cross inside it
  are drawn besides.  With a left and a right Y axis the left one moves, and
  with an X axis below and above the plot area the lower one.

**Size and origin of the axes**

* **Units**: `Fraction of page`, `cm` or `inch`.  Fractions are what is
  really stored; the centimetre and inch values are worked out from the
  size of the page, and the line under the fields always shows the present
  size in centimetres.
* **Width (length of the X axis)** and **Height (length of the Y axis)**.
* **Y axis distance from the left** and **X axis distance from the bottom**
  - the position of the origin inside the window.
* **Default layout** puts back the place a new diagram starts at (the one
  in the `Frame` tab of the settings): unless it was changed there, an X
  axis `0.32` and a Y axis `0.30` of the page long, standing `0.35` from
  the left and `0.35` from the bottom.  It moves and resizes the plot area
  only: unlike `Resize graph`, it leaves the fonts and the line widths
  alone.  To fill the page, use `Resize graph > Fit to page`.

**The page follows the diagram.**  This window holds a copy of everything
it shows - the frame, the two background colours and the four numbers of
the size - and that copy is what `Apply` sends back.  So whenever the
diagram changes while the window stands open (`Resize graph`, an axis
pulled by its end, the graph dragged about, a step of `Undo`, a file
opened), the page reads the diagram again.  Changing only a colour
afterwards therefore changes only that colour: it can no longer drag the
graph back to a size it had a minute ago.

The four numbers are the same values as `left`, `bottom`, `width` and
`height` of a matplotlib axes, so `left + width` and `bottom + height` must
stay inside the window; the dialog says so if they do not.

`Apply` applies all three tabs, `OK` applies them and closes the window.

### Title and fonts

Every text around the diagram has a **distance** in pixels next to its font
size and colour: the title from the top of the plot area, the axis labels
from their axis, and the axis numbers from the end of the tick marks.  The
values are converted to the units matplotlib works in with the resolution
of the figure, so a distance of 10 px really is ten pixels on the screen.

Font **size**, font **colour** and **distance** can be set in three places,
always together:

* the **title**: click it on the diagram, use
  `Plot > Title and fonts...`, or open the **first tab of the axes
  dialog** - the same page under another roof,
* the **axis labels** and the **axis numbers**: click the label (label text,
  size and colour), or use the matching tab of the axes dialog (label and
  numbers, size and colour),
* the **legend boxes**: click the text of a box for that box alone, the
  curve properties dialog for the same box, or
  `Plot > Title and fonts...` for all of them at once (legend boxes have no
  distance: they are placed by dragging them).

`Plot > Title and fonts...` also switches the legend boxes on and off,
chooses the corner where they start, and puts them back into a stack.

The starting colours of all four (title, axis labels, axis numbers, legend)
come from the `Fonts` tab of the settings.


## 3. Taking a step back

Every command that changes something can be taken back, in the sheet and in
the diagram alike.  The `Edit` menu is the same in both windows and always
works on the window it was opened from.

| Menu item | Key | What it does |
| --- | --- | --- |
| Undo | `Cmd/Ctrl+Z` | Takes back the last change - a cell that was written, a drawing that was added, an object that was moved, a whole block that was pasted. |
| Redo | `Shift+Cmd/Ctrl+Z` | Does it again. |
| Cut | `Cmd/Ctrl+X` | The selected object of the diagram, or the highlighted block of cells, goes to the clipboard and away. |
| Copy | `Cmd/Ctrl+C` | The same, without removing anything.  With **nothing** selected in a diagram this copies a picture of the whole diagram. |
| Paste | `Cmd/Ctrl+V` | Puts back what was copied. |
| Duplicate | `Cmd/Ctrl+D` | A second copy at once: in the diagram a little to the lower right of the original, in the sheet in the rows just under the block.  The clipboard is left alone. |

**The line says what it will take back.**  With something on the list the
first line of the menu reads `Undo the drawing`, `Undo the sheet`,
`Undo pasting` and so on, so it is clear beforehand what is about to
happen.  With nothing on the list both lines are grey.

**One command, one step.**  Pasting an object, duplicating it or bringing
it to the front is a single step even though the program does several
things for it, so one `Undo` puts everything back as it was.  Pressing
`Apply` or `OK` in `Axes properties` is one step too, however many pages
of it were changed at once - `Undo the axes and the frame` puts the whole
window back - and so is `Apply` in `Title and fonts`.  The last 60 steps
are kept; opening a file starts a fresh, empty list, because the file
itself is the state to go back to.

**What a step remembers.**  A change in a sheet remembers that sheet - its
values, its formulas and its column names; a change in a diagram remembers
that diagram - every curve, axis, drawing, text box and arrow with all of
its properties.  Objects keep their names through `Undo` and `Redo`, so
whatever was selected is still the same object afterwards.

**A cell that is open keeps the keys for its text.**  While a cell or a
text box is being written in, `Cmd/Ctrl+C`, `Cmd/Ctrl+V` and `Cmd/Ctrl+X`
belong to the characters of that text, exactly as everywhere else.


## 4. Files

| Menu item | Key | What it does |
| --- | --- | --- |
| New graph | `Cmd/Ctrl+N` | Starts a fresh, empty workbook (asks about unsaved edits first). |
| Open graph (.aplt) | `Cmd/Ctrl+O` | Loads a complete APlot document: the data and the diagrams.  This is the **folder button** of the toolbar. |
| Open Recent | | Reopens recently opened/saved `.aplt` graphs or recently imported data files (with `Clear Recent Files` at the bottom). |
| Save graph (.aplt) | `Cmd/Ctrl+S` | Saves the data together with every diagram that is open.  This is the **disc button** of the toolbar. |
| Save graph as... | | The same, always asking for a new name. |
| Import data (CSV, TXT, DAT)... | `Cmd/Ctrl+I` | Reads one or more data files (CSV, TXT, DAT, TSV, ASC, XLSX); opens new tabs when the active sheet already holds data.  This is the **arrow button** of the toolbar (files can also be dragged and dropped onto the window). |
| Import other projects | | A submenu: `GraphPad Prism files (pzfx, prism)...` and `OriginLab project files (opj, opju)...` read the project of another program - its tables become sheets and its graphs diagrams (see `Importing projects of other programs`).  Such files can also be dropped onto the window. |
| Export data (CSV, TXT, DAT)... | `Shift+Cmd/Ctrl+S` | Writes the sheet into a text data file (`.csv`, `.txt`, `.dat`). |
| Export figure (image)... | `Cmd/Ctrl+E` | Writes the graph as a picture (PNG, PDF, SVG, ...), cut out of the page. |
| Export as matplotlib script... | `Shift+Cmd/Ctrl+E` | Writes the diagram as a Python program. |
| Export as APlot script... | | Writes the whole graph as a Python program that draws it again with APlot (see `APlot from a program`). |
| Batch export from template... | | Draws other data files with the look of this graph (or of a graph file), one picture each (see `Export as APlot script and Batch export from template`). |
| Copy figure to the clipboard | `Cmd/Ctrl+C` | Puts a picture of the diagram on the clipboard. |

**With Caps Lock or Num Lock on** every shortcut works the same.  (Up
to 1.3.7 `Ctrl/Cmd+O`, `S`, `E`, `R`, `I`, `Z` and `Q` did nothing with
Caps Lock on, and with Num Lock on Linux took `Ctrl+O`, `S` and `E` for
`Ctrl+Alt+O`, `S` and `E` - `Import data`, `Export data`, `Export as
matplotlib script`.  `Cmd` is bound on a Mac only: elsewhere Tk reads it
as `Alt`, or as Num Lock on Windows.)

**Saving with one key.**  `Cmd/Ctrl+S` asks for a name only the **first**
time.  From then on the graph belongs to that file: every further
`Cmd/Ctrl+S` simply brings it up to date, with no dialog and no message,
and the name of the file is shown in the title bar of the table window.
`Save graph as...` asks for a new name whenever it is needed.

**Nothing is lost by accident.**  The program knows whether anything has
been changed since the last save (moving or resizing a window does not
count), marks the title bar with a **`•`** while unsaved edits are present
(and the native unsaved dot on macOS), and writes a lightweight **crash-recovery
snapshot** to `~/.aplot/recovery/` - every minute, while there are unsaved
edits that changed since the last snapshot.  Every running APlot (a graph
opened with `Open in new window` runs in a program of its own) has its own
snapshot, so one never overwrites or removes another's.  The snapshot is
removed on save or clean exit, and offered for recovery when APlot starts
again after an unexpected crash.  If edits are unsaved, leaving the
program asks first (and when nothing has been changed, it simply closes):

> This graph has been edited and not saved.  Save it now?

`Yes` saves it (asking for a name if the graph is new), `No` throws the
changes away, `Cancel` leaves everything as it is.

**Closed diagrams stay in the graph.**  Closing a diagram window - its
close button or `Plot > Close this diagram` - only puts the diagram
away: it is still part of the graph, it is **saved with the graph** (and
marked closed in the file), and it keeps following the sheets - a column
renamed or new numbers reach it as they reach the diagrams on the screen.
So closing a diagram asks nothing, and loses nothing.  The **`Window`
menu** is the list of the diagrams of the graph: the ones on the screen
first, then, under `Closed diagrams`, the closed ones - choosing one
opens it again, where it was and as it was, and `Open All Closed
Diagrams` brings back every one.  A diagram keeps its number while it is
closed (`Graph 2` stays `Graph 2`).  A graph opens with the diagrams that
were on the screen when it was saved; the closed ones wait in the
`Window` menu.  **`Plot > Delete this diagram...`** is what takes a
diagram out of the graph: it asks first, because `Undo` cannot bring it
back, and the graph then counts as edited until it is saved.  (A graph
saved by an APlot before 1.12.4 holds only the diagrams that were open
when it was saved: a diagram closed there was gone from the graph.)

**Every way out asks the same question**: the close button of the window,
`Quit` in the menu, and **`Cmd/Ctrl+Q`** - from the spreadsheet window and
from a diagram window alike.  On a Mac, `Cmd+Q` and `Quit APlot` in the
apple menu are one and the same Apple event, and the program takes it over
so that it can ask; `Cancel` there simply leaves the program running.

**Opening a file never asks.**  `Open graph`, `Import data` and the
random data of the `Data` menu simply replace what is on the screen: the
question about unsaved work belongs to **leaving** the program, where
something really can be lost.

**Only real changes count.**  APlot started and closed again without
anything done to it closes **without a question**.  What the program does
by itself is no edit: the blank sheet growing empty columns to fill a
wider window, a click into a cell (it opens the cell's editor - leaving it
with the same text leaves the cell exactly as it was), a selection, the
settings, About or the documentation.  A value typed and deleted again
leaves nothing to save either.  A value typed, a formula, a column renamed,
a diagram opened or anything changed on it are asked about as before.

**Closing a window is not an edit.**  A graph that is in step with its file
stays in step when its diagram window is closed or opened again, so
closing the diagram and then the spreadsheet does not ask at all when
nothing was changed since the last save.

### Importing projects of other programs

`File > Import other projects` opens a submenu with one item for each
program APlot can read the projects of:

| Item | Files | Program |
| --- | --- | --- |
| `GraphPad Prism files (pzfx, prism)...` | `.pzfx` (Prism 5 and newer), `.prism` (Prism 10 and newer) | GraphPad Prism |
| `OriginLab project files (opj, opju)...` | `.opj` (the classic format), `.opju` (Origin 2018 and newer) | OriginLab Origin |

The project is read without the program, and what it holds is turned
into a graph of APlot:

* every **data table** of Prism and every **worksheet** of Origin becomes
  a **sheet** with the same name, its X column first - the long names
  and units of Origin are the column names (`Voltage (V)`), the
  sub-columns of Prism (replicates, mean and SD, ...) columns of their
  own, with a `(mean)` column after replicates; the dates of Origin
  become dates of the sheet (see `Dates`), drawn on a time axis;
* every **graph** becomes a **diagram**: the curves, drawn as in the
  project (line, scatter, line + symbol, bars) in their colours, line
  styles and symbols, the legend texts, the axis titles, the ranges
  and the tick spacing of the axes, linear or logarithmic, and the free
  text labels as text boxes.  An Origin graph of two layers laid over
  each other gets the second layer as its right Y axis; a Prism graph of
  mean and SD data is drawn with error bars.  The first six diagrams are
  put on the screen; the others of a larger project wait, closed, in the
  `Window` menu (`Open All Closed Diagrams` brings them all).

A diagram draws from **the sheets it was made from** whenever these
sheets belong to that graph alone and its curves are drawn against their
first column: the sheets are glued together (`Plot with previous tab`),
and the columns the graph does not show are left unticked - so editing a
number changes the diagram.  A graph whose sheets are shared with
another graph - or whose sheets cannot be matched up row by row, because
an X value comes twice in them (the cycles of a voltammogram) - gets a
sheet of its own, named after the graph, with copies of the columns it
draws: the curves of every X column one block of rows after the other.

On an empty window the project takes its place as a **new graph**: the
title bar shows the name of the project, and `Save` asks for the name of
the `.aplt` file - the file of the other program is never written to.
When the window already holds work, the sheets and diagrams of the
project are added beside it.  A `.pzfx`, `.prism`, `.opj` or `.opju`
file dropped onto the window, opened from the Finder or given on the
command line (`aplot.py project.opju`) is imported the same way.

What does not come over: the analyses of Prism (their result tables
come as sheets, a fitted curve as a curve where its points are stored in
the file), the matrices, 3D and contour plots of Origin, error bars of
Origin and the finer points of the look (fonts, symbol sizes, page
layout).  The readers are `prism_read.py` and `opj_read.py`, written
into `aplot.py` (`EMBEDDED_READERS`) so that APlot stays one file; both
formats were worked out from real files, as neither program describes
them.  The readers are kept on their own beside the APlot folder
(`../prism_read`, `../opj_read`); after a change of one of them,
`python3 packaging/embed_readers.py` writes them into `aplot.py` again
(`--check` only says whether they differ).

### Exporting the diagram

* **Export figure (image)...** (`Cmd/Ctrl+E`) is the same as the save
  button of the toolbar: a picture in any format matplotlib can write, and
  the control points of a selected object are never on it.  What is written
  is the **graph, not the whole page** - the page is cut down to what is
  drawn on it, with a little air around that, exactly as `Copy figure to
  the clipboard` does, so the two ways out of the program give the same
  picture.  The **zoom of the view** never reaches the file either: a
  picture is always of the page at the resolution the settings give it.
* **Copy figure to the clipboard** (`Cmd/Ctrl+C` in the diagram window,
  with nothing selected) puts a 200 dpi picture on the clipboard, ready to
  be pasted into a text editor, a presentation or an e-mail.  Tick
  **`Transparent around the axes`** in `Frame and origin` and that picture
  has **no background at all** - it drops onto a coloured slide without a
  white box around it.  Both switches of that section are carried into the
  picture: the plot area and the paper around it, each on its own.  With an
  object **selected**, the same key copies that object instead, as before -
  so both uses of `Cmd/Ctrl+C` live side by side.  If the system has no
  tool for pictures on the clipboard, the program says where it wrote the
  file instead.
* **Export as matplotlib script...** (`Shift+Cmd/Ctrl+E`) writes a
  **stand-alone Python program** that draws the very same diagram.  It
  needs nothing but numpy and matplotlib: the data is written into the file
  as plain lists, and so is everything else - the two or three axes with
  their ranges, ticks, colours and grids, the frame, every curve with its
  style and its filled area, the legend boxes at their places, the title
  with its dragged position, the text boxes, the drawings and the arrows.
  Run it with `python3 diagram.py`, change a number, and it is a diagram of
  your own; the last line is a commented-out `savefig` for a batch run.

An `.aplt` file is a **ZIP container**, the way the files of an office
suite are.  Renamed to `.zip` it opens in any archive program, and inside
there are four entries:

| Entry | What it is |
| --- | --- |
| `mimetype` | The words `application/x-aplot`.  It is the very first entry and is stored uncompressed, so a program can tell what the file is from its first bytes. |
| `document.json` | The data and every diagram: a readable JSON document (described below). |
| `Thumbnails/thumbnail.png` | A picture of the **first** diagram, about 2048 pixels along its longer side, for the file managers (and for anyone who opens the container).  It is stored uncompressed, so a viewer can read it without unpacking anything. |
| `Thumbnails/preview.pdf` | **Every** diagram of the graph, one page each, in the order of the windows: what the Space bar shows on a Mac and in GNOME Files, and `Preview all graphs` on Linux.  It is stored uncompressed too. |

**The picture** shows the first diagram of the file - the first one
opened, and the first page of the PDF - whichever window happens to be in
front when the graph is saved, so the icon of a file does not change by
itself.  It is cut out of the page with a little air around it, exactly as
`Copy figure` does.  Its paper is the colour chosen `Around the axes` in `Frame and
origin`, or **white** when that is transparent: a file manager draws the
picture on its own background, light or dark, so it is never transparent.
The selection marks are never on it.  A graph saved with no diagram open
has no picture; a picture that cannot be drawn for any reason leaves the
data and the diagrams saved all the same.

**The PDF** has one page for each diagram, cut out and coloured the same
way.  Its pages stay drawings - lines and letters, not pixels - so they
are sharp at any zoom, and a diagram is usually only some 20-60 KB of
it.  A diagram that cannot be drawn is left out of it, and the rest are
still there.

The picture is what a file manager needs to show the graph instead of a
blank page.  The file managers do not look into an unknown container by
themselves: a small viewer extension on macOS (inside the APlot of the
`.dmg`, or from the `APlotQuickLook` folder, see `The picture of the graph in the Finder`), a thumbnailer entry
on Linux (installed with APlot, see `The graph files on a
Linux desktop`) or a thumbnail handler on Windows has to be installed, and each of
them only has to copy this one picture out.  It is drawn 2048 pixels
along its longer side: the Space bar preview shows it 1024 points wide -
far larger than an icon - and it is still sharp there on a Retina screen.
That makes a graph file some 200 KB larger than its data alone (and the
PDF a few tens of KB for each diagram), and saving takes a fraction of a
second longer.

The file is written next to its final place and only then put there, so a
save that fails half way never leaves a broken graph behind.

**Older files** - every `.aplt` written before the container came in is a
plain JSON file - open exactly as before.  Saving such a graph again
writes the new kind.  A file that is neither is refused with a message.

Besides the table, `document.json` stores for each open diagram:

* the curves with their colour, line style and width, marker type, size,
  fill and edge colour, edge width, visibility, legend text, the position,
  corner, font, frame and background of their own legend box, and the
  settings of the filled area under the curve,
* the title with its font size, colour and distance, the dragged positions
  of the title and of both axis labels, and the visibility, starting
  corner, default font size and colour of the legend boxes,
* both axes: label, the size, colour and distance of the label and of the
  numbers, automatic or fixed range, step, number of minor ticks, and the
  grid settings of the axis,
* the frame: style, thickness, colour, major and minor tick length, the
  background of the plot area and of the window, and the size and origin of
  the axes inside the window,
* every text box with its text, position, angle, font, frame and background,
* every drawn object with its shape, position, size, angle, line and fill,
* every arrow with its head type and size, tip, tail, line and colour,
* the figure size, resolution and zoom, the size and the place of the
  window, and which point of the page was in the **middle of the window**
  (`view`).

Loading an `.aplt` file replaces the table and the diagrams of the graph,
then reopens the saved ones exactly as they were saved (a diagram saved
closed stays closed, in the `Window` menu): each window
at its size and place (fitted to the screen if that is smaller), at the
same zoom and **scrolled to the same point of the page**.  A window is only
shown once it has all of that, so it appears right there instead of first
somewhere else.  On a smaller window the same point of the page is put in
its middle.  Moving, resizing or scrolling a window is not an edit of the
graph - nothing asks to be saved for it - but it is written into the file
with the next `Save`, and `Undo` never moves or scrolls a window.

### Data files with any separator

`Import data` reads `.csv`, `.txt`, `.dat`, `.tsv` and `.asc` files (and
anything else, with `All files`).  Nothing has to be prepared by hand:

* the **separator** is recognised from the first lines of the file, in this
  order: tabulator, semicolon, `|`, comma, then one or more spaces.  It is
  accepted when it gives the same number of values in most of the lines, so
  a `;` separated file lands in as many columns as it has values;
* the **decimal sign** is recognised too: numbers written as `1,5` (with no
  dotted numbers in the file) are read as decimal comma, and then the comma
  is never taken for a separator;
* **comment and header lines** at the top starting with `#`, `%`, `!` or
  `//` are skipped, and empty lines are ignored everywhere;
* the **column names** come from the first line when it is not numeric;
  otherwise the columns are named `X`, `Y1`, `Y2`, ... automatically;
* **UTF-8** and Latin-1 files are both read, and a line with a wrong number
  of values is left out with a warning instead of stopping the reading.

The title bar of the spreadsheet window shows the file name together with
what was recognised, for example
`APlot - Meas057_Acquisition_Spectrum.csv  [semicolon separated, decimal
'.', 1296 rows x 3 columns]`.

If a file is unusual, the recognition can be overridden in the settings:
`Field separator` accepts `auto`, `comma`, `semicolon`, `tab`, `space` or
`|`, and `Decimal sign` accepts `auto`, `.` or `,`.  These settings are also
used when a data file is written.


### APlot from a program

A Python program can make a graph with APlot without opening a window:

```python
import sys
sys.path.insert(0, "/path/to/the/folder/of/aplot.py")
import aplot

graph = aplot.Graph(table, style="line")    # a DataFrame, a dict of columns
d = graph.diagram()                          # or a 2-D array; first column = X
d.title("")
d.axis("x", label="Wavelength (nm)", range=(1260, 1360))
d.axis("y", label="Transmission", range=(0, 1), step=0.2)
d.curve("TE0", color="#1f77b4", width=2)
d.curve("fit", linestyle="dashed", legend=False)
d.legend(position="outside right")
graph.save("spectra.aplt")                   # opens in APlot as it was made
graph.export("spectra.pdf")                  # PDF, PNG, SVG... from the ending
```

**What a graph of a program is.**  It is an `.aplt` document - the sheets
and, for every diagram, everything the diagram window keeps of its look -
and APlot itself draws it, in a copy of the program whose windows are
never shown.  `save` and `export` are the very `Save graph` and `Export
figure` of the menu, so the picture is the one the program would write,
and the `.aplt` file opens and can be edited in APlot as if it had been
made by hand.

| Call | What it does |
| --- | --- |
| `aplot.Graph(table, style="line", sheet="Data 1", settings="defaults")` | A graph of a table with one diagram of a plot style (`line`, `line_symbol`, `scatter`, `bar`, `pcolor`, `contour`, ... - the codes of the Plot button). |
| `aplot.Graph.open("graph.aplt")` | A saved graph. |
| `graph.data = table`, `graph.set_data(table, sheet=0, allow_missing=False)` | New numbers; every diagram keeps its look, as `Update plot` does.  The curves are matched to the columns by name; a drawn column that is missing is an error unless `allow_missing`. |
| `graph.diagram(0)`, `graph.diagrams`, `graph.add_diagram("scatter")` | A diagram to change, all of them, one more. |
| `graph.save("x.aplt")`, `graph.export("x.png", dpi=300)` | The graph file; the pictures (several diagrams give `x_1.png`, `x_2.png`, ...). |
| `d.title(text, size, color)` | The title. |
| `d.axis("x" / "y" / "y2", label, range=(low, high) or "auto", step, minor, scale, grid, tick_labels, tick_rotation, ...)` | An axis.  `tick_labels` writes texts at chosen ticks instead of the numbers: `(position, text)` pairs, or the texts alone for the positions 1, 2, 3 ... (a bar per row); `[]` gives the numbers back.  `tick_rotation` turns the numbers or the texts, in degrees (90 stands them upright). |
| `d.curve(column, label, legend, color, width, linestyle, marker, markersize, style, axis, visible, bar, ...)` | A curve; `legend=False` takes its legend box away, `style` gives it a plot style of its own (symbols among lines), `axis="right"` puts it on the right Y axis.  `color` colours the bars of a bar chart or a histogram too; `bar={"width": 0.6, "alpha": 0.5, ...}` sets the bar settings (`width`, `color`, `alpha`, `edgecolor`, `edgewidth`, `hatch`). |
| `d.surface(column, style, cmap, range, colorbar, bar_label, shading, levels, color, ...)` | The colour scale of a colour surface, contour plot, streamplot or 3D style; `color` draws contour lines, streamlines or 3D points in one colour. |
| `d.legend(visible, position, size, step)` | The legend boxes, stacked from a corner (`"upper right"`, ...) or `"outside right"` of the plot area. |
| `d.page(width, height, dpi)` | The page in cm. |
| `d.state` | Everything else of the diagram, as it is written into the `.aplt` file. |

**Your settings stay yours.**  A program draws with the built-in settings
of APlot, so a script makes the same picture on every computer, and it
never reads or changes `~/.aplot/config.json`; `settings="user"` takes
your settings instead, and the path of a settings file takes that one.

**No dialog, a message instead.**  Whatever the program would say in a
window - a file that cannot be read, a column that is not there, a style
that does not exist - comes back as an `aplot.APlotError` with the same
text.  Questions are answered "no", so nothing is overwritten or thrown
away behind the back of the program.

**Where it runs.**  APlot draws with Tk, so it needs a display: on a Mac
and on Windows that is always there, on a Linux server the program runs
under `xvfb-run`.  The hidden APlot is a program of its own, so
`aplot.Graph` cannot be used inside a program that already has a Tk window
(APlot itself, for one) - such a program calls `aplot.py --template`
instead.

**With `matplotlib.pyplot` in the same script.**  Importing `aplot` leaves
the matplotlib backend of the script as it is (APlot draws without
pyplot), so pyplot and `aplot.Graph` figures may come in any order.  A
pyplot figure open in a **Tk window** (the `TkAgg` backend) is a Tk window
of the program, though: close it (`plt.close(fig)`) before `aplot.Graph`
starts - or draw the pyplot figures with `matplotlib.use("Agg")`, which
opens no window at all.

### Pictures from the command line

The same without writing a program:

    python3 aplot.py --export GRAPH.aplt ... [--out PATH] [--format pdf] [--dpi N]
    python3 aplot.py --template STYLE.aplt DATA.csv ... [--out PATH] [--format pdf]
                     [--dpi N] [--save-graph] [--allow-missing]

* `--export` writes the picture of every diagram of saved graphs: next to
  each graph, into the folder `PATH`, or - for one graph - into the file
  `PATH`.  A graph of several diagrams gives `NAME_1.pdf`, `NAME_2.pdf`, ...
* `--template` draws the numbers of each data file with the look of the
  graph `STYLE.aplt`: one picture each, named after the data file, and with
  `--save-graph` an `.aplt` file each too.  The data files are read as by
  `Import data`; the curves are matched to the columns by name, and
  `--allow-missing` leaves out a curve whose column a file does not have.
  This is the way to draw the results of every new run of a measurement
  or a simulation the same way: style one graph in APlot, save it, and
  let the script of the measurement call `--template`.
* Every file written is printed on a line of its own.  A file that fails
  is reported on stderr and the others are still done; the exit code is
  0 when everything was done, 1 when a file failed and 2 when the command
  line itself is wrong.
* `--settings user` draws new curves with your settings instead of the
  built-in ones.

### Export as APlot script and Batch export from template

Two commands of the `File` menu bring the same to the windows:

* **Export as APlot script...** writes the whole graph - every sheet and
  every diagram - as a Python program that draws it again with
  `aplot.Graph`.  Its numbers and the main settings of each diagram (the
  title, the axes, the curves, the legend) are written out to be changed;
  everything else is kept in `LOOK`, the graph as APlot stores it.  Run it
  with `python3 NAME_aplot.py`: it writes `NAME.aplt` and `NAME.pdf` next
  to itself, the same picture as the diagram on the screen.  Put other
  numbers in - `graph.set_data(pd.read_csv("run.csv"))` - and the look
  stays.  Unlike `Export as matplotlib script`, the program makes an APlot
  graph again, which opens and can be edited in APlot.
* **Batch export from template...** opens a window where data files are
  added (`Add...`), a folder for the pictures is chosen (empty: next to
  each data file), the format and the resolution are set, and `Run` draws
  each file with the look of **this graph** - as it is on the screen,
  saved or not - or of **a graph file**.  `Save a graph (.aplt) for each
  file too` and `Leave out the curves whose column a file does not have`
  are the two switches of `--template`, which does the work beside the
  program: the graph on the screen is not touched, and the window stays
  usable while the pictures are made.  The files written and the problems
  are listed in the window.


## 5. Settings

The **gear** at the right end of the toolbar, `Settings...` in the `APlot`
menu, or `Cmd+,` in the application menu on macOS.  The values are written to

    ~/.aplot/config.json

and are read again at every start.  `Restore defaults` puts back the
built-in values.

Settings that belong together stand **side by side on one line** - the width
and the height of the figure, the style and the width of the line, the size
and the edge width of the marker, the colour and the opacity of the fill -
and the boxes are only as wide as what goes into them: a number needs far
less room than a title.

| Tab | Contents |
| --- | --- |
| Windows | Start size of the main window and of the diagram windows, whether the property windows stay above the diagram, and the size of the text in the windows (85 % on a Mac, 100 % elsewhere). |
| Spreadsheet | Number of rows and column names at start, column width, font size, automatic row adding. |
| Plot | **Page size** (the size of the diagram itself - see `The page`) and resolution, the title pattern (`{y} vs {x}` by default - `"Data vs x"` when no axis labels are given, exchanging `Data` with the Y label and `x` with the X label), default Y label, default line style and width, the marker of the first curve and whether every curve gets a different one, marker size and edge width, hollow markers, legend visibility, starting corner, frame and background of the legend boxes, the default fill under the curves (colour, opacity, pattern, baseline), whether the axes of a new diagram begin and end on a tick (`Axes begin and end on a tick`, on - see `Axes properties`), and whether open diagrams update automatically when the sheet changes (`Auto` switch beside `Update`, on). |
| Fonts | **The font of the diagrams** (first line), then the size and colour of the title, the axis labels, the axis numbers and the legend boxes, and the starting distance (in pixels) of the title, the axis labels and the axis numbers. |
| Grid | Default grid: major and minor lines, colour, style, width, number of minor ticks. |
| Frame | Default frame style, thickness, colour, tick lengths, background colours, and the default size and origin of the axes (as fractions of the page). |
| Text boxes | Font size and colour, frame and background of the text boxes added with the **T** button. |
| Drawings | The shape the drawing tool starts with, and the line style, thickness, colour, fill colour and opacity of new objects. |
| Arrows | The head type the arrow tool starts with, whether new arrows have heads at both ends (`Arrow heads at`), the head size in pixels, and the line style, thickness and colour of new arrows. |
| Data files | Field separator and decimal sign of text data files (`auto` recognises them). |
| Updates | Whether APlot looks for a new version on GitHub once a week, at the start (see `Updates`). |
| Questions | Whether APlot asks before deleting rows and before deleting columns - each can be switched off in its own question window too (see `Questions that can be switched off`) - and what to do when a `.aplt` graph file is dropped onto a window that already holds another graph (`Ask every time`, `Open in new window`, `Add to current graph (merge)`, or `Replace current graph`). |

Window sizes and plot defaults are used by windows opened after saving;
diagrams that are already open keep their settings.

### The font of the diagrams

The first line of the `Fonts` tab is a list of **every font this computer
has**.  Whatever is chosen there is used for the whole diagram - the title,
the axis labels, the numbers on the axes, the legend boxes, the text boxes,
the names on a pie - and, unlike the other settings, it reaches the diagrams
that are **already open** as well, so the effect can be seen at once.

* The starting value is the font the program was drawing with anyway
  (`DejaVu Sans`, which comes with matplotlib), so nothing changes until
  another one is chosen.
* The font is written into the `.aplt` file with the rest of the diagram,
  so a graph opens with the font it was saved with even on a computer whose
  setting says something else.
* The **exported matplotlib program** sets the same font in its first lines,
  so the picture it draws matches the one on the screen.
* A font that this computer does not have is quietly ignored and the usual
  one is kept.


## 6. Typical workflow

1. `Random data` (File menu), `Import data` or type the numbers by hand.
   Untick the columns that should not be drawn.
2. Rename the columns by clicking their headings - these names become the
   legend texts and the X axis label.
3. `Plot`.
4. Click the curves, and click the labels and the axes twice, until the
   diagram looks right,
   and drag the legend boxes where they do not cover the data.  Add text
   boxes, drawings and arrows to point out what matters - style one of them
   and copy it (`Ctrl/Cmd+C`, `Ctrl/Cmd+V`) instead of building the next
   one from the beginning.
5. Correct or extend the data in the table and press `Update plot`; the
   diagram keeps its appearance and only the values change.  Emptying a
   block of cells (select it, `Delete`) breaks the curves there, so a
   measurement can be shown in separate pieces.
6. `Save graph (.aplt)` to be able to continue later, or the save button of
   the Matplotlib toolbar to export a PNG/PDF image.


## 7. Notes

* On macOS the first (bold) menu is named after the running program.  APlot
  renames it to "APlot" through the Cocoa bundle information, which needs
  pyobjc: `python3 -m pip install pyobjc-framework-Cocoa`.  Without it the menu keeps
  the name of the Python interpreter; everything else works the same way.
* Every empty cell (or a cell that is not a number) breaks the curve at
  that point - an empty Y cell, an empty X cell and an empty row alike.
  The points on the two sides of the gap are never connected.
* A curve whose line style AND marker are both "None" is invisible and can
  no longer be clicked; reach it again through its legend box.
* The keyboard follows the click: the diagram takes it on every click in
  the plot area (this is done by Tk itself, not through matplotlib's event
  loop, so it is not lost when a property window has been used), and a
  property window gives it back to the diagram when it is closed.
* A curve whose properties are needed is clicked once; everything else
  needs two clicks, because the first one selects it.  This is what makes
  moving, copying and the arrow keys possible on all of those objects.
* The three tools of the toolbar (**T**, the shape and the arrow button)
  are exclusive: arming one cancels the others, and `Esc` cancels all of
  them.
* A legend box can be dragged outside the axes area (for example beside the
  diagram); `Reset positions` brings every box back.
