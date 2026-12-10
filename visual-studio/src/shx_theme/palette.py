"""ShX Design System v1.0 colours, read from the shared palette (palette/shx.json).

The palette file is the single source of truth for every theme in the repository; this module
evaluates it with the same colour maths as the VS Code and JetBrains builds (their results are
checked against palette/shx.resolved.json). Everything else (the .vstheme, the compiled .pkgdef
and the HTML preview) is generated from the evaluated palette.
"""

from __future__ import annotations

import json
import keyword
import math
import re
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any, Mapping

PALETTE_FILE = Path(__file__).resolve().parents[3] / "palette" / "shx.json"
GOLDEN_FILE = PALETTE_FILE.with_name("shx.resolved.json")


@dataclass(frozen=True)
class Color:
    """An sRGB colour with 8-bit alpha (255 = opaque)."""

    r: int
    g: int
    b: int
    a: int = 255

    @staticmethod
    def hex(value: str) -> Color:
        """Parses #RRGGBB or #RRGGBBAA (CSS order, alpha last)."""
        v = value.lstrip("#")
        if len(v) not in (6, 8):
            raise ValueError(f"Expected #RRGGBB or #RRGGBBAA, got {value!r}")
        r, g, b = (int(v[i:i + 2], 16) for i in (0, 2, 4))
        a = int(v[6:8], 16) if len(v) == 8 else 255
        return Color(r, g, b, a)

    def alpha(self, opacity: float) -> Color:
        """The same colour with the given opacity (0..1)."""
        return Color(self.r, self.g, self.b, _clamp(_round(opacity * 255)))

    def over(self, base: Color) -> Color:
        """Composites this colour over an opaque base, giving an opaque colour."""
        t = self.a / 255
        return Color(
            _clamp(_round(self.r * t + base.r * (1 - t))),
            _clamp(_round(self.g * t + base.g * (1 - t))),
            _clamp(_round(self.b * t + base.b * (1 - t))),
        )

    def mix(self, other: Color, weight: float) -> Color:
        """Opaque blend: ``weight`` of this colour and ``1 - weight`` of ``other``."""
        return self.alpha(weight).over(other.opaque())

    def opaque(self) -> Color:
        return Color(self.r, self.g, self.b)

    @property
    def argb(self) -> str:
        """AARRGGBB, the order used by .vstheme files."""
        return f"{self.a:02X}{self.r:02X}{self.g:02X}{self.b:02X}"

    @property
    def hex_str(self) -> str:
        """#RRGGBB when opaque, #RRGGBBAA otherwise (the palette file's notation)."""
        alpha = "" if self.a == 255 else f"{self.a:02X}"
        return f"#{self.r:02X}{self.g:02X}{self.b:02X}{alpha}"

    @property
    def css(self) -> str:
        if self.a == 255:
            return f"#{self.r:02X}{self.g:02X}{self.b:02X}"
        return f"rgba({self.r}, {self.g}, {self.b}, {self.a / 255:.3f})"

    def luminance(self) -> float:
        def channel(c: int) -> float:
            s = c / 255
            return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

        return 0.2126 * channel(self.r) + 0.7152 * channel(self.g) + 0.0722 * channel(self.b)

    def contrast(self, other: Color) -> float:
        """WCAG contrast ratio of two opaque colours."""
        hi, lo = sorted((self.luminance(), other.luminance()), reverse=True)
        return (hi + 0.05) / (lo + 0.05)


def _clamp(v: int) -> int:
    return max(0, min(255, v))


def _round(x: float) -> int:
    """Round half up, as JavaScript's Math.round and Kotlin's Math.round do (not banker's rounding)."""
    return math.floor(x + 0.5)


WHITE = Color(255, 255, 255)
BLACK = Color(0, 0, 0)


