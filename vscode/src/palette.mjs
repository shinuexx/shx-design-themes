// ShX Design System v1.0 colour tokens and the colour maths the theme needs.
// Single source of truth for colours: the theme JSON and the HTML preview are generated from it.
// Kept in step with src/shx_theme/palette.py of the Visual Studio theme (shx-vs-theme).

export class Color {
  /** @param {number} r @param {number} g @param {number} b @param {number} [a] 0..255, 255 = opaque */
  constructor(r, g, b, a = 255) {
    this.r = r;
    this.g = g;
    this.b = b;
    this.a = a;
    Object.freeze(this);
  }

  /** Parses #RRGGBB or #RRGGBBAA (alpha last, as in CSS and VS Code themes). */
  static hex(value) {
    const v = value.replace(/^#/, '');
    if (!/^([0-9a-f]{6}|[0-9a-f]{8})$/i.test(v)) throw new Error(`Expected #RRGGBB or #RRGGBBAA, got ${value}`);
    const n = (i) => parseInt(v.slice(i, i + 2), 16);
    return new Color(n(0), n(2), n(4), v.length === 8 ? n(6) : 255);
  }

  /** The same colour with the given opacity (0..1). */
  alpha(opacity) {
    return new Color(this.r, this.g, this.b, clamp(Math.round(opacity * 255)));
  }

  opaque() {
    return new Color(this.r, this.g, this.b);
  }

  /** Composites this colour over an opaque base, giving an opaque colour. */
  over(base) {
    const t = this.a / 255;
    const ch = (c, b) => clamp(Math.round(c * t + b * (1 - t)));
    return new Color(ch(this.r, base.r), ch(this.g, base.g), ch(this.b, base.b));
  }

  /** Opaque blend: `weight` of this colour and `1 - weight` of `other`. */
  mix(other, weight) {
    return this.alpha(weight).over(other.opaque());
  }

  /** #RRGGBB when opaque, #RRGGBBAA otherwise. */
  get hex() {
    const h = (c) => c.toString(16).padStart(2, '0').toUpperCase();
    return `#${h(this.r)}${h(this.g)}${h(this.b)}${this.a === 255 ? '' : h(this.a)}`;
  }

  luminance() {
    const ch = (c) => {
      const s = c / 255;
      return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
    };
    return 0.2126 * ch(this.r) + 0.7152 * ch(this.g) + 0.0722 * ch(this.b);
  }

  /** WCAG contrast ratio of two opaque colours. */
  contrast(other) {
    const [hi, lo] = [this.luminance(), other.luminance()].sort((x, y) => y - x);
    return (hi + 0.05) / (lo + 0.05);
  }
}

const clamp = (v) => Math.max(0, Math.min(255, v));

export const WHITE = new Color(255, 255, 255);
export const BLACK = new Color(0, 0, 0);

/** ShX Design System v1.0: "dev + dark + neon", dark only. */
export const SHX = Object.freeze({
  // Surfaces
  bg: Color.hex('#0B1020'),
  surface: Color.hex('#111827'),
  surface2: Color.hex('#1F2937'),
  surface3: Color.hex('#243244'),
  terminal: Color.hex('#070D18'), // terminal / <pre> background: every code surface
  sidebar: Color.hex('#09101D'), //  rgba(9,16,29,.88)
  // Text
  text: Color.hex('#E5E7EB'),
  muted: Color.hex('#9CA3AF'),
  // Accents
  primary: Color.hex('#38BDF8'),
  secondary: Color.hex('#A78BFA'),
  success: Color.hex('#34D399'),
  warning: Color.hex('#FACC15'),
  danger: Color.hex('#FB7185'),
  highlight: Color.hex('#F472B6'),
});

// --- Derived tokens (one definition each, same formulas as the Visual Studio theme) ---

/** rgba(156,163,175,.24): the DS hairline border. */
export const border = (p = SHX) => p.muted.alpha(0.24);
/** The hairline border flattened onto the page background. */
export const borderSolid = (p = SHX) => border(p).over(p.bg);
/** Comments, tertiary text: muted pushed towards the code background. */
export const faint = (p = SHX) => p.muted.mix(p.terminal, 0.68);
/** Line numbers and other dimmed glyphs. */
export const dim = (p = SHX) => p.muted.mix(p.terminal, 0.58);
/** Midpoint of primary and success: operators, terminal cyan. */
export const teal = (p = SHX) => p.primary.mix(p.success, 0.5);
/** Midpoint of warning and danger: variables. */
export const orange = (p = SHX) => p.warning.mix(p.danger, 0.5);
/** A pale variant of an accent (by default blended half-way with the text colour). */
export const soft = (accent, weight = 0.5, p = SHX) => accent.mix(p.text, weight);
/** An opaque status tint (DS: accent at .08-.12 over the background). */
export const tint = (accent, strength = 0.12, base = SHX.bg) => accent.mix(base, strength);
