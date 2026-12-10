# ShX Design Themes

**English** | [Polski](README.pl.md)

Editor themes in the style of the ShX Design System v1.0 ("dev + dark + neon"): navy shell `#0B1020`, `#111827` panels, code on terminal black `#070D18`, neon accents. Each theme is generated from the DS tokens by its own build, with the same syntax colour roles.

| Theme | Folder | Target | File |
|---|---|---|---|
| ShX for Visual Studio | [`visual-studio/`](visual-studio) | Visual Studio 2026 (18.x) | `ShX-Theme-VisualStudio-<version>.vsix` |
| ShX for VS Code | [`vscode/`](vscode) | VS Code 1.90+ | `ShX-Theme-VSCode-<version>.vsix` |
| ShX for JetBrains | planned | IntelliJ IDEA, CLion, Rider… | |

## Colours

| Role | Colour |
|---|---|
| accent, types, current line number | primary `#38BDF8` |
| keywords | secondary `#A78BFA` |
| functions and methods | success `#34D399` |
| strings | warning `#FACC15` |
| numbers, errors | danger `#FB7185` |
| preprocessor, macros, escapes, debugging | highlight `#F472B6` |
| operators, `::`, `.`, `->` | teal `#50BFC2` (between primary and success) |
| local / global variables | `#EDCAAC` / `#FA9F4D` (between warning and danger) |
| parameters / fields / enum members | pale primary / secondary / highlight |
| namespaces / comments | `#9CA3AF` / `#6C737E` |

## Build

```bash
cd visual-studio && python build.py   # Python 3.10+, no Visual Studio SDK
cd vscode && npm ci && npm run build  # Node 20+
```

Every build generates BuildInfo (like `shx.build-info` in the ShX Minecraft plugins), checks its output (known colour ids; contrast: text and syntax at least 4.5:1 (WCAG AA), comments and line numbers deliberately only 3:1, below AA) and writes a `build/preview.html` preview.

## CI and releases

| Workflow | When | What |
|---|---|---|
| **Visual Studio theme** (`visual-studio.yml`) | push/PR touching `visual-studio/**` | tests, build, artifact `shx-theme-visual-studio` |
| **VS Code theme** (`vscode.yml`) | push/PR touching `vscode/**` | tests, build, artifact `shx-theme-vscode` |
| **Themes** (`themes.yml`) | manual (Actions → Themes → Run workflow) | builds all themes or one, optionally as release `X.Y.Z` |
| **Themes** (`themes.yml`) | tag `vX.Y.Z` | builds all themes and publishes a GitHub Release with the VSIX files and `SHA256SUMS` |
| **Themes** (`themes.yml`) | tag `visual-studio-vX.Y.Z` / `vscode-vX.Y.Z` | releases a single theme |

`-rc.N` tags (e.g. `v1.1.0-rc.1`) create pre-releases. Release notes come from the `## [X.Y.Z]` section of each theme's `CHANGELOG.md`.

## Licence

[MIT](LICENSE)
