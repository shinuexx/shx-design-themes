// ShX Design System v1.0 colours, read from the shared palette (../palette/shx.json), and the colour
// maths the theme needs. The palette file is the single source of truth for every theme in the
// repository; it is evaluated here with the same maths as the Visual Studio and JetBrains builds,
// and the result is checked against ../palette/shx.resolved.json.

import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

export const PALETTE_FILE = fileURLToPath(new URL('../../palette/shx.json', import.meta.url));
export const GOLDEN_FILE = fileURLToPath(new URL('../../palette/shx.resolved.json', import.meta.url));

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

// ---------------------------------------------------------------------------------------------
// The palette file (format: ../palette/README.md)
// ---------------------------------------------------------------------------------------------

/**
 * Evaluates a palette document.
 * @returns {{tokens: Record<string, Color>, derived: Record<string, Color>,
 *   syntax: Record<string, Color | Color[]>, contrast: Record<string, number>}}
 */
export function resolve(doc) {
  const scope = new Map();
  const one = (v, where) => {
    if (Array.isArray(v)) throw new Error(`${where}: expected one colour, got a list`);
    return v;
  };
  const ev = (expr, where) => {
    if (Array.isArray(expr)) return expr.map((e) => one(ev(e, where), where));
    if (typeof expr === 'string') {
      if (expr.startsWith('#')) return Color.hex(expr);
      if (!scope.has(expr)) throw new Error(`${where}: unknown colour "${expr}"`);
      return scope.get(expr);
    }
    if (expr && typeof expr === 'object' && Object.keys(expr).length === 1) {
      const [[op, args]] = Object.entries(expr);
      if (!Array.isArray(args)) throw new Error(`${where}: arguments of "${op}" must be a list`);
      const c = (i) => {
        if (i >= args.length) throw new Error(`${where}: "${op}" needs argument ${i + 1}`);
        return one(ev(args[i], where), where);
      };
      const num = (i, fallback) => {
        if (i >= args.length) {
          if (fallback === undefined) throw new Error(`${where}: "${op}" needs argument ${i + 1}`);
          return fallback;
        }
        if (typeof args[i] !== 'number') throw new Error(`${where}: argument ${i + 1} of "${op}" must be a number`);
        return args[i];
      };
      switch (op) {
        case 'alpha': return c(0).alpha(num(1));
        case 'over': return c(0).over(c(1));
        case 'opaque': return c(0).opaque();
        case 'mix': return c(0).mix(c(1), num(2));
        case 'soft': return c(0).mix(ev('text', where), num(1, 0.5));
        case 'tint': return c(0).mix(args.length > 2 ? c(2) : ev('bg', where), num(1, 0.12));
        default: throw new Error(`${where}: unknown operation "${op}"`);
      }
    }
    throw new Error(`${where}: cannot evaluate ${JSON.stringify(expr)}`);
  };

  // "ansi" may be left out (no terminal colours), but when it is there it must list all 16 colours.
  const hasAnsi = Object.hasOwn(doc, 'ansi');
  const out = {};
  for (const section of ['tokens', 'derived', 'syntax', 'ansi']) {
    out[section] = {};
    const entries = section === 'ansi' && !hasAnsi ? {} : doc[section];
    if (entries === null || typeof entries !== 'object' || Array.isArray(entries)) {
      throw new Error(section === 'ansi' ? 'ansi: must be an object with the 16 terminal colours'
        : `missing section "${section}"`);
    }
    for (const [name, expr] of Object.entries(entries)) {
      if (section === 'tokens' && !(typeof expr === 'string' && expr.startsWith('#'))) {
        throw new Error(`tokens.${name}: base tokens must be #RRGGBB literals`);
      }
      const value = ev(expr, `${section}.${name}`);
      // Everything but syntax roles must be one colour; only tokens and derived colours enter the scope.
      out[section][name] = section === 'syntax' ? value : one(value, `${section}.${name}`);
      if (section === 'tokens' || section === 'derived') scope.set(name, out[section][name]);
    }
  }
  const ansiNames = Object.keys(out.ansi);
  if (hasAnsi && (ansiNames.length !== ANSI_NAMES.length || ansiNames.some((name, i) => name !== ANSI_NAMES[i]))) {
    throw new Error(`ansi: expected the 16 colours ${ANSI_NAMES.join(', ')} in this order`);
  }
  out.contrast = validateContrast(doc.contrast);
  return out;
}

