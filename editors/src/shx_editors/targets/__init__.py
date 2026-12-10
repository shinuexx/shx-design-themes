"""One module per editor. Each builds the files of its package from the palette and checks them."""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from typing import Callable

from ..buildinfo import BuildInfo

Files = dict[str, bytes]

# Target id -> module, in the order of the README.
MODULES = {
    "windows-terminal": "windows_terminal",
    "zed": "zed",
    "sublime-text": "sublime_text",
    "vim": "vim",
    "emacs": "emacs",
    "notepad-plus-plus": "notepad_plus_plus",
    "eclipse": "eclipse",
    "qt-creator": "qt_creator",
}


@dataclass(frozen=True)
class Target:
    id: str             # docs folder (targets/<id>/), build folder (build/<id>/), --only value
    title: str          # the editor's name
    artifact: str       # dist/ShX-Theme-<artifact>-<version>.zip
    folder: str         # the top folder inside the zip
    supports: str       # the editor versions the package targets (BuildInfo TARGETS)
    build: Callable[[BuildInfo], Files]
    check: Callable[[Files], str]  # raises SystemExit on failure; returns a line for the log


def load(ids: list[str] | None = None) -> list[Target]:
    """The targets with the given ids (all of them by default), in README order."""
    unknown = sorted(set(ids or []) - set(MODULES))
    if unknown:
        raise SystemExit(f"Unknown target(s) {', '.join(unknown)}; known: {', '.join(MODULES)}")
    out = []
    for target_id, module in MODULES.items():
        if ids is None or target_id in ids:
            target = importlib.import_module(f"{__name__}.{module}").TARGET
            assert target.id == target_id, f"{module}: TARGET.id is {target.id!r}, expected {target_id!r}"
            out.append(target)
    return out
