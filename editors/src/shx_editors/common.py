"""What every editor theme shares: the evaluated palette, the editor colours, contrast checks, packaging.

The palette is evaluated by the Python implementation the Visual Studio build and palette/resolve.py
use (visual-studio/src/shx_theme/palette.py, standard library only): one Python evaluator in the
repository, checked against palette/shx.resolved.json like the Node and Kotlin ones.
"""

from __future__ import annotations

import io
import json
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Iterable

if TYPE_CHECKING:
    from .buildinfo import BuildInfo

PROJECT = Path(__file__).resolve().parents[2]
REPO = PROJECT.parent
PALETTE_SRC = REPO / "visual-studio" / "src"
if str(PALETTE_SRC) not in sys.path:
    sys.path.insert(0, str(PALETTE_SRC))

from shx_theme.palette import (ANSI_NAMES, BLACK, CONTRAST, GOLDEN_FILE, PALETTE_FILE, RESOLVED,  # noqa: E402
                               SHX, WHITE, Color)

# The palette module, an input of every package (hashed into SOURCE_HASH).
PALETTE_MODULE = PALETTE_SRC / "shx_theme" / "palette.py"
DATA = PROJECT / "data"

# Syntax colours by role (palette/shx.json, "syntax"): X["keyword"], X["brace"] is a tuple of three.
X = RESOLVED.syntax
# The 16 terminal colours in ANSI order (palette/shx.json, "ansi").
ANSI = RESOLVED.ansi


@dataclass(frozen=True)
class Ui:
    """Editor colours common to all targets, as in the VS Code and JetBrains themes: terminal-black code
    surfaces, #111827 panels, navy chrome. Translucent overlays come in two forms: ``*_a`` keeps the alpha
    for editors that blend, the plain name is flattened over the code background for those that do not."""

    chrome: Color          # title bars, window frame, status bar
    panel: Color           # side bars, tab strips, popups, menus
    raised: Color          # inputs, hovered rows, the active tab of a strip
    code: Color            # editor, terminal and console background
    text: Color            # default foreground
    muted: Color           # secondary text
    faint: Color           # tertiary text, comments
    dim: Color             # line numbers, whitespace glyphs
    border: Color          # opaque hairline
    line_highlight: Color  # current line
    cursor: Color
    line_number_active: Color
    selection_a: Color
    selection: Color
    inactive_selection_a: Color
    inactive_selection: Color
    find_match_a: Color
    find_match: Color
    find_highlight_a: Color
    find_highlight: Color
    word_highlight_a: Color
    word_highlight: Color
    bracket_match_a: Color
    bracket_match: Color
    whitespace: Color
    indent_guide: Color
    indent_guide_active: Color
    added: Color
    modified: Color
    deleted: Color
    added_bg: Color        # diff line tints
    deleted_bg: Color
    modified_bg: Color
    error: Color
    warning: Color
    info: Color
    hint: Color
    link: Color


def _ui() -> Ui:
    p = SHX
    code = p.terminal

    def flat(c: Color) -> Color:
        return c.over(code)

    return Ui(
        chrome=p.bg,
        panel=p.surface,
        raised=p.surface2,
        code=code,
        text=X["text"],
        muted=p.muted,
        faint=p.faint,
        dim=p.dim,
        border=p.border_solid,
        line_highlight=p.surface.mix(code, 0.55),
        cursor=p.primary,
        line_number_active=p.primary,
        selection_a=p.primary.alpha(0.3),
        selection=flat(p.primary.alpha(0.3)),
        inactive_selection_a=p.muted.alpha(0.18),
        inactive_selection=flat(p.muted.alpha(0.18)),
        find_match_a=p.warning.alpha(0.35),
        find_match=flat(p.warning.alpha(0.35)),
        find_highlight_a=p.warning.alpha(0.16),
        find_highlight=flat(p.warning.alpha(0.16)),
        word_highlight_a=p.primary.alpha(0.18),
        word_highlight=flat(p.primary.alpha(0.18)),
        bracket_match_a=p.primary.alpha(0.22),
        bracket_match=flat(p.primary.alpha(0.22)),
        whitespace=p.surface3,
        indent_guide=p.surface2,
        indent_guide_active=flat(p.muted.alpha(0.35)),
        added=p.success,
        modified=p.primary,
        deleted=p.danger,
        added_bg=flat(p.success.alpha(0.18)),
        deleted_bg=flat(p.danger.alpha(0.18)),
        modified_bg=flat(p.primary.alpha(0.14)),
        error=p.danger,
        warning=p.warning,
        info=p.primary,
        hint=p.muted,
        link=p.primary,
    )


UI = _ui()


def check_golden() -> None:
    """The evaluated palette must equal palette/shx.resolved.json, as in every other build."""
    golden = json.loads(GOLDEN_FILE.read_text(encoding="utf-8"))
    if RESOLVED.as_json() != golden:
        raise SystemExit(f"{PALETTE_FILE.name} evaluates differently from {GOLDEN_FILE.name}: "
                         "run python3 palette/resolve.py after changing the palette")
    if list(ANSI) != list(ANSI_NAMES):
        raise SystemExit(f"{PALETTE_FILE.name}: the \"ansi\" section must list the 16 terminal colours")


