#!/usr/bin/env python3
"""Write the project readers into aplot.py again (`EMBEDDED_READERS`).

`File > Import other projects` reads GraphPad Prism and OriginLab Origin
projects with prism_read.py and opj_read.py.  They are kept on their own,
beside the APlot folder (../prism_read/prism_read.py and
../opj_read/opj_read.py), and their text is written into aplot.py so that
APlot stays one file.  After a change of a reader:

    python3 packaging/embed_readers.py            # from the APlot folder
    python3 packaging/embed_readers.py --check    # only say whether they differ

Other places of the readers can be given: --opj PATH, --prism PATH.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# the readers hold no ''' : the first one closes the last reader, and the block
BLOCK = re.compile(r"^EMBEDDED_READERS = \{\n.*?^''',\n\}\n", re.S | re.M)


def entry(name, source):
    if "'''" in source or source.rstrip("\n").endswith("\\"):
        raise SystemExit(f"{name}: the text cannot be kept in r'''...''' "
                         "(it holds ''' or ends with a backslash)")
    return f"    \"{name}\": r'''{source.rstrip(chr(10))}\n''',\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--opj", default=ROOT.parent / "opj_read" / "opj_read.py")
    parser.add_argument("--prism", default=ROOT.parent / "prism_read" / "prism_read.py")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    program = ROOT / "aplot.py"
    text = program.read_text(encoding="utf-8")
    found = BLOCK.search(text)
    if found is None:
        raise SystemExit("aplot.py has no EMBEDDED_READERS block")
    block = "EMBEDDED_READERS = {\n" + "".join(
        entry(name, Path(path).read_text(encoding="utf-8"))
        for name, path in (("opj_read", args.opj), ("prism_read", args.prism))) + "}\n"
    if found.group(0) == block:
        print("the readers in aplot.py are up to date")
        return 0
    if args.check:
        print("the readers in aplot.py differ from", args.opj, "and/or", args.prism)
        return 1
    program.write_text(text[:found.start()] + block + text[found.end():],
                       encoding="utf-8")
    print("aplot.py: the readers were written in again")
    return 0


if __name__ == "__main__":
    sys.exit(main())
