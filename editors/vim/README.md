# ShX Theme for Vim and Neovim

**English** | [Polski](README.pl.md)

A colour scheme for Vim and Neovim in the style of the ShX Design System v1.0: terminal-black buffers `#070D18`, `#111827` floating windows and menus, navy tab line and inactive status lines, neon accents. The syntax colours are those of the ShX themes for Visual Studio, VS Code and JetBrains IDEs, generated from the shared palette [`palette/shx.json`](https://github.com/shinuexx/shx-design-themes/tree/main/palette).

| File | Used by |
|---|---|
| `colors/shx.vim` | Vim; in Neovim it only hands over to `shx.lua` |
| `colors/shx.lua` | Neovim: everything `shx.vim` sets plus tree-sitter, LSP semantic tokens, diagnostics and popular plugins |
| `buildinfo.json` | the exact build: version, commit, source hash |

Both files set true colours and the nearest xterm-256 colours, so the scheme also works in terminals without `termguicolors`, with less precise colours.

## Install

The unzipped `shx` folder is a plugin; put it into a package directory:

```bash
# Vim (Windows: ~/vimfiles/pack/shx/start)
mkdir -p ~/.vim/pack/shx/start && unzip ShX-Theme-Vim-<version>.zip -d ~/.vim/pack/shx/start
# Neovim (Windows: ~/AppData/Local/nvim-data/site/pack/shx/start)
mkdir -p ~/.local/share/nvim/site/pack/shx/start && unzip ShX-Theme-Vim-<version>.zip -d ~/.local/share/nvim/site/pack/shx/start
```

Then in `.vimrc`:

```vim
set termguicolors
colorscheme shx
```

or in `init.lua`:

```lua
vim.o.termguicolors = true
vim.cmd.colorscheme('shx')
```

With lazy.nvim, point a spec at the folder instead: `{ dir = '~/path/to/shx', lazy = false, priority = 1000, config = function() vim.cmd.colorscheme('shx') end }`.

## What it covers

- **Vim 8.2+ and Neovim:** the editor groups (cursor and current line, line numbers, sign and fold columns, visual selection, search, matching parentheses, popup menu, status and tab lines, splits, diffs, spelling, messages) and the standard syntax groups (`Comment`, `String`, `Keyword`, `Function`, `Type`, `PreProc`…), plus `g:terminal_ansi_colors` for `:terminal`.
- **Neovim 0.9+:** floating windows, window bars, tree-sitter captures (the 0.10 names and the 0.9 ones they replaced), LSP semantic tokens (including clangd's local and global variables), diagnostics with undercurls and virtual text, LSP references and inlay hints, `terminal_color_0`…`15`, and the groups of gitsigns, indent-blankline, telescope, nvim-cmp and rainbow-delimiters.

## Build

From [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) in the repository:

```bash
python build.py --only vim   # dist/ShX-Theme-Vim-<version>.zip
```

Both files come from one table of highlight groups. The build checks that every group Neovim's default colour scheme colours is set (`data/neovim.json`, from `src/nvim/highlight_group.c`), that links point to groups the scheme sets, and contrast: text and syntax at least 4.5:1 (WCAG AA), comments and line numbers deliberately only 3:1, below AA. The tests load the scheme in Vim and Neovim and read every colour back.

## Licence

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