@dataclass(frozen=True)
class Palette:
    """ShX Design System v1.0: "dev + dark + neon", dark only. Built from palette/shx.json."""

    # Surfaces
    bg: Color
    surface: Color
    surface2: Color
    surface3: Color
    terminal: Color  # terminal / <pre> background: used for every code surface
    sidebar: Color   # rgba(9,16,29,.88)

    # Text
    text: Color
    muted: Color

    # Accents
    primary: Color
    secondary: Color
    success: Color
    warning: Color
    danger: Color
    highlight: Color

    # Derived (formulas in palette/shx.json, "derived")
    border: Color        # rgba(156,163,175,.24): the DS hairline border
    border_solid: Color  # the hairline border flattened onto the page background
    faint: Color         # comments, tertiary text: muted pushed towards the code background
    dim: Color           # line numbers and disabled-looking glyphs
    teal: Color          # midpoint of primary and success: operators, terminal cyan
    orange: Color        # midpoint of warning and danger: variables

    def soft(self, accent: Color, weight: float = 0.5) -> Color:
        """A pale variant of an accent (by default blended half-way with the text colour)."""
        return accent.mix(self.text, weight)

    def tint(self, accent: Color, strength: float = 0.12, base: Color | None = None) -> Color:
        """An opaque status tint (DS: accent at .08-.12 over the background)."""
        return accent.mix(base or self.bg, strength)


# --------------------------------------------------------------------------------------------
# The palette file
# --------------------------------------------------------------------------------------------

Value = Color | tuple[Color, ...]


@dataclass(frozen=True)
class Resolved:
    """palette/shx.json with every expression evaluated, section by section."""

    tokens: dict[str, Color]
    derived: dict[str, Color]
    syntax: dict[str, Value]
    ansi: dict[str, Color]
    contrast: dict[str, float]

    def as_json(self) -> dict[str, Any]:
        """The shape of palette/shx.resolved.json."""
        def out(v: Value) -> Any:
            return [c.hex_str for c in v] if isinstance(v, tuple) else v.hex_str

        return {
            "tokens": {k: out(v) for k, v in self.tokens.items()},
            "derived": {k: out(v) for k, v in self.derived.items()},
            "syntax": {k: out(v) for k, v in self.syntax.items()},
            "ansi": {k: out(v) for k, v in self.ansi.items()},
            "contrast": dict(self.contrast),
        }


# The 16 terminal colours of the "ansi" section, in ANSI order (0-15).
ANSI_NAMES = ("black", "red", "green", "yellow", "blue", "magenta", "cyan", "white",
              "brightBlack", "brightRed", "brightGreen", "brightYellow", "brightBlue", "brightMagenta", "brightCyan",
              "brightWhite")

# Lowest values the palette may set: WCAG AA for text and syntax, and the documented 3:1 exception for
# comments, line numbers and other de-emphasised text. 21:1 is the highest contrast ratio there is.
CONTRAST_FLOORS = {"text": 4.5, "deemphasised": 3.0}
MAX_CONTRAST = 21.0


def _contrast(raw: Any) -> dict[str, float]:
    """Validates the "contrast" section: both thresholds, finite numbers within floor..21, de-emphasised <= text."""
    if not isinstance(raw, Mapping):
        raise ValueError('contrast: must be an object with "text" and "deemphasised"')
    unknown = sorted(set(raw) - set(CONTRAST_FLOORS))
    if unknown:
        raise ValueError(f"contrast: unknown threshold(s) {', '.join(unknown)}")
    out: dict[str, float] = {}
    for name, floor in CONTRAST_FLOORS.items():
        v = raw.get(name)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
            raise ValueError(f"contrast.{name}: must be a number, got {v!r}")
        if not floor <= v <= MAX_CONTRAST:
            raise ValueError(f"contrast.{name}: {v} is outside {floor:g}..{MAX_CONTRAST:g}")
        out[name] = float(v)
    if out["deemphasised"] > out["text"]:
        raise ValueError("contrast.deemphasised must not be higher than contrast.text")
    return out


