# Changelog

All notable changes to the ShX theme for Vim and Neovim. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
versions: [SemVer](https://semver.org/). Before a release, move the `Unreleased` entries under `## [X.Y.Z] - YYYY-MM-DD`.

## [Unreleased]

## [1.0.0] - 2026-12-10

First release.

### Added

- **shx** colour scheme for Vim 8.2+ (`colors/shx.vim`) and Neovim 0.9+ (`colors/shx.lua`), generated from one table
  of highlight groups and the shared palette `palette/shx.json`, with the syntax roles of the Visual Studio, VS Code
  and JetBrains themes; true colours plus xterm-256 approximations.
- Neovim: tree-sitter captures (0.10 and 0.9 names), LSP semantic tokens, diagnostics, floating windows, terminal
  colours and the groups of gitsigns, indent-blankline, telescope, nvim-cmp and rainbow-delimiters.
- Every group Neovim's default colour scheme colours is set, so none of its colours shows through.
