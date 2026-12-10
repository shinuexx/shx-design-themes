"""The zip of one editor's package."""

from __future__ import annotations

from pathlib import Path

from .buildinfo import BuildInfo, lf
from .common import zip_bytes, zip_stamp
from .targets import Files, Target

DOCS = ("README.md", "README.pl.md", "CHANGELOG.md")


def package(target: Target, files: Files, info: BuildInfo, docs: Path, licence: Path) -> bytes:
    """The generated files, the editor's README and CHANGELOG from ``docs``, the licence and buildinfo.json, all in
    the target's folder. Files read from disk are packed with LF line endings, the normalisation SOURCE_HASH
    applies, so checkouts with and without core.autocrlf give the same bytes for the same source hash."""
    entries = dict(files)
    for doc in DOCS:
        path = docs / doc
        if not path.is_file():
            raise SystemExit(f"{target.id}/{doc} is missing")
        entries[doc] = lf(path.read_bytes())
    entries["LICENSE"] = lf(licence.read_bytes())
    entries["buildinfo.json"] = info.to_json().encode("utf-8")
    return zip_bytes({f"{target.folder}/{name}": data for name, data in entries.items()}, zip_stamp(info))
