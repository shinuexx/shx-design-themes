# ShX Theme for Visual Studio 2026

**English** | [Polski](README.pl.md)

A Visual Studio 2026 colour theme in the style of the ShX Design System v1.0: navy shell (`#0B1020`), `#111827` panels, terminal-black editor and text windows (`#070D18`), neon accents. Every colour comes from the DS tokens in `src/shx_theme/palette.py`; the `.vstheme`, `.pkgdef`, preview and VSIX are generated from them.

| Role | Colour |
|---|---|
| accent, types, current line number | primary `#38BDF8` |
| keywords, build in progress | secondary `#A78BFA` |
| functions and methods | success `#34D399` |
| strings | warning `#FACC15` |
| numbers, errors, close button | danger `#FB7185` |
| preprocessor, macros, escapes, debugging | highlight `#F472B6` |
| operators, `::`, `.`, `->` | teal `#50BFC2` (between primary and success) |
| local / global variables | peach `#EDCAAC` / orange `#FA9F4D` (between warning and danger) |

## Install

1. Double-click `dist/ShX-Theme-VisualStudio-<version>.vsix` (with Visual Studio closed).
2. Start VS 2026 and pick **Tools → Options → Environment → Visual Experience → Color theme → ShX**.
3. Leave **Tools → Editor Appearance** on its default (editor follows the IDE theme).

If code colours did not change, you have earlier custom **Fonts and Colors** settings: reset them with **Use Defaults**. The theme does not set fonts; the DS uses Fira Code for code.

## Build

```bash
python build.py                          # snapshot
python build.py --release-version 1.0.0  # release
python -m unittest discover -s tests
```

Python 3.10+ standard library only; no Windows, no Visual Studio SDK. The build generates `build/generated/build_info.py` and logs its `summary()`, writes `build/ShX.vstheme`, compiles it to `build/ShX.pkgdef` (a port of the colour compiler in [microsoft/theme-converter](https://github.com/microsoft/theme-converter)), decodes the pkgdef back and checks it against the model, the 122 Fluent tokens of the [token reference](https://learn.microsoft.com/visualstudio/extensibility/ux-guidelines/theme-color-token-reference) and WCAG contrast, writes `build/preview.html`, and packages `dist/ShX-Theme-VisualStudio-<version>.vsix`.

BuildInfo follows `shx.build-info` from the ShX Minecraft plugins: `X.Y.Z-SNAPSHOT+<sha>[.dirty]` for snapshots (`+src-<hash>` without git), `X.Y.Z` for releases, no sha in the file name. `buildinfo.json` ships inside the VSIX and `summary()` is in the extension description. The VSIX manifest needs a numeric version, so it gets `X.Y.Z.<commit count>`.

Colours: palette in `src/shx_theme/palette.py`, mapping in `src/shx_theme/theme.py`. Tokens the theme does not set fall back to the built-in Dark theme.
