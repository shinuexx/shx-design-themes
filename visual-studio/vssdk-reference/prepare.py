#!/usr/bin/env python3
"""Fills the reference project from a VSIX build.py made: its extension.vsixmanifest becomes
source.extension.vsixmanifest, every payload file goes to payload/ (the files VSSDK generates are left out).

    python vssdk-reference/prepare.py dist/ShX-Theme-VisualStudio-<version>.vsix
"""

from __future__ import annotations

import shutil
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GENERATED = {"[Content_Types].xml", "manifest.json", "catalog.json", "extension.vsixmanifest"}


def main(vsix: Path) -> None:
    payload = HERE / "payload"
    shutil.rmtree(payload, ignore_errors=True)
    with zipfile.ZipFile(vsix) as zf:
        (HERE / "source.extension.vsixmanifest").write_bytes(zf.read("extension.vsixmanifest"))
        for name in zf.namelist():
            if name in GENERATED or name.endswith("/"):
                continue
            target = payload / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(zf.read(name))
            print(f"payload/{name}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
