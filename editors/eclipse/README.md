# ShX Theme for Eclipse

**English** | [Polski](README.pl.md)

Editor colours for the Eclipse IDE in the style of the ShX Design System v1.0: terminal-black editors and console `#070D18`, `#E5E7EB` text, neon accents, on top of Eclipse's Dark theme. The syntax colours are those of the ShX themes for Visual Studio, VS Code and JetBrains IDEs, generated from the shared palette [`palette/shx.json`](https://github.com/shinuexx/shx-design-themes/tree/main/palette).

| Role | Colour |
|---|---|
| types, classes, interfaces, tags | primary `#38BDF8` |
| keywords | secondary `#A78BFA` |
| methods and functions | success `#34D399` |
| strings | warning `#FACC15` |
| numbers, errors | danger `#FB7185` |
| annotations, macros, preprocessor, task tags | highlight `#F472B6` |
| operators | teal `#50BFC2` |
| local / global variables | `#EDCAAC` / `#FA9F4D` |
| fields / parameters / constants | pale secondary / primary / highlight |

The package holds `ShX.epf`, a preferences file, and `buildinfo.json` with the exact build.

## Install

1. Optional but recommended: back up your settings with **File → Export… → General → Preferences**.
2. **Window → Preferences → General → Appearance → Theme: Dark** (on macOS **Eclipse → Settings…**), apply and restart Eclipse.
3. **File → Import… → General → Preferences**, pick `ShX.epf`, keep **Import all**, **Finish**.
4. Close and reopen the editors (or restart Eclipse).

To go back, import the preferences you exported in step 1, or use **Restore Defaults** on the **Colors and Fonts**, **Java → Editor → Syntax Coloring** and **C/C++ → Editor → Syntax Coloring** pages.

## What it covers

- Text editors: background, text, selection, current line, line numbers, print margin, occurrence and search highlights, annotation colours (errors, warnings, info, tasks, bookmarks, spelling), debugger instruction pointers.
- Java (JDT): syntax colouring, Javadoc and semantic highlighting (local variables, fields, static and constant fields, parameters, methods, classes, interfaces, enums, annotations, type parameters, deprecated members struck through).
- C/C++ (CDT): syntax colouring, preprocessor, Doxygen, inactive code and semantic highlighting (including global variables, macros and namespaces).
- XML, HTML, CSS and DTD editors (WST), Ant, PDE (manifest and plugin.xml), PyDev, and the debug console.

The workbench itself (views, tabs, toolbars) keeps the Dark theme; the generic editor (TextMate grammars) uses its own TextMate theme.

## Build

From [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) in the repository:

```bash
python build.py --only eclipse   # dist/ShX-Theme-Eclipse-<version>.zip
```

The preference keys come from the mappings of the [Eclipse Color Theme](https://github.com/eclipse-color-theme/eclipse-color-theme) project (`data/eclipse.json`) plus newer JDT and CDT keys. The build checks that no key is set twice and contrast: text and syntax at least 4.5:1 (WCAG AA), comments and line numbers deliberately only 3:1, below AA.

## Licence

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
