# ShX palette

`shx.json` is the one source of colours for every theme in this repository: Visual Studio 2026, VS Code, JetBrains IDEs and the eight editors in `editors/`. Each build reads it with its own code (Python, Node, Kotlin; the editors' build uses the same Python evaluator as the Visual Studio build), so a colour is changed here once and every theme follows.

| File | What it is |
|---|---|
| `shx.json` | ShX Design System v1.0 tokens, derived colours, syntax roles, terminal (ANSI) colours and contrast thresholds |
| `shx.resolved.json` | Every colour of `shx.json` evaluated to hex, plus the contrast thresholds: the expected result for every build |
| `resolve.py` | Writes `shx.resolved.json` (`--check` only compares) |
| `test-cases.json` | Palettes every evaluator must accept or reject alike; the Visual Studio, VS Code and JetBrains tests all read it |

After changing `shx.json`, run:

```bash
python3 palette/resolve.py
```

and commit both files. Every build compares its own evaluation of `shx.json` with `shx.resolved.json` and fails on any difference, so the three implementations cannot drift apart, and the diff of `shx.resolved.json` shows the real colour change in a review.

## Format

```json
{
  "tokens":   { "bg": "#0B1020", "muted": "#9CA3AF", ... },
  "derived":  { "border": { "alpha": ["muted", 0.24] }, ... },
  "syntax":   { "comment": "faint", "brace": ["primary", "secondary", "highlight"], ... },
  "ansi":     { "black": "surface2", "red": "danger", ..., "brightWhite": "#FFFFFF" },
  "contrast": { "text": 4.5, "deemphasised": 3.0 }
}
```

- `tokens`: the DS colours, `#RRGGBB` literals only.
- `derived`: colours computed from tokens (and earlier derived colours).
- `syntax`: code colours by role, shared by every theme. A list is a sequence (bracket pair colours).
- `ansi`: the 16 terminal colours, used by every theme that colours a terminal or console. The section may be left out (a palette without terminal colours; the themes that colour a terminal then refuse to build), but once it is there, even as `{}` or `null`, it must be an object that lists exactly `black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, `white`, then the same eight with a `bright` prefix (`brightBlack` ... `brightWhite`), in this order, which is ANSI order 0-15. Each is one colour.
- `contrast`: minimum WCAG contrast ratios the builds check. `text` (4.5:1, WCAG AA) applies to text and syntax colours; `deemphasised` (3:1) to comments and line numbers, a deliberate exception below AA. Both are required and must be numbers between their floor (4.5 and 3) and 21, with `deemphasised` not above `text`: the palette can raise the bar, never lower or drop it. The thresholds are part of `shx.resolved.json` too.

A colour expression is one of:

| Expression | Result |
|---|---|
| `"#RRGGBB"`, `"#RRGGBBAA"` | a literal, alpha last |
| `"name"` | a token or an earlier derived colour |
| `{ "alpha": [c, a] }` | `c` with opacity `a` (0..1) |
| `{ "over": [c, base] }` | `c` composited over `base`; opaque |
| `{ "opaque": [c] }` | `c` without its alpha |
| `{ "mix": [c, d, w] }` | `w` of `c` and `1 - w` of `d`, i.e. `c` at opacity `w` over opaque `d` |
| `{ "soft": [c, w] }` | `mix(c, text, w)`, `w` defaults to 0.5: a pale variant of an accent |
| `{ "tint": [c, s, base] }` | `mix(c, base, s)`, `s` defaults to 0.12 and `base` to `bg`: a status tint |

Channels are 8-bit. Opacity becomes `round(a * 255)`, and compositing rounds each channel; rounding is half up (`floor(x + 0.5)`) in all three implementations.
