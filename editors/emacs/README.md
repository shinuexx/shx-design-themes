# ShX Theme for Emacs

**English** | [Polski](README.pl.md)

An Emacs theme in the style of the ShX Design System v1.0: terminal-black buffers `#070D18`, navy tab bar and inactive mode lines, `#111827` header lines, tooltips and completion pop-ups, neon accents. The syntax colours are those of the ShX themes for Visual Studio, VS Code and JetBrains IDEs, generated from the shared palette [`palette/shx.json`](https://github.com/shinuexx/shx-design-themes/tree/main/palette).

| Role | Colour |
|---|---|
| types, links, minibuffer prompt | primary `#38BDF8` |
| keywords | secondary `#A78BFA` |
| functions and built-ins | success `#34D399` |
| strings | warning `#FACC15` |
| numbers, errors | danger `#FB7185` |
| preprocessor, escapes | highlight `#F472B6` |
| operators, negation | teal `#50BFC2` |
| properties / constants | pale secondary / highlight |

## Install

Either:

- **As a package:** `M-x package-install-file RET` and pick `shx-theme.el` from the unzipped `shx-theme` folder.
- **By hand:** copy `shx-theme.el` to `~/.emacs.d/themes/` and add `(add-to-list 'custom-theme-load-path "~/.emacs.d/themes/")` to your init file.

Then:

```elisp
(load-theme 'shx t)
```

`shx-theme-build-info` holds the exact build (version, commit, source hash). The theme does not set fonts; the DS uses Fira Code for code (`(set-face-attribute 'default nil :family "Fira Code")`).

## What it covers

- **Emacs 27.1+:** default text, cursor, region, current line, fringe, line numbers, mode and header lines, tab bar and tab line, minibuffer, isearch and lazy highlights, matching parentheses, links, completions, tooltips, whitespace, all `font-lock-*` faces, diff, compilation, flymake, flyspell, eglot, dired, and the ANSI colours of `ansi-color` and `term`.
- **Emacs 29+:** the `font-lock-*` faces of the tree-sitter modes (function calls, properties, numbers, operators, escapes, brackets, delimiters, punctuation).
- **Packages, when installed:** company, corfu, vertico, orderless, magit, rainbow-delimiters and diff-hl.

## Build

From [`editors/`](https://github.com/shinuexx/shx-design-themes/tree/main/editors) in the repository:

```bash
python build.py --only emacs   # dist/ShX-Theme-Emacs-<version>.zip
```

The build checks contrast: text and syntax at least 4.5:1 (WCAG AA), comments and line numbers deliberately only 3:1, below AA. The tests byte-compile the theme with warnings as errors, load it, load each library the theme styles, and read every face of Emacs itself back.

## Licence

[MIT](https://github.com/shinuexx/shx-design-themes/blob/main/LICENSE)
