# ShX Theme for Visual Studio 2026

**English** | [Polski](README.pl.md)

A Visual Studio 2026 colour theme in the style of the ShX Design System v1.0: navy shell (`#0B1020`), `#111827` panels, terminal-black editor and text windows (`#070D18`), neon accents. Every colour comes from the shared palette [`palette/shx.json`](../palette) (the same file the VS Code and JetBrains themes read); the `.vstheme`, `.pkgdef`, preview and VSIX are generated from it.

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

Python 3.10+ standard library only; no Windows, no Visual Studio SDK. The build generates `build/generated/build_info.py` and logs its `summary()`, writes `build/ShX.vstheme`, compiles it to `build/ShX.pkgdef` (a port of the colour compiler in [microsoft/theme-converter](https://github.com/microsoft/theme-converter)), decodes the pkgdef back and checks it against the model, the 122 Fluent tokens of the [token reference](https://learn.microsoft.com/visualstudio/extensibility/ux-guidelines/theme-color-token-reference) and the contrast: text and syntax at least 4.5:1 (WCAG AA), comments deliberately only 3:1, below AA, writes `build/preview.html`, and packages `dist/ShX-Theme-VisualStudio-<version>.vsix`.

BuildInfo follows `shx.build-info` from the ShX Minecraft plugins (`SOURCE_HASH` covers every input of the VSIX: `build.py`, `project.properties`, the repository `LICENSE`, `src/`, `assets/`): `X.Y.Z-SNAPSHOT+<sha>[.dirty]` for snapshots (`+src-<hash>` without git), `X.Y.Z` for releases, no sha in the file name. `buildinfo.json` ships inside the VSIX and `summary()` is in the extension description. 

### Versions and upgrades

Visual Studio needs a numeric VSIX version and installs a newer version over an older one, so the manifest gets `X.Y.Z.R` with `R = commit count × 10 + channel`: snapshot 0, `rc.K` K (`rc.9`+ count as 8), release 9. With 45 commits: `1.1.0-SNAPSHOT` → `1.1.0.450`, `1.1.0-rc.2` → `1.1.0.452`, `1.1.0` → `1.1.0.459`.

- A build from a later commit always installs over an earlier one; on the same commit a release outranks its RCs, which outrank snapshots.
- Two builds of the same commit and channel (a rebuild, a dirty tree) share the version and VSIXInstaller will not replace one with the other: uninstall first.
- Without git the commit count is 0; above 6552 commits the build stops with an error.

`test_upgrade_order` checks this order for a snapshot → RC → release cycle.

Colours: shared palette in `../palette/shx.json` (evaluated by `src/shx_theme/palette.py`, checked against `../palette/shx.resolved.json`), mapping in `src/shx_theme/theme.py`. Tokens the theme does not set fall back to the built-in Dark theme.