def resolve(doc: Mapping[str, Any]) -> Resolved:
    """Evaluates the palette document. See palette/README.md for the expression format."""
    scope: dict[str, Color] = {}

    def ev(expr: Any, where: str) -> Value:
        if isinstance(expr, list):
            return tuple(_one(ev(e, where), where) for e in expr)
        if isinstance(expr, str):
            if expr.startswith("#"):
                return Color.hex(expr)
            if expr not in scope:
                raise ValueError(f"{where}: unknown colour {expr!r}")
            return scope[expr]
        if isinstance(expr, dict) and len(expr) == 1:
            (op, args), = expr.items()
            if not isinstance(args, list):
                raise ValueError(f"{where}: arguments of {op!r} must be a list")

            def c(i: int) -> Color:
                if i >= len(args):
                    raise ValueError(f"{where}: {op!r} needs argument {i + 1}")
                return _one(ev(args[i], where), where)

            def num(i: int, default: float | None = None) -> float:
                if i >= len(args):
                    if default is None:
                        raise ValueError(f"{where}: {op!r} needs argument {i + 1}")
                    return default
                if not isinstance(args[i], (int, float)) or isinstance(args[i], bool):
                    raise ValueError(f"{where}: argument {i + 1} of {op!r} must be a number")
                return float(args[i])

            if op == "alpha":
                return c(0).alpha(num(1))
            if op == "over":
                return c(0).over(c(1))
            if op == "opaque":
                return c(0).opaque()
            if op == "mix":
                return c(0).mix(c(1), num(2))
            if op == "soft":
                return c(0).mix(ev("text", where), num(1, 0.5))  # type: ignore[arg-type]
            if op == "tint":
                base = c(2) if len(args) > 2 else ev("bg", where)
                return c(0).mix(base, num(1, 0.12))
            raise ValueError(f"{where}: unknown operation {op!r}")
        raise ValueError(f"{where}: cannot evaluate {expr!r}")

    # "ansi" may be left out (no terminal colours), but when it is there it must list all 16 colours.
    has_ansi = "ansi" in doc
    sections: dict[str, dict[str, Value]] = {}
    for section in ("tokens", "derived", "syntax", "ansi"):
        values: dict[str, Value] = {}
        entries = (doc["ansi"] if has_ansi else {}) if section == "ansi" else doc.get(section)
        if not isinstance(entries, dict):
            if section == "ansi":
                raise ValueError("ansi: must be an object with the 16 terminal colours")
            raise ValueError(f"missing section {section!r}")
        for name, expr in entries.items():
            if section == "tokens" and not (isinstance(expr, str) and expr.startswith("#")):
                raise ValueError(f"tokens.{name}: base tokens must be #RRGGBB literals")
            value = ev(expr, f"{section}.{name}")
            # Everything but syntax roles must be one colour; only tokens and derived colours enter the scope.
            values[name] = value if section == "syntax" else _one(value, f"{section}.{name}")
            if section in ("tokens", "derived"):
                scope[name] = values[name]  # type: ignore[assignment]
        sections[section] = values
    if has_ansi and list(sections["ansi"]) != list(ANSI_NAMES):
        raise ValueError(f"ansi: expected the 16 colours {', '.join(ANSI_NAMES)} in this order")
    contrast = _contrast(doc.get("contrast"))
    return Resolved(sections["tokens"], sections["derived"], sections["syntax"], sections["ansi"],  # type: ignore[arg-type]
                    contrast)


def _one(v: Value, where: str) -> Color:
    if isinstance(v, tuple):
        raise ValueError(f"{where}: expected one colour, got a list")
    return v


def snake_name(name: str) -> str:
    """camelCase palette names to Python attribute names (global -> global_)."""
    s = re.sub(r"([A-Z])", r"_\1", name).lower()
    return s + "_" if keyword.iskeyword(s) else s


def load(path: Path = PALETTE_FILE) -> Resolved:
    return resolve(json.loads(path.read_text(encoding="utf-8")))


def palette_of(resolved: Resolved) -> Palette:
    colors = {snake_name(k): v for k, v in {**resolved.tokens, **resolved.derived}.items()}
    return Palette(**{f.name: colors[f.name] for f in fields(Palette)})  # type: ignore[arg-type]


RESOLVED = load()
SHX = palette_of(RESOLVED)
CONTRAST = RESOLVED.contrast
