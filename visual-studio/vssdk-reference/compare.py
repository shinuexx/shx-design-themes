#!/usr/bin/env python3
"""Compares manifest.json and catalog.json of the VSIX build.py made with those of the reference VSIX the real
VSSDK build tools packed from the same manifest and payload (ShX.Reference.csproj).

    python vssdk-reference/compare.py dist/ShX-Theme-VisualStudio-<version>.vsix vssdk-reference/work/bin/reference.vsix

Fails when the reference has a key ours lacks (that is how a missing "sdk" marker shows), or when a key that is
not build-specific (ids, sizes, file names, the random extension folder) has a different value.
"""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path
from typing import Any

FILES = ("manifest.json", "catalog.json")
# Values that legitimately differ: the random install folder VSSDK picks, sizes, hashes, the payload file name.
VARIABLE = ("extensionDir", "installSizes", "size", "sha256", "fileName", "files")


def flatten(value: Any, path: str = "") -> dict[str, Any]:
    """{'packages[].id': ..., ...}: leaf values by key path, list items merged under []."""
    out: dict[str, Any] = {}
    if isinstance(value, dict):
        for key, item in value.items():
            out.update(flatten(item, f"{path}.{key}" if path else key))
    elif isinstance(value, list):
        for item in value:
            for key, leaf in flatten(item, f"{path}[]").items():
                out.setdefault(key, [])
                out[key].append(leaf)
        if not value:
            out[f"{path}[]"] = []
    else:
        out[path] = value
    return out


def variable(path: str) -> bool:
    return any(part.rstrip("[]") in VARIABLE for part in path.split("."))


def main(ours_path: Path, reference_path: Path) -> int:
    problems = []
    with zipfile.ZipFile(ours_path) as ours_zip, zipfile.ZipFile(reference_path) as ref_zip:
        for name in FILES:
            ours = json.loads(ours_zip.read(name))
            ref = json.loads(ref_zip.read(name))
            print(f"=== {name} (VSSDK) ===\n{json.dumps(ref, indent=2)}\n=== {name} (build.py) ===\n"
                  f"{json.dumps(ours, indent=2)}\n")
            flat_ours, flat_ref = flatten(ours), flatten(ref)
            for path in sorted(flat_ref):
                if path not in flat_ours:
                    problems.append(f"{name}: VSSDK writes {path} = {json.dumps(flat_ref[path])}, build.py does not")
                elif not variable(path) and flat_ours[path] != flat_ref[path]:
                    problems.append(f"{name}: {path} is {json.dumps(flat_ours[path])} in build.py's VSIX, "
                                    f"{json.dumps(flat_ref[path])} in VSSDK's")
            for path in sorted(set(flat_ours) - set(flat_ref)):
                print(f"note: {name}: only build.py writes {path}")
        print("VSSDK VSIX entries:", sorted(ref_zip.namelist()))
        print("build.py VSIX entries:", sorted(ours_zip.namelist()))
    if problems:
        print("\nbuild.py's VSIX differs from what the VSSDK build tools produce:\n  " + "\n  ".join(problems))
        return 1
    print("manifest.json and catalog.json match the VSSDK build tools.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
