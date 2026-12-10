# ShX Theme for Notepad++

**English** | [Polski](README.pl.md)

A Notepad++ theme in the style of the ShX Design System v1.0: terminal-black editor `#070D18`, `#E5E7EB` text, neon accents, for every language Notepad++ highlights. The syntax colours are those of the ShX themes for Visual Studio, VS Code and JetBrains IDEs, generated from the shared palette [`palette/shx.json`](https://github.com/shinuexx/shx-design-themes/tree/main/palette).

| Role | Colour |
|---|---|
| keywords (instruction words) | secondary `#A78BFA` |
| types, classes, tags, headings | primary `#38BDF8` |
| functions, built-ins | success `#34D399` |
| strings, characters, regular expressions | warning `#FACC15` |
| numbers, errors | danger `#FB7185` |
| preprocessor, macros, decorators, escapes | highlight `#F472B6` |
| operators | teal `#50BFC2` |
| further keyword lists (*USER KEYWORDS 2*, *KEYWORD3*…) | types, functions, constants, macros… in turn |

## Install

1. Copy `themes/ShX.xml` to `%AppData%\Notepad++\themes\` (create the `themes` folder if it is missing). For a portable Notepad++, copy it to the `themes` folder next to `notepad++.exe` instead.
2. Restart Notepad++.
3. For a dark window around the editor, turn on **Settings → Preferences → Dark Mode** first: Notepad++ then switches to its dark default theme, and you choose ShX in the next step.
4. **Settings → Style Configurator… → Select theme: ShX → Save & Close**.

The theme sets *Consolas* 10 pt as the default font, like Notepad++'s dark theme; the DS uses Fira Code for code, which you can choose in the Style Configurator (*Global Styles → Default Style*).

## What it covers

- Every lexer and every style of Notepad++'s style model (`stylers.model.xml`): the roles come from the style names (*COMMENT LINE* → comment, *INSTRUCTION WORD* → keyword, *TYPE WORD* → type…), with a few per-language exceptions.
- The ANSI styles of the error list and escape-sequence lexers in the palette's terminal colours.
- All global styles: current line, selection, caret, brace highlight, indent guides, line numbers, folding, change history, find marks and smart highlighting, tab colours, document map.

## Build

From [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) in the repository:

```bash
python build.py --only notepad-plus-plus   # dist/ShX-Theme-NotepadPlusPlus-<version>.zip
```

The build checks that the theme has exactly the lexers, styles and global styles of the style model (`data/notepad-plus-plus.json`, the names and style IDs from `PowerEditor/src/stylers.model.xml`), and contrast: every style at least 4.5:1 on the background (WCAG AA), comments deliberately only 3:1, below AA.

## Licence

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
