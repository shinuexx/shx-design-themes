# ShX Theme dla Vim i Neovim

[English](README.md) | **Polski**

Schemat kolorów dla Vima i Neovima w stylu ShX Design System v1.0: bufory w terminalowej czerni `#070D18`, okna pływające i menu w `#111827`, granatowa linia zakładek i nieaktywne linie stanu, neonowe akcenty. Kolory składni są takie same jak w motywach ShX dla Visual Studio, VS Code i IDE JetBrains; powstają ze wspólnej palety [`palette/shx.json`](https://github.com/shinuexx/shx-design-themes/tree/main/palette).

| Plik | Kto go używa |
|---|---|
| `colors/shx.vim` | Vim; w Neovimie tylko przekazuje sterowanie do `shx.lua` |
| `colors/shx.lua` | Neovim: wszystko, co ustawia `shx.vim`, plus tree-sitter, tokeny semantyczne LSP, diagnostyka i popularne wtyczki |
| `buildinfo.json` | dokładny build: wersja, commit, hash źródeł |

Oba pliki ustawiają pełne kolory i najbliższe kolory xterm-256, więc schemat działa też w terminalach bez `termguicolors`, z mniej dokładnymi barwami.

## Instalacja

Rozpakowany folder `shx` jest wtyczką; umieść go w katalogu pakietów:

```bash
# Vim (Windows: ~/vimfiles/pack/shx/start)
mkdir -p ~/.vim/pack/shx/start && unzip ShX-Theme-Vim-<wersja>.zip -d ~/.vim/pack/shx/start
# Neovim (Windows: ~/AppData/Local/nvim-data/site/pack/shx/start)
mkdir -p ~/.local/share/nvim/site/pack/shx/start && unzip ShX-Theme-Vim-<wersja>.zip -d ~/.local/share/nvim/site/pack/shx/start
```

Potem w `.vimrc`:

```vim
set termguicolors
colorscheme shx
```

albo w `init.lua`:

```lua
vim.o.termguicolors = true
vim.cmd.colorscheme('shx')
```

W lazy.nvim wystarczy wskazać folder: `{ dir = '~/sciezka/do/shx', lazy = false, priority = 1000, config = function() vim.cmd.colorscheme('shx') end }`.

## Co obejmuje

- **Vim 8.2+ i Neovim:** grupy edytora (kursor i bieżąca linia, numery linii, kolumny znaków i zwinięć, zaznaczenie, wyszukiwanie, pasujące nawiasy, menu podpowiedzi, linie stanu i zakładek, podziały okien, diffy, pisownia, komunikaty) i standardowe grupy składni (`Comment`, `String`, `Keyword`, `Function`, `Type`, `PreProc`…) oraz `g:terminal_ansi_colors` dla `:terminal`.
- **Neovim 0.9+:** okna pływające, paski okien, capture'y tree-sittera (nazwy z 0.10 i zastąpione nimi nazwy z 0.9), tokeny semantyczne LSP (w tym zmienne lokalne i globalne z clangd), diagnostyka z falistym podkreśleniem i wirtualnym tekstem, odwołania LSP i inlay hints, `terminal_color_0`…`15` oraz grupy gitsigns, indent-blankline, telescope, nvim-cmp i rainbow-delimiters.

## Budowanie

W folderze [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) repozytorium:

```bash
python build.py --only vim   # dist/ShX-Theme-Vim-<wersja>.zip
```

Oba pliki powstają z jednej tabeli grup podświetleń. Build sprawdza, że ustawiona jest każda grupa, którą koloruje domyślny schemat Neovima (`data/neovim.json`, z `src/nvim/highlight_group.c`), że linki prowadzą do grup ustawionych przez schemat, oraz kontrast: tekst i składnia co najmniej 4,5:1 (WCAG AA), komentarze i numery linii celowo tylko 3:1, czyli poniżej AA. Testy ładują schemat w Vimie i Neovimie i odczytują z powrotem każdy kolor.

## Licencja

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
