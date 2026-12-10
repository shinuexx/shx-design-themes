# ShX Theme for Qt Creator

**English** | [Polski](README.pl.md)

A Qt Creator theme and text editor colour scheme in the style of the ShX Design System v1.0: navy window and mode bar `#0B1020`, `#111827` panels, terminal-black editor and terminal `#070D18`, neon accents. The syntax colours are those of the ShX themes for Visual Studio, VS Code and JetBrains IDEs, generated from the shared palette [`palette/shx.json`](https://github.com/shinuexx/shx-design-themes/tree/main/palette).

| Role | Colour |
|---|---|
| types, accent | primary `#38BDF8` |
| keywords | secondary `#A78BFA` |
| functions | success `#34D399` |
| strings | warning `#FACC15` |
| numbers, errors | danger `#FB7185` |
| preprocessor, macros, attributes, labels | highlight `#F472B6` |
| operators | teal `#50BFC2` |
| local / global variables | `#EDCAAC` / `#FA9F4D` |
| fields / parameters | pale secondary / primary |

| File | What it is |
|---|---|
| `themes/shx.creatortheme` | the theme: window, panels, mode bar, output panes, icons, terminal |
| `styles/shx.xml` | the **ShX** text editor colour scheme |
| `buildinfo.json` | the exact build: version, commit, source hash |

## Install

1. Copy both folders into Qt Creator's settings folder, `~/.config/QtProject/qtcreator/` on Linux and macOS or `%APPDATA%\QtProject\qtcreator\` on Windows, so you get `…/qtcreator/themes/shx.creatortheme` and `…/qtcreator/styles/shx.xml`.
2. **Edit → Preferences → Environment → Interface → Theme: ShX** (on macOS **Qt Creator → Settings…**), then restart Qt Creator.
3. **Edit → Preferences → Text Editor → Font & Colors → Color Scheme: ShX**. Qt Creator remembers the scheme for the theme.

Until you choose the scheme, the theme falls back to Qt Creator's own *Dark (2024)* scheme: Qt Creator looks for a theme's default scheme in its installation folder only. The scheme does not set fonts; the DS uses Fira Code for code.

## What it covers

- Theme: every colour key of Qt Creator's theme, i.e. its 2024 design tokens (backgrounds, text, accents, strokes, notifications) and all the keys before them (mode bar, panels, menus, Qt palette, icons, code model icons, output panes and test results, debugger, version control, scroll bar markers, timeline), the terminal with its 16 ANSI colours, and all theme flags.
- Colour scheme: every text style Qt Creator has: C++ and QML semantic highlighting (types, namespaces, locals, globals, fields, parameters, functions, macros, statics), comments and Doxygen, diagnostics with wave underlines, search results, occurrences, diffs and merge conflicts, version control logs, Markdown, Squish Coco coverage.

## Build

From [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) in the repository:

```bash
python build.py --only qt-creator   # dist/ShX-Theme-QtCreator-<version>.zip
```

The build checks the theme and the scheme against Qt Creator's sources (`data/qt-creator.json`: the `Color` and `Flag` enums of `theme.h` and the style names of `texteditorconstants.cpp`): every colour key and flag set and none unknown, every colour resolvable, every text style present, and contrast: text and syntax at least 4.5:1 (WCAG AA), comments, line numbers and disabled code deliberately only 3:1, below AA.

## Licence

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
