# Changelog

All notable changes to the ShX theme for VS Code. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
versions: [SemVer](https://semver.org/). Before a release, move the `Unreleased` entries under `## [X.Y.Z] - YYYY-MM-DD`.

## [Unreleased]

### Changed

- Colours come from the shared palette `palette/shx.json`, also used by the Visual Studio and JetBrains themes
  (no visual change).
- The palette's contrast thresholds are validated: both are required, numbers between 4.5 (text) or 3 (de-emphasised)
  and 21, so a missing or lowered threshold fails the build instead of weakening the contrast check.

### Added

- Manifest versions `X.Y.Z`, `X.Y.Z-rc.K` and `X.Y.Z-dev.<commit count>` for snapshots, ordered dev < rc < release
  by semver; `SOURCE_HASH` covers every packaged input (lockfile, README, CHANGELOG, licence).
- Part of the [shx-design-themes](https://github.com/shinuexx/shx-design-themes) monorepo: the VSIX is named
  `ShX-Theme-VSCode-<version>.vsix` and includes the MIT licence; `.vscode/launch.json` for F5.
- GitHub Actions: `vscode.yml` tests and builds on every change; `themes.yml` builds all themes and publishes
  releases for `vX.Y.Z` and `vscode-vX.Y.Z` tags.
- Operators and scope resolution (`::`) in teal, local variables in peach and global variables in orange,
  both derived from the DS accents.

- **ShX** dark colour theme, the VS Code twin of the ShX theme for Visual Studio 2026: same palette, surfaces and
  syntax roles.
- Workbench colours for the title bar, activity bar, side bar, tabs, editor, widgets, panel, terminal (ANSI from
  the DS accents), status bar (pink while debugging), source control, debugging, diff and merge.
- TextMate token colours for C/C++, C#, TypeScript, Python, HTML, CSS, JSON, YAML, Markdown and regex, and semantic
  token colours, with rainbow bracket pairs in primary, secondary and highlight.
- npm build: BuildInfo in the `prebuild` hook, colour id and contrast checks, HTML preview, VSIX via `@vscode/vsce`.
