# Changelog

All notable changes to the ShX theme. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions:
[SemVer](https://semver.org/). Before a release, move the `Unreleased` entries under `## [X.Y.Z] - YYYY-MM-DD`.

## [Unreleased]

## [1.0.1] - 2026-12-14

### Fixed

- The Visual Studio Marketplace rejected the VSIX ("was not built with an up-to-date VSSDK"): `manifest.json` and
  `catalog.json` now carry the SDK metadata of the 18.x VSSDK build tools (`"sdk": "18.0"`, the core editor
  dependency as `18.0`), and `extension.vsixmanifest` lists `License` before `Icon`, as the VSIX schema requires.
  CI now packs the same manifest and files with the real `Microsoft.VSSDK.BuildTools` on Visual Studio 2026 and
  fails if the two VSIX files differ.

## [1.0.0] - 2026-12-10

First release.

### Added

- **ShX** colour theme for Visual Studio 2026 (18.x), dark, falling back to the built-in Dark theme.
- All 122 Fluent shell tokens (`Shell`, `ShellInternal`) mapped to the ShX Design System v1.0 palette: navy shell,
  `#111827` panels, primary-cyan accent with page-colour text, neon status bar while loading, building and debugging.
- Editor colours for C++ (IntelliSense semantic tokens), C#/VB (Roslyn), XML, XAML, HTML, CSS, SQL, JSON and regex,
  rainbow brace pairs, and terminal-black Output, Find Results, Immediate and Command windows. Operators and scope
  resolution (`::`) in teal, local variables in peach and global variables in orange.
- Colours from the shared palette `palette/shx.json`, the same as the VS Code and JetBrains themes, with contrast
  checks: text and syntax at least 4.5:1 (WCAG AA), comments deliberately 3:1.
- Python build without the Visual Studio SDK: BuildInfo, `.vstheme`, pkgdef compiler, self-check, HTML preview and
  `ShX-Theme-VisualStudio-<version>.vsix` with the MIT licence.
- VSIX version `X.Y.Z.R` with `R = commit count × 10 + channel` (snapshot 0, `rc.K`, release 9), so every later
  build installs over the previous one.