/** The 16 terminal colours of the "ansi" section, in ANSI order (0-15). */
export const ANSI_NAMES = Object.freeze(['black', 'red', 'green', 'yellow', 'blue', 'magenta', 'cyan', 'white',
  'brightBlack', 'brightRed', 'brightGreen', 'brightYellow', 'brightBlue', 'brightMagenta', 'brightCyan', 'brightWhite']);

/**
 * Lowest values the palette may set: WCAG AA for text and syntax, and the documented 3:1 exception for
 * comments, line numbers and other de-emphasised text. 21:1 is the highest contrast ratio there is.
 */
export const CONTRAST_FLOORS = Object.freeze({ text: 4.5, deemphasised: 3 });
const MAX_CONTRAST = 21;

/** Validates the "contrast" section: both thresholds, finite numbers within floor..21, de-emphasised <= text. */
function validateContrast(raw) {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) {
    throw new Error('contrast: must be an object with "text" and "deemphasised"');
  }
  const unknown = Object.keys(raw).filter((k) => !(k in CONTRAST_FLOORS)).sort();
  if (unknown.length) throw new Error(`contrast: unknown threshold(s) ${unknown.join(', ')}`);
  const out = {};
  for (const [name, floor] of Object.entries(CONTRAST_FLOORS)) {
    const v = raw[name];
    if (typeof v !== 'number' || !Number.isFinite(v)) throw new Error(`contrast.${name}: must be a number, got ${JSON.stringify(v)}`);
    if (v < floor || v > MAX_CONTRAST) throw new Error(`contrast.${name}: ${v} is outside ${floor}..${MAX_CONTRAST}`);
    out[name] = v;
  }
  if (out.deemphasised > out.text) throw new Error('contrast.deemphasised must not be higher than contrast.text');
  return out;
}

/** The shape of ../palette/shx.resolved.json. */
export function resolvedJson(resolved) {
  const hex = (v) => (Array.isArray(v) ? v.map((c) => c.hex) : v.hex);
  const section = (s) => Object.fromEntries(Object.entries(s).map(([k, v]) => [k, hex(v)]));
  return {
    tokens: section(resolved.tokens),
    derived: section(resolved.derived),
    syntax: section(resolved.syntax),
    ansi: section(resolved.ansi),
    contrast: { ...resolved.contrast },
  };
}

export const RESOLVED = resolve(JSON.parse(readFileSync(PALETTE_FILE, 'utf8')));

/** ShX Design System v1.0: "dev + dark + neon", dark only. Base tokens and derived colours. */
export const SHX = Object.freeze({ ...RESOLVED.tokens, ...RESOLVED.derived });

/** Code colours by role ("syntax" in the palette file). */
export const SYNTAX = Object.freeze({ ...RESOLVED.syntax });

/** Terminal colours ("ansi" in the palette file): black ... white, brightBlack ... brightWhite. */
export const ANSI = Object.freeze({ ...RESOLVED.ansi });

/** Contrast thresholds ("contrast" in the palette file). */
export const CONTRAST = Object.freeze({ ...RESOLVED.contrast });

// --- Derived tokens (formulas in the palette file) ---

/** rgba(156,163,175,.24): the DS hairline border. */
export const border = (p = SHX) => p.border;
/** The hairline border flattened onto the page background. */
export const borderSolid = (p = SHX) => p.borderSolid;
/** Comments, tertiary text: muted pushed towards the code background. */
export const faint = (p = SHX) => p.faint;
/** Line numbers and other dimmed glyphs. */
export const dim = (p = SHX) => p.dim;
/** Midpoint of primary and success: operators, terminal cyan. */
export const teal = (p = SHX) => p.teal;
/** Midpoint of warning and danger: variables. */
export const orange = (p = SHX) => p.orange;
/** A pale variant of an accent (by default blended half-way with the text colour). */
export const soft = (accent, weight = 0.5, p = SHX) => accent.mix(p.text, weight);
/** An opaque status tint (DS: accent at .08-.12 over the background). */
export const tint = (accent, strength = 0.12, base = SHX.bg) => accent.mix(base, strength);
