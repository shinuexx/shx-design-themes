# ShX Theme for VS Code

**English** | [Polski](README.pl.md)

A VS Code colour theme in the style of the ShX Design System v1.0, the twin of [ShX Theme for Visual Studio 2026](https://github.com/shinuexx/shx-design-themes/tree/main/visual-studio): navy title bar and activity bar (`#0B1020`), `#111827` side bar, tabs and widgets, terminal-black editor, panel and terminal (`#070D18`), neon accents. Every colour comes from the shared palette [`palette/shx.json`](../palette), the same file the Visual Studio and JetBrains themes read.

| Role | Colour |
|---|---|
| accent, buttons, types, current line number | primary `#38BDF8` |
| keywords, prominent status bar items | secondary `#A78BFA` |
| functions and methods | success `#34D399` |
| strings | warning `#FACC15` |
| numbers, errors | danger `#FB7185` |
| preprocessor, macros, decorators, debugging | highlight `#F472B6` |
| operators, `::`, `.`, `->` | teal `#50BFC2` (between primary and success) |
| local / global variables | peach `#EDCAAC` / orange `#FA9F4D` (between warning and danger) |

## Install

**Extensions → ⋯ → Install from VSIX…** and pick `dist/ShX-Theme-VSCode-<version>.vsix` (or `code --install-extension <file> --force`), then **Ctrl+K Ctrl+T → ShX**. The theme does not set fonts; the DS uses Fira Code for code.

## Build

```bash
npm install
npm run build                         # dist/ShX-Theme-VSCode-<version>.vsix
RELEASE_VERSION=1.0.0 npm run build   # release
npm test
```

Node 20+. The `prebuild` hook generates `build/generated/build-info.mjs`; the build logs its `summary()`, builds the theme from `src/theme.mjs` and the shared palette (its evaluation must equal `../palette/shx.resolved.json`), rejects colour ids VS Code does not register (`src/color-keys.json`, extracted from the microsoft/vscode sources) and checks contrast: text and syntax at least 4.5:1 (WCAG AA), comments and line numbers deliberately only 3:1, below AA, writes `themes/ShX-color-theme.json` and `build/preview.html`, then packages the staged extension with `@vscode/vsce`. Open the `vscode/` folder in VS Code and press **F5** (`.vscode/launch.json`) for an Extension Development Host with the theme.

BuildInfo follows `shx.build-info` (`SOURCE_HASH` covers every input of the VSIX: `package.json`, `package-lock.json`, `README.md`, `CHANGELOG.md`, the repository `LICENSE`, `scripts/`, `src/`, `assets/`): `X.Y.Z-SNAPSHOT+<sha>[.dirty]` for snapshots (`+src-<hash>` without git), `X.Y.Z` for releases, no sha in the file name.

### Versions and upgrades

The packaged manifest gets a semver version VS Code can order: releases `X.Y.Z`, release candidates `X.Y.Z-rc.K`, snapshots `X.Y.Z-dev.<commit count>`, so for one `X.Y.Z` the order is `dev` < `rc` < release and `dev.N` grows with every commit.

- **Install from VSIX** always replaces the installed version, in any order and also for the same number (VS Code: "Installing a VSIX extension shall replace the existing extension always").
- `code --install-extension` refuses an older version without `--force`, e.g. a `dev` build made after an RC of the same `X.Y.Z`.
- The Marketplace accepts only `X.Y.Z`: publish releases only; RC and snapshot VSIX files are for sideloading and GitHub Releases.
