# Changelog

All notable changes to the ShX theme for VS Code. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
versions: [SemVer](https://semver.org/). Before a release, move the `Unreleased` entries under `## [X.Y.Z] - YYYY-MM-DD`.

## [Unreleased]

## [1.0.0] - 2026-12-10

First release.

### Added

- **ShX** dark colour theme, the VS Code twin of the ShX theme for Visual Studio 2026: same palette, surfaces and
  syntax roles.
- Workbench colours for the title bar, activity bar, side bar, tabs, editor, widgets, panel, terminal (ANSI from
  the DS accents), status bar (pink while debugging), source control, debugging, diff and merge.
- TextMate token colours for C/C++, C#, TypeScript, Python, HTML, CSS, JSON, YAML, Markdown and regex, and semantic
  token colours, with rainbow bracket pairs in primary, secondary and highlight. Operators and scope resolution
  (`::`) in teal, local variables in peach and global variables in orange.
- Colours from the shared palette `palette/shx.json`, the same as the Visual Studio and JetBrains themes, with
  colour id and contrast checks: text and syntax at least 4.5:1 (WCAG AA), comments and line numbers deliberately 3:1.
- npm build: BuildInfo in the `prebuild` hook, HTML preview, `ShX-Theme-VSCode-<version>.vsix` via `@vscode/vsce`
  with the MIT licence; `.vscode/launch.json` for F5.
- Manifest versions `X.Y.Z`, `X.Y.Z-rc.K` and `X.Y.Z-dev.<commit count>` for snapshots, ordered dev < rc < release.
