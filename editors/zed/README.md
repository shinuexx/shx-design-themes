# ShX Theme for Zed

**English** | [Polski](README.pl.md)

A Zed theme in the style of the ShX Design System v1.0: navy title bar `#0B1020`, `#111827` panels and tab bar, terminal-black editor and terminal `#070D18`, neon accents. The syntax colours are those of the ShX themes for Visual Studio, VS Code and JetBrains IDEs, all generated from the shared palette [`palette/shx.json`](https://github.com/shinuexx/shx-design-themes/tree/main/palette).

| Role | Colour |
|---|---|
| types, tags, accent | primary `#38BDF8` |
| keywords, attributes | secondary `#A78BFA` |
| functions and methods | success `#34D399` |
| strings | warning `#FACC15` |
| numbers, errors | danger `#FB7185` |
| preprocessor, macros, escapes, labels | highlight `#F472B6` |
| operators | teal `#50BFC2` |
| properties / parameters / constants | pale secondary / primary / highlight |

The package is a Zed extension: `extension.toml` and `themes/shx.json` (theme schema v0.2.0).

## Install

Either:

- **Theme file only:** copy `themes/shx.json` to `~/.config/zed/themes/` (Linux, macOS) or `%APPDATA%\Zed\themes\` (Windows) and restart Zed; it loads user themes at start-up.
- **As an extension:** command palette → **zed: install dev extension** → choose the unzipped `shx-theme` folder (a theme extension contains no Rust code, so no Rust toolchain is needed).

Then **theme selector: toggle** (`Ctrl+K Ctrl+T`, macOS `Cmd+K Cmd+T`) → **ShX**, or in `settings.json`:

```json
{ "theme": "ShX" }
```

The theme does not set fonts; the DS uses Fira Code for code (`"buffer_font_family": "Fira Code"`).

## What it covers

- Every colour of Zed's theme schema except the deprecated ones: borders, surfaces, elements, panels, tabs, status and title bars, scroll bars, minimap, editor (gutter, active line, indent guides, document highlights, diff hunks), version control, search, the terminal with its normal, bright and dim ANSI colours, and the Vim/Helix mode indicators.
- Status colours (error, warning, info, hint, created, modified, deleted, conflict…) with their backgrounds and borders.
- Players (your cursor in sky blue, collaborators in the other accents) and rainbow bracket accents.
- Syntax styles for every highlight capture of the grammars built into Zed (Rust, C/C++, Go, Python, TypeScript/JavaScript/TSX, JSON, YAML, CSS, HTML, Markdown, Bash, regex, diff…).

## Build

From [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) in the repository:

```bash
python build.py --only zed   # dist/ShX-Theme-Zed-<version>.zip
```

The build checks the theme against Zed's own sources (`data/zed.json`, from `crates/settings_content/src/theme.rs` and the grammars' `highlights.scm`): no unknown or deprecated key, every other colour key set, every capture resolved to a syntax style by Zed's matching rule, and contrast: text and syntax at least 4.5:1 (WCAG AA), comments and line numbers deliberately only 3:1, below AA. `extension.toml` carries the build's version (`X.Y.Z-SNAPSHOT+<sha>` for snapshots) and `buildinfo.json` its commit and source hash.

## Licence

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
