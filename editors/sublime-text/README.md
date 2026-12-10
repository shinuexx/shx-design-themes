# ShX Theme for Sublime Text

**English** | [Polski](README.pl.md)

A Sublime Text 4 colour scheme in the style of the ShX Design System v1.0: terminal-black editor `#070D18`, `#E5E7EB` text, neon accents. The rules use the TextMate scopes of the ShX theme for VS Code plus Sublime's own scope names, and the colours of the shared palette [`palette/shx.json`](https://github.com/shinuexx/shx-design-themes/tree/main/palette), so code looks the same as in the ShX themes for Visual Studio, VS Code and JetBrains IDEs.

| Role | Colour |
|---|---|
| types, tags, accent | primary `#38BDF8` |
| keywords, language constants | secondary `#A78BFA` |
| functions and calls | success `#34D399` |
| strings | warning `#FACC15` |
| numbers, invalid code | danger `#FB7185` |
| preprocessor, macros, decorators, escapes | highlight `#F472B6` |
| operators, `::`, `.`, `->` | teal `#50BFC2` |
| properties / parameters / constants | pale secondary / primary / highlight |

| File | What it is |
|---|---|
| `ShX Theme.sublime-package` | the colour scheme as a package (one file to add or remove) |
| `ShX.sublime-color-scheme` | the same colour scheme as a loose file |
| `buildinfo.json` | the exact build: version, commit, source hash |

## Install

Either:

- **Package:** **Preferences → Browse Packages…**, go up one folder, and copy `ShX Theme.sublime-package` into `Installed Packages`; restart Sublime Text.
- **Loose file:** copy `ShX.sublime-color-scheme` into the `User` folder that **Preferences → Browse Packages…** opens.

Then **Preferences → Select Color Scheme… → ShX**, or in `Preferences.sublime-settings`:

```json
{
  "color_scheme": "ShX.sublime-color-scheme",
  "theme": "Adaptive.sublime-theme"
}
```

The *Adaptive* UI theme takes its side bar and tab colours from the colour scheme. The scheme does not set fonts; the DS uses Fira Code for code (`"font_face": "Fira Code"`).

## What it covers

- Globals: background, text, caret, current line, selection, gutter and diff markers, find highlights, rulers, indent guides, bracket and tag matching, misspelling, popups and phantoms.
- Rules for comments and doc tags, strings and escapes, numbers, keywords and control flow, operators, preprocessor, macros and annotations, types, functions, parameters, properties, constants, namespaces, labels, markup (HTML/XML, CSS, JSON, Markdown), regular expressions, diffs and invalid code. Colours are variables (`var(keyword)`).

## Build

From [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) in the repository:

```bash
python build.py --only sublime-text   # dist/ShX-Theme-SublimeText-<version>.zip
```

The build checks that every global and rule property is one the Sublime Text documentation lists (`data/sublime-text.json`), that every `var()` is defined, and contrast: text and syntax at least 4.5:1 (WCAG AA), comments deliberately only 3:1, below AA.

## Licence

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
