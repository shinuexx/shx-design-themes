# Changelog

All notable changes to the ShX theme for JetBrains IDEs. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
versions: [SemVer](https://semver.org/). Before a release, move the `Unreleased` entries under `## [X.Y.Z] - YYYY-MM-DD`.

## [Unreleased]

## [1.0.0] - 2026-12-10

First release.

### Added

- **ShX** dark Islands theme for IntelliJ-based IDEs 2025.3+, built on Islands Dark: terminal-black editor,
  `#111827` tool windows and dialogs, `#1F2937` main window and popups, primary-tinted selected tabs, DS buttons.
- **ShX** editor colour scheme with the syntax roles of the Visual Studio and VS Code themes (operators in teal,
  local and global variables in peach and orange), language colours for C/C++, Kotlin, Java, Python, JavaScript,
  TypeScript, Rust, Go, markup, CSS, JSON, YAML and Markdown, and ANSI console colours from the DS accents.
- Colours from the shared palette `palette/shx.json`, with checks for palette parity, known UI and scheme keys and
  contrast; HTML preview with the same C++ sample as the other themes.
- `ShX-Theme-JetBrains-<version>.zip`, verified with the JetBrains Plugin Verifier on IntelliJ IDEA 2025.3 and
  2026.3. Plugin versions `X.Y.Z`, `X.Y.Z-rc.K` and `X.Y.Z-SNAPSHOT.<commit count>`, ordered snapshot < rc < release
  by the IDE; the plugin logs its BuildInfo `summary()` at startup.