class Contrast:
    """Collects foreground/background pairs and checks them against the palette's thresholds: text and syntax
    colours at least ``CONTRAST["text"]`` (4.5:1, WCAG AA), de-emphasised text (comments, line numbers) at
    least ``CONTRAST["deemphasised"]`` (3:1, a deliberate exception below AA)."""

    def __init__(self) -> None:
        self.pairs: list[tuple[str, Color, Color, str]] = []

    def text(self, label: str, fg: Color, bg: Color) -> None:
        self.pairs.append((label, fg, bg, "text"))

    def deemphasised(self, label: str, fg: Color, bg: Color) -> None:
        self.pairs.append((label, fg, bg, "deemphasised"))

    def check(self, target: str) -> str:
        failures = []
        for label, fg, bg, kind in self.pairs:
            solid_bg = bg if bg.a == 255 else bg.over(UI.code)
            solid_fg = fg if fg.a == 255 else fg.over(solid_bg)
            ratio = solid_fg.contrast(solid_bg)
            if ratio < CONTRAST[kind]:
                failures.append(f"{label}: {ratio:.2f} < {CONTRAST[kind]}")
        if failures:
            raise SystemExit(f"{target}: contrast check failed:\n  " + "\n  ".join(failures))
        n_text = sum(1 for p in self.pairs if p[3] == "text")
        return (f"contrast OK ({n_text} text and syntax pairs >= {CONTRAST['text']:g}:1, "
                f"{len(self.pairs) - n_text} de-emphasised >= {CONTRAST['deemphasised']:g}:1)")


def load_data(name: str) -> dict:
    """data/<name>.json: identifiers extracted from the editors' own sources by scripts/update_data.py."""
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


def zip_bytes(files: dict[str, bytes], stamp: tuple[int, int, int, int, int, int]) -> bytes:
    """A reproducible zip: sorted entries, one timestamp, fixed permissions."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=stamp)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            info.create_system = 3  # Unix, so the permissions above apply
            zf.writestr(info, files[name])
    return buffer.getvalue()


def zip_stamp(info: "BuildInfo") -> tuple[int, int, int, int, int, int]:
    """The commit time (UTC) as a zip timestamp, so a rebuild of a commit gives the same bytes."""
    if not info.commit_time:
        return (2026, 1, 1, 0, 0, 0)
    d, t = info.commit_time[:19].split("T")
    y, mo, da = (int(x) for x in d.split("-"))
    h, mi, se = (int(x) for x in t.split(":"))
    return (y, mo, da, h, mi, se)


# ---------------------------------------------------------------------------------------------
# xterm 256-colour approximation, for terminals without true colour (Vim's cterm colours)
# ---------------------------------------------------------------------------------------------

_CUBE = (0, 95, 135, 175, 215, 255)


def _xterm_table() -> list[tuple[int, int, int]]:
    table = []
    for r in _CUBE:
        for g in _CUBE:
            for b in _CUBE:
                table.append((r, g, b))
    table += [(8 + 10 * i,) * 3 for i in range(24)]  # type: ignore[misc]
    return table


_XTERM = _xterm_table()


def xterm256(c: Color) -> int:
    """The nearest colour of the xterm 6x6x6 cube or grey ramp (indices 16-255; 0-15 depend on the terminal)."""
    def dist(rgb: tuple[int, int, int]) -> float:
        # Weighted Euclidean distance ("redmean"), a cheap perceptual approximation.
        rm = (c.r + rgb[0]) / 2
        dr, dg, db = c.r - rgb[0], c.g - rgb[1], c.b - rgb[2]
        return (2 + rm / 256) * dr * dr + 4 * dg * dg + (2 + (255 - rm) / 256) * db * db

    best = min(range(len(_XTERM)), key=lambda i: (dist(_XTERM[i]), i))
    return 16 + best


def hex6(c: Color) -> str:
    """#RRGGBB of an opaque colour (alpha is rejected: these formats cannot blend)."""
    if c.a != 255:
        raise ValueError(f"{c.hex_str}: expected an opaque colour")
    return f"#{c.r:02X}{c.g:02X}{c.b:02X}"


def header(info: "BuildInfo", title: str) -> list[str]:
    """The comment at the top of every generated file whose format allows comments."""
    return [f"ShX theme for {title}: ShX Design System v1.0, generated from palette/shx.json by editors/build.py.",
            "Do not edit: change the generator or the palette instead.",
            info.summary(),
            info.repo_url]


def lines(*parts: str | Iterable[str]) -> str:
    """Joins text parts and iterables of lines with LF and a final newline."""
    out: list[str] = []
    for part in parts:
        if isinstance(part, str):
            out.append(part)
        else:
            out.extend(part)
    return "\n".join(out).rstrip("\n") + "\n"
