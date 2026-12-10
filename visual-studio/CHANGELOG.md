# Changelog

All notable changes to the ShX theme. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions:
[SemVer](https://semver.org/). Before a release, move the `Unreleased` entries under `## [X.Y.Z] - YYYY-MM-DD`.

## [Unreleased]

### Changed

- Colours come from the shared palette `palette/shx.json`, also used by the VS Code and JetBrains themes. Colour
  maths now rounds half up like the other builds, which moves a few values by 1/255 (e.g. 70% opacity is `B3`
  instead of `B2`, the field colour `#B9A6F6` instead of `#BAA7F5`); the three themes now produce identical colours.
- The palette's contrast thresholds are validated: both are required, numbers between 4.5 (text) or 3 (de-emphasised)
  and 21, so a missing or lowered threshold fails the build instead of weakening the contrast check.

### Added

- VSIX version `X.Y.Z.R` with `R = commit count × 10 + channel` (snapshot 0, `rc.K`, release 9), so every later
  build installs over the previous one; `SOURCE_HASH` covers every packaged input, including the licence.
- Part of the [shx-design-themes](https://github.com/shinuexx/shx-design-themes) monorepo: the VSIX is named
  `ShX-Theme-VisualStudio-<version>.vsix` and includes the MIT licence.
- GitHub Actions: `visual-studio.yml` tests and builds on every change; `themes.yml` builds all themes and publishes
  releases for `vX.Y.Z` and `visual-studio-vX.Y.Z` tags.
- Operators and scope resolution (`::`) in teal, local variables in peach and global variables in orange,
  both derived from the DS accents.

- **ShX** colour theme for Visual Studio 2026 (18.x), dark, falling back to the built-in Dark theme.
- All 122 Fluent shell tokens (`Shell`, `ShellInternal`) mapped to the ShX Design System v1.0 palette: navy shell,
  `#111827` panels, primary-cyan accent with page-colour text, neon status bar while loading, building and debugging.
- Editor colours for C++ (IntelliSense semantic tokens), C#/VB (Roslyn), XML, XAML, HTML, CSS, SQL, JSON and regex,
  rainbow brace pairs, and terminal-black Output, Find Results, Immediate and Command windows.
- Python build without the Visual Studio SDK: BuildInfo, `.vstheme`, pkgdef compiler, self-check, HTML preview, VSIX.
