"""Emacs: shx-theme.el, a deftheme for Emacs 27.1+ (the font-lock faces Emacs 29 added are set too).

Faces of built-in libraries are listed with the library that defines them, so the check in CI can load each
library and verify that the face exists (tests/test_editors.py). Faces of popular packages (company, corfu,
vertico, orderless, magit, rainbow-delimiters, diff-hl) apply when those packages are installed.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..buildinfo import BuildInfo
from ..common import ANSI, SHX, UI, X, Color, Contrast, header, hex6, lines
from . import Files, Target

FILE = "shx-theme.el"


@dataclass(frozen=True)
class Face:
    fg: Color | None = None
    bg: Color | None = None
    bold: bool = False
    italic: bool = False
    underline: Color | str | bool | None = None  # True, a colour, or "wave:<colour>" via wave()
    strike: bool = False
    box: Color | None = None
    inherit: str | None = None
    extend: bool = False


def wave(c: Color) -> str:
    return f"wave:{hex6(c)}"


# Library (None: preloaded) -> faces it defines. A face of a package outside Emacs is under "package".
def faces() -> dict[str, dict[str, Face]]:
    p, u = SHX, UI
    status_bar = p.surface2.alpha(0.52).over(p.bg)
    border = p.border.over(u.panel)
    out: dict[str, dict[str, Face]] = {}

    def lib(name: str | None, entries: dict[str, Face]) -> None:
        out[name or ""] = entries

    lib(None, {
        "default": Face(fg=u.text, bg=u.code),
        "cursor": Face(bg=u.cursor),
        "region": Face(bg=u.selection, extend=True),
        "secondary-selection": Face(bg=u.inactive_selection, extend=True),
        "highlight": Face(bg=u.word_highlight),
        "fringe": Face(fg=u.dim, bg=u.code),
        "vertical-border": Face(fg=p.border_solid),
        "window-divider": Face(fg=p.border_solid),
        "window-divider-first-pixel": Face(fg=p.border_solid),
        "window-divider-last-pixel": Face(fg=p.border_solid),
        "internal-border": Face(bg=u.chrome),
        "line-number": Face(fg=u.dim, bg=u.code),
        "line-number-current-line": Face(fg=u.line_number_active, bg=u.line_highlight, bold=True),
        "mode-line": Face(fg=u.text, bg=status_bar, box=border),
        "mode-line-inactive": Face(fg=u.muted, bg=u.chrome, box=p.border_solid),
        "mode-line-highlight": Face(box=p.primary),
        "mode-line-emphasis": Face(bold=True),
        "mode-line-buffer-id": Face(fg=p.primary, bold=True),
        "header-line": Face(fg=u.muted, bg=u.panel),
        "minibuffer-prompt": Face(fg=p.primary, bold=True),
        "link": Face(fg=p.primary, underline=True),
        "link-visited": Face(fg=p.secondary, underline=True),
        "error": Face(fg=p.danger, bold=True),
        "warning": Face(fg=p.warning, bold=True),
        "success": Face(fg=p.success, bold=True),
        "shadow": Face(fg=u.faint),
        "escape-glyph": Face(fg=X["escape"]),
        "homoglyph": Face(fg=X["escape"]),
        "nobreak-space": Face(fg=X["escape"], underline=True),
        "nobreak-hyphen": Face(fg=X["escape"]),
        "trailing-whitespace": Face(bg=p.danger.alpha(0.3).over(u.code)),
        "tooltip": Face(fg=u.text, bg=u.panel),
        "match": Face(fg=u.text, bg=u.find_match),
        "isearch": Face(fg=p.bg, bg=p.warning, bold=True),
        "isearch-fail": Face(fg=p.danger, bg=u.deleted_bg),
        "lazy-highlight": Face(fg=u.text, bg=u.find_match),
        "query-replace": Face(inherit="isearch"),
        "completions-common-part": Face(fg=p.primary),
        "completions-first-difference": Face(bold=True),
        "completions-annotations": Face(fg=u.faint, italic=True),
        "help-key-binding": Face(fg=p.primary, bg=u.raised, box=p.border_solid),
        "button": Face(fg=p.primary, underline=True),
        "font-lock-builtin-face": Face(fg=X["function"]),
        "font-lock-comment-face": Face(fg=X["comment"]),
        "font-lock-comment-delimiter-face": Face(fg=X["comment"]),
        "font-lock-constant-face": Face(fg=X["enumMember"]),
        "font-lock-doc-face": Face(fg=X["comment"]),
        "font-lock-doc-markup-face": Face(fg=X["docTag"]),
        "font-lock-function-name-face": Face(fg=X["function"]),
        "font-lock-keyword-face": Face(fg=X["keyword"]),
        "font-lock-negation-char-face": Face(fg=X["operator"]),
        "font-lock-preprocessor-face": Face(fg=X["preprocessor"]),
        "font-lock-string-face": Face(fg=X["string"]),
        "font-lock-type-face": Face(fg=X["type"]),
        "font-lock-variable-name-face": Face(fg=X["text"]),
        "font-lock-warning-face": Face(fg=p.warning, bold=True),
        "font-lock-regexp-grouping-backslash": Face(fg=X["escape"]),
        "font-lock-regexp-grouping-construct": Face(fg=X["escape"]),
        "show-paren-match": Face(bg=u.bracket_match, bold=True),
        "show-paren-mismatch": Face(fg=p.bg, bg=p.danger),
        "tab-bar": Face(fg=u.muted, bg=u.chrome),
        "tab-bar-tab": Face(fg=u.text, bg=u.code, bold=True),
        "tab-bar-tab-inactive": Face(fg=u.muted, bg=u.panel),
        "tab-line": Face(fg=u.muted, bg=u.chrome),
        "fill-column-indicator": Face(fg=p.surface2),
    })
    # Emacs 29 (tree-sitter modes); older versions ignore them.
    lib("emacs-29", {
        "font-lock-function-call-face": Face(fg=X["function"]),
        "font-lock-variable-use-face": Face(fg=X["text"]),
        "font-lock-property-name-face": Face(fg=X["field"]),
        "font-lock-property-use-face": Face(fg=X["field"]),
        "font-lock-number-face": Face(fg=X["number"]),
        "font-lock-operator-face": Face(fg=X["operator"]),
        "font-lock-escape-face": Face(fg=X["escape"]),
        "font-lock-bracket-face": Face(fg=X["text"]),
        "font-lock-delimiter-face": Face(fg=X["text"]),
        "font-lock-punctuation-face": Face(fg=X["text"]),
        "font-lock-misc-punctuation-face": Face(fg=X["text"]),
        "font-lock-regexp-face": Face(fg=X["string"]),
    })
    lib("hl-line", {"hl-line": Face(bg=u.line_highlight, extend=True)})
    lib("tab-line", {
        "tab-line-tab": Face(fg=u.muted, bg=u.panel),
        "tab-line-tab-current": Face(fg=u.text, bg=u.code, bold=True),
        "tab-line-tab-inactive": Face(fg=u.muted, bg=u.panel),
        "tab-line-highlight": Face(fg=u.text, bg=u.raised),
    })
    lib("diff-mode", {
        "diff-added": Face(fg=p.success, bg=u.added_bg, extend=True),
        "diff-removed": Face(fg=p.danger, bg=u.deleted_bg, extend=True),
        "diff-changed": Face(fg=p.warning, extend=True),
        "diff-refine-added": Face(fg=u.text, bg=p.success.alpha(0.35).over(u.code)),
        "diff-refine-removed": Face(fg=u.text, bg=p.danger.alpha(0.35).over(u.code)),
        "diff-refine-changed": Face(fg=u.text, bg=p.primary.alpha(0.3).over(u.code)),
        "diff-header": Face(fg=u.muted, bg=u.panel, extend=True),
        "diff-file-header": Face(fg=p.primary, bg=u.panel, bold=True, extend=True),
        "diff-hunk-header": Face(fg=p.secondary, bg=u.panel, extend=True),
        "diff-context": Face(fg=u.muted),
        "diff-indicator-added": Face(fg=p.success),
        "diff-indicator-removed": Face(fg=p.danger),
    })
    lib("compile", {
        "compilation-error": Face(fg=p.danger, bold=True),
        "compilation-warning": Face(fg=p.warning, bold=True),
        "compilation-info": Face(fg=p.success),
        "compilation-line-number": Face(fg=u.muted),
        "compilation-column-number": Face(fg=u.muted),
        "compilation-mode-line-exit": Face(fg=p.success, bold=True),
        "compilation-mode-line-fail": Face(fg=p.danger, bold=True),
        "compilation-mode-line-run": Face(fg=p.warning, bold=True),
    })
    lib("flymake", {
        "flymake-error": Face(underline=wave(p.danger)),
        "flymake-warning": Face(underline=wave(p.warning)),
        "flymake-note": Face(underline=wave(p.primary)),
    })
    lib("flyspell", {
        "flyspell-incorrect": Face(underline=wave(p.danger)),
        "flyspell-duplicate": Face(underline=wave(p.warning)),
    })
    lib("eglot", {
        "eglot-highlight-symbol-face": Face(bg=u.word_highlight, bold=True),
        "eglot-inlay-hint-face": Face(fg=u.faint, italic=True),
    })
    lib("whitespace", {
        "whitespace-space": Face(fg=u.whitespace),
        "whitespace-tab": Face(fg=u.whitespace),
        "whitespace-newline": Face(fg=u.whitespace),
        "whitespace-trailing": Face(bg=p.danger.alpha(0.3).over(u.code)),
        "whitespace-line": Face(bg=p.warning.alpha(0.12).over(u.code)),
        "whitespace-indentation": Face(fg=u.whitespace),
        "whitespace-empty": Face(bg=p.warning.alpha(0.12).over(u.code)),
    })
    lib("dired", {
        "dired-directory": Face(fg=p.primary, bold=True),
        "dired-symlink": Face(fg=p.teal),
        "dired-header": Face(fg=p.secondary, bold=True),
        "dired-mark": Face(fg=p.warning, bold=True),
        "dired-marked": Face(fg=p.warning),
        "dired-flagged": Face(fg=p.danger),
        "dired-ignored": Face(fg=u.faint),
    })
    lib("ansi-color", _ansi_faces("ansi-color"))
    lib("term", _ansi_faces("term-color"))
    lib("package", {
        # rainbow-delimiters: the three bracket colours, repeated
        **{f"rainbow-delimiters-depth-{i}-face": Face(fg=X["brace"][(i - 1) % 3]) for i in range(1, 10)},
        "rainbow-delimiters-unmatched-face": Face(fg=X["error"], bold=True),
        "company-tooltip": Face(fg=u.text, bg=u.panel),
        "company-tooltip-selection": Face(bg=p.primary.alpha(0.18).over(u.panel), bold=True),
        "company-tooltip-common": Face(fg=p.primary),
        "company-tooltip-annotation": Face(fg=u.muted),
        "company-scrollbar-bg": Face(bg=u.raised),
        "company-scrollbar-fg": Face(bg=p.muted.alpha(0.45).over(u.panel)),
        "corfu-default": Face(fg=u.text, bg=u.panel),
        "corfu-current": Face(bg=p.primary.alpha(0.18).over(u.panel), bold=True),
        "corfu-border": Face(bg=border),
        "vertico-current": Face(bg=p.primary.alpha(0.18).over(u.code), extend=True),
        "orderless-match-face-0": Face(fg=p.primary, bold=True),
        "orderless-match-face-1": Face(fg=p.secondary, bold=True),
        "orderless-match-face-2": Face(fg=p.success, bold=True),
        "orderless-match-face-3": Face(fg=p.warning, bold=True),
        "magit-section-highlight": Face(bg=u.line_highlight, extend=True),
        "magit-diff-added": Face(fg=p.success, bg=u.added_bg, extend=True),
        "magit-diff-added-highlight": Face(fg=p.success, bg=u.added_bg, extend=True),
        "magit-diff-removed": Face(fg=p.danger, bg=u.deleted_bg, extend=True),
        "magit-diff-removed-highlight": Face(fg=p.danger, bg=u.deleted_bg, extend=True),
        "magit-diff-context-highlight": Face(fg=u.muted, bg=u.line_highlight, extend=True),
        "magit-branch-local": Face(fg=p.primary),
        "magit-branch-remote": Face(fg=p.success),
        "magit-hash": Face(fg=u.faint),
        "diff-hl-insert": Face(fg=p.success, bg=p.success),
        "diff-hl-change": Face(fg=p.primary, bg=p.primary),
        "diff-hl-delete": Face(fg=p.danger, bg=p.danger),
    })
    return out


def _ansi_faces(prefix: str) -> dict[str, Face]:
    names = {"black": "black", "red": "red", "green": "green", "yellow": "yellow", "blue": "blue",
             "magenta": "magenta", "cyan": "cyan", "white": "white"}
    out = {}
    for name in names:
        bright = "bright" + name[0].upper() + name[1:]
        out[f"{prefix}-{name}"] = Face(fg=ANSI[name], bg=ANSI[name])
        out[f"{prefix}-bright-{name}"] = Face(fg=ANSI[bright], bg=ANSI[bright])
    return out


def elisp_attrs(face: Face) -> str:
    out = []
    if face.inherit:
        out.append(f":inherit {face.inherit}")
    if face.fg:
        out.append(f':foreground "{hex6(face.fg)}"')
    if face.bg:
        out.append(f':background "{hex6(face.bg)}"')
    if face.bold:
        out.append(":weight bold")
    if face.italic:
        out.append(":slant italic")
    if face.underline is True:
        out.append(":underline t")
    elif isinstance(face.underline, str) and face.underline.startswith("wave:"):
        out.append(f':underline (:style wave :color "{face.underline[5:]}")')
    elif isinstance(face.underline, Color):
        out.append(f':underline "{hex6(face.underline)}"')
    if face.strike:
        out.append(":strike-through t")
    if face.box:
        out.append(f':box (:line-width -1 :color "{hex6(face.box)}")')
    if face.extend:
        out.append(":extend t")
    return " ".join(out)


def render(info: BuildInfo) -> str:
    all_faces = faces()
    face_lines = []
    for library, entries in all_faces.items():
        if not entries:
            continue
        label = {"": "Built in", "emacs-29": "Emacs 29 (tree-sitter modes)", "package": "Packages"}.get(
            library, library)
        face_lines.append(f"   ;; {label}")
        for name, face in entries.items():
            face_lines.append(f"   '({name} ((t ({elisp_attrs(face)}))))")
    ansi_vector = " ".join(f'"{hex6(c)}"' for c in list(ANSI.values())[:8])
    version_header = info.base_version  # package.el parses X.Y.Z-SNAPSHOT, not the +sha build suffix
    summary = info.summary().replace("\\", "\\\\").replace('"', '\\"')
    return lines(
        ";;; shx-theme.el --- ShX Design System colour theme  -*- lexical-binding: t; -*-",
        "",
        ";; Copyright (C) 2026 ShInUeXx",
        "",
        ";; Author: ShInUeXx",
        f";; URL: {info.repo_url}",
        f";; Version: {version_header}",
        ';; Package-Requires: ((emacs "27.1"))',
        ";; Keywords: faces",
        ";; SPDX-License-Identifier: MIT",
        "",
        ";; This file is not part of GNU Emacs.",
        "",
        ";;; Commentary:",
        "",
        [f";; {line}" for line in header(info, "Emacs")],
        ";;",
        ";; Navy chrome, terminal-black buffers, neon accents: the syntax colours of the",
        ";; Visual Studio, VS Code and JetBrains ShX themes.  Load with (load-theme 'shx t).",
        "",
        ";;; Code:",
        "",
        '(deftheme shx "ShX Design System v1.0: navy chrome, terminal-black buffers, neon accents.")',
        "",
        f'(defconst shx-theme-build-info "{summary}"',
        '  "The ShX theme build: version, channel, commit and source hash.")',
        "",
        "(custom-theme-set-faces",
        "   'shx",
        face_lines,
        "   )",
        "",
        "(custom-theme-set-variables",
        "   'shx",
        f"   '(ansi-color-names-vector [{ansi_vector}]))",
        "",
        ";;;###autoload",
        "(when (and (boundp 'custom-theme-load-path) load-file-name)",
        "  (add-to-list 'custom-theme-load-path",
        "               (file-name-as-directory (file-name-directory load-file-name))))",
        "",
        "(provide-theme 'shx)",
        "",
        ";;; shx-theme.el ends here",
    )


def build(info: BuildInfo) -> Files:
    return {FILE: render(info).encode("utf-8")}


def expected() -> dict[str, tuple[str | None, str | None, str | None]]:
    """Face -> (library, foreground, background) for the faces of Emacs itself: what the load test checks."""
    out = {}
    for library, entries in faces().items():
        if library == "package":
            continue
        for name, face in entries.items():
            out[name] = (library or None, hex6(face.fg) if face.fg else None, hex6(face.bg) if face.bg else None)
    return out


def check(files: Files) -> str:
    text = files[FILE].decode()
    errors = []
    names = [n for entries in faces().values() for n in entries]
    duplicates = sorted({n for n in names if names.count(n) > 1})
    if duplicates:
        errors.append(f"faces set twice: {duplicates}")
    if text.count("(") != text.count(")"):
        errors.append("unbalanced parentheses")
    for needed in ("(deftheme shx", "(provide-theme 'shx)", "lexical-binding: t"):
        if needed not in text:
            errors.append(f"missing {needed}")
    if errors:
        raise SystemExit("Emacs:\n  " + "\n  ".join(errors))

    c = Contrast()
    deemph = {"font-lock-comment-face", "font-lock-comment-delimiter-face", "font-lock-doc-face", "line-number",
              "shadow", "completions-annotations", "fringe", "eglot-inlay-hint-face", "magit-hash", "dired-ignored",
              "compilation-line-number", "compilation-column-number"}
    skip = {"vertical-border", "window-divider", "window-divider-first-pixel", "window-divider-last-pixel",
            "fill-column-indicator", "diff-hl-insert", "diff-hl-change", "diff-hl-delete"}
    for library, entries in faces().items():
        for name, face in entries.items():
            if not face.fg or name in skip or name.startswith(("whitespace-", "ansi-color-", "term-color-")):
                continue
            bg = face.bg or UI.code
            (c.deemphasised if name in deemph else c.text)(name, face.fg, bg)
    for name, color in ANSI.items():
        if name not in ("black", "brightBlack"):
            c.text(f"ansi {name}", color, UI.code)
    return f"{len(names)} faces ({len(expected())} of Emacs itself), " + c.check("Emacs")


TARGET = Target(
    id="emacs",
    title="Emacs",
    artifact="Emacs",
    folder="shx-theme",
    supports="Emacs 27.1+ (Emacs 29 tree-sitter faces included)",
    build=build,
    check=check,
)
