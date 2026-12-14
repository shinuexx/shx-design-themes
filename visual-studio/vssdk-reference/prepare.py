#!/usr/bin/env python3
"""Sets up the reference project in a work folder from a VSIX build.py made: ShX.Reference.csproj, the VSIX's
extension.vsixmanifest as source.extension.vsixmanifest, every payload file at its path in the VSIX, and
payload.props listing them as VSIX content. The files VSSDK generates itself are left out.

    python vssdk-reference/prepare.py dist/ShX-Theme-VisualStudio-<version>.vsix vssdk-reference/work
"""

from __future__ import annotations

import shutil
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import quoteattr

HERE = Path(__file__).resolve().parent
GENERATED = {"[Content_Types].xml", "manifest.json", "catalog.json", "extension.vsixmanifest"}


def main(vsix: Path, work: Path) -> None:
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    shutil.copy2(HERE / "ShX.Reference.csproj", work / "ShX.Reference.csproj")
    items = []
    with zipfile.ZipFile(vsix) as zf:
        (work / "source.extension.vsixmanifest").write_bytes(zf.read("extension.vsixmanifest"))
        for name in zf.namelist():
            if name in GENERATED or name.endswith("/"):
                continue
            target = work / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(zf.read(name))
            include = quoteattr(name.replace("/", "\\"))
            items.append(f"    <Content Include={include}>\n      <IncludeInVSIX>true</IncludeInVSIX>\n    </Content>")
            print(f"payload: {name}")
    (work / "payload.props").write_text(
        '<Project xmlns="http://schemas.microsoft.com/developer/msbuild/2003">\n  <ItemGroup>\n'
        + "\n".join(items) + "\n  </ItemGroup>\n</Project>\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
