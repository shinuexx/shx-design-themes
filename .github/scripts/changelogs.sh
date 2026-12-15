#!/usr/bin/env bash
# Prints the "Title=path/CHANGELOG.md" entries of the themes a release contains, one per line, in release order.
#   changelogs.sh VS CODE JB ED     (each true or false, as planned by themes.yml)
set -euo pipefail

if [ "$1" = true ]; then echo "ShX for Visual Studio 2026=visual-studio/CHANGELOG.md"; fi
if [ "$2" = true ]; then echo "ShX for VS Code=vscode/CHANGELOG.md"; fi
if [ "$3" = true ]; then echo "ShX for JetBrains IDEs=jetbrains/CHANGELOG.md"; fi
if [ "$4" = true ]; then
  echo "ShX for Windows Terminal=editors/windows-terminal/CHANGELOG.md"
  echo "ShX for Zed=editors/zed/CHANGELOG.md"
  echo "ShX for Sublime Text=editors/sublime-text/CHANGELOG.md"
  echo "ShX for Vim and Neovim=editors/vim/CHANGELOG.md"
  echo "ShX for Emacs=editors/emacs/CHANGELOG.md"
  echo "ShX for Notepad++=editors/notepad-plus-plus/CHANGELOG.md"
  echo "ShX for Eclipse=editors/eclipse/CHANGELOG.md"
  echo "ShX for Qt Creator=editors/qt-creator/CHANGELOG.md"
fi
