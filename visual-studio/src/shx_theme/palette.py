"""ShX Design System v1.0 colour tokens and the small colour maths the theme needs.

This module is the single source of truth for colours. Everything else (the .vstheme, the
compiled .pkgdef and the HTML preview) is generated from it, so a colour change is made here
and nowhere else.
"""

from __future__ import annotations

from dataclasses import dataclass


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
        return Color(self.r, self.g, self.b, _clamp(round(opacity * 255)))

    def over(self, base: Color) -> Color:
        """Composites this colour over an opaque base, giving an opaque colour."""
        t = self.a / 255
        return Color(
            _clamp(round(self.r * t + base.r * (1 - t))),
            _clamp(round(self.g * t + base.g * (1 - t))),
            _clamp(round(self.b * t + base.b * (1 - t))),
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


WHITE = Color(255, 255, 255)
BLACK = Color(0, 0, 0)


@dataclass(frozen=True)
class Palette:
    """ShX Design System v1.0: "dev + dark + neon", dark only."""

    # Surfaces
    bg: Color = Color.hex("#0B1020")
    surface: Color = Color.hex("#111827")
    surface_2: Color = Color.hex("#1F2937")
    surface_3: Color = Color.hex("#243244")
    terminal: Color = Color.hex("#070D18")  # terminal / <pre> background: used for every code surface
    sidebar: Color = Color.hex("#09101D")   # rgba(9,16,29,.88)

    # Text
    text: Color = Color.hex("#E5E7EB")
    muted: Color = Color.hex("#9CA3AF")

    # Accents
    primary: Color = Color.hex("#38BDF8")
    secondary: Color = Color.hex("#A78BFA")
    success: Color = Color.hex("#34D399")
    warning: Color = Color.hex("#FACC15")
    danger: Color = Color.hex("#FB7185")
    highlight: Color = Color.hex("#F472B6")

    # --- Derived tokens (kept here so every derived value has one definition) ---

    @property
    def border(self) -> Color:
        """rgba(156,163,175,.24): the DS hairline border."""
        return self.muted.alpha(0.24)

    @property
    def border_solid(self) -> Color:
        """The hairline border flattened onto the page background."""
        return self.border.over(self.bg)

    @property
    def faint(self) -> Color:
        """Comments, tertiary text: muted pushed towards the code background."""
        return self.muted.mix(self.terminal, 0.68)

    @property
    def dim(self) -> Color:
        """Line numbers and disabled-looking glyphs."""
        return self.muted.mix(self.terminal, 0.58)

    @property
    def teal(self) -> Color:
        """Midpoint of primary and success: operators, terminal cyan."""
        return self.primary.mix(self.success, 0.5)

    @property
    def orange(self) -> Color:
        """Midpoint of warning and danger: variables."""
        return self.warning.mix(self.danger, 0.5)

    def soft(self, accent: Color, weight: float = 0.5) -> Color:
        """A pale variant of an accent (by default blended half-way with the text colour)."""
        return accent.mix(self.text, weight)

    def tint(self, accent: Color, strength: float = 0.12, base: Color | None = None) -> Color:
        """An opaque status tint (DS: accent at .08-.12 over the background)."""
        return accent.mix(base or self.bg, strength)


SHX = Palette()
