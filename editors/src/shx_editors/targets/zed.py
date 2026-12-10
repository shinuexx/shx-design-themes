"""Zed: a theme extension (extension.toml + themes/shx.json), theme schema v0.2.0.

Every colour key of Zed's theme schema is set (data/zed.json lists them, taken from Zed's sources), and
every highlight capture of the grammars built into Zed resolves to a syntax style of the theme.
"""

from __future__ import annotations

import json

from ..buildinfo import BuildInfo
from ..common import ANSI, SHX, UI, X, Color, Contrast, load_data
from . import Files, Target

THEME_FILE = "themes/shx.json"
MANIFEST = "extension.toml"
TRANSPARENT = Color(0, 0, 0, 0)
# Captures that are meant to stay unstyled: "none" switches highlighting off, the rest are plain text.
UNSTYLED_CAPTURES = {"none", "nested", "text", "text.jsx"}


def colors() -> dict[str, Color]:
    p, u, ink = SHX, UI, SHX.text
    status_bar = p.surface2.alpha(0.52).over(p.bg)  # the DS terminal bar, as in the VS Code theme
    out: dict[str, Color] = {
        "border": p.border,
        "border.variant": p.border_solid,
        "border.focused": p.primary.alpha(0.7),
        "border.selected": p.primary.alpha(0.5),
        "border.transparent": TRANSPARENT,
        "border.disabled": p.border_solid,
        "elevated_surface.background": u.raised,
        "surface.background": u.panel,
        "background": u.chrome,
        "element.background": u.raised,
        "element.hover": ink.alpha(0.07),
        "element.active": ink.alpha(0.12),
        "element.selected": p.primary.alpha(0.18),
        "element.disabled": ink.alpha(0.04),
        "element.selection_background": u.selection_a,
        "drop_target.background": p.primary.alpha(0.12),
        "drop_target.border": p.primary,
        "ghost_element.background": TRANSPARENT,
        "ghost_element.hover": ink.alpha(0.07),
        "ghost_element.active": ink.alpha(0.12),
        "ghost_element.selected": p.primary.alpha(0.18),
        "ghost_element.disabled": TRANSPARENT,
        "text": u.text,
        "text.muted": u.muted,
        "text.placeholder": u.faint,
        "text.disabled": ink.alpha(0.36),
        "text.accent": p.primary,
        "icon": u.muted,
        "icon.muted": u.faint,
        "icon.disabled": ink.alpha(0.36),
        "icon.placeholder": u.faint,
        "icon.accent": p.primary,
        "debugger.accent": p.danger,
        "status_bar.background": status_bar,
        "title_bar.background": u.chrome,
        "title_bar.inactive_background": u.chrome,
        "toolbar.background": u.code,
        "tab_bar.background": u.panel,
        "tab.inactive_background": u.panel,
        "tab.active_background": u.code,
        "search.match_background": u.find_highlight_a,
        "search.active_match_background": u.find_match_a,
        "panel.background": u.panel,
        "panel.focused_border": p.primary.alpha(0.5),
        "panel.indent_guide": p.surface2,
        "panel.indent_guide_hover": p.muted.alpha(0.35),
        "panel.indent_guide_active": p.muted.alpha(0.5),
        "panel.overlay_background": u.panel,
        "panel.overlay_hover": ink.alpha(0.07),
        "pane.focused_border": p.primary.alpha(0.35),
        "pane_group.border": p.border_solid,
        "scrollbar.thumb.background": p.muted.alpha(0.2),
        "scrollbar.thumb.hover_background": p.muted.alpha(0.32),
        "scrollbar.thumb.active_background": p.muted.alpha(0.45),
        "scrollbar.thumb.border": TRANSPARENT,
        "scrollbar.track.background": TRANSPARENT,
        "scrollbar.track.border": TRANSPARENT,
        "minimap.thumb.background": p.muted.alpha(0.12),
        "minimap.thumb.hover_background": p.muted.alpha(0.2),
        "minimap.thumb.active_background": p.muted.alpha(0.28),
        "minimap.thumb.border": TRANSPARENT,
        "editor.foreground": u.text,
        "editor.code_lens.foreground": u.muted,
        "editor.background": u.code,
        "editor.gutter.background": u.code,
        "editor.subheader.background": u.panel,
        "editor.active_line.background": u.line_highlight,
        "editor.highlighted_line.background": p.primary.alpha(0.08),
        "editor.debugger_active_line.background": p.warning.alpha(0.16),
        "editor.line_number": u.dim,
        "editor.active_line_number": u.line_number_active,
        "editor.hover_line_number": u.muted,
        "editor.invisible": u.whitespace,
        "editor.wrap_guide": p.surface2,
        "editor.active_wrap_guide": p.surface3,
        "editor.indent_guide": u.indent_guide,
        "editor.indent_guide_active": p.muted.alpha(0.35),
        "editor.document_highlight.read_background": u.word_highlight_a,
        "editor.document_highlight.write_background": p.secondary.alpha(0.22),
        "editor.document_highlight.bracket_background": u.bracket_match_a,
        "editor.diff_hunk.added.background": p.success.alpha(0.12),
        "editor.diff_hunk.added.hollow_background": p.success.alpha(0.05),
        "editor.diff_hunk.added.hollow_border": p.success.alpha(0.5),
        "editor.diff_hunk.deleted.background": p.danger.alpha(0.12),
        "editor.diff_hunk.deleted.hollow_background": p.danger.alpha(0.05),
        "editor.diff_hunk.deleted.hollow_border": p.danger.alpha(0.5),
        "terminal.background": u.code,
        "terminal.foreground": u.text,
        "terminal.ansi.background": u.code,
        "terminal.bright_foreground": ANSI["brightWhite"],
        "terminal.dim_foreground": u.muted,
        "link_text.hover": p.soft(p.primary),
        "version_control.added": p.success,
        "version_control.deleted": p.danger,
        "version_control.modified": p.primary,
        "version_control.renamed": p.secondary,
        "version_control.conflict": p.warning,
        "version_control.ignored": u.faint,
        "version_control.word_added": p.success.alpha(0.25),
        "version_control.word_deleted": p.danger.alpha(0.25),
        "version_control.conflict_marker.ours": p.success.alpha(0.12),
        "version_control.conflict_marker.theirs": p.primary.alpha(0.12),
        "vim.yank.background": u.find_match_a,
        "vim.helix_jump_label.foreground": p.highlight,
    }
    for color in ("black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"):
        bright = "bright" + color[0].upper() + color[1:]
        out[f"terminal.ansi.{color}"] = ANSI[color]
        out[f"terminal.ansi.bright_{color}"] = ANSI[bright]
        out[f"terminal.ansi.dim_{color}"] = ANSI[color].mix(u.code, 0.65)
    # Vim and Helix mode indicators: page-colour text on the accent, like the VS Code badges.
    for mode, accent in (("normal", p.primary), ("insert", p.success), ("replace", p.danger),
                         ("visual", p.secondary), ("visual_line", p.secondary), ("visual_block", p.secondary),
                         ("helix_normal", p.primary), ("helix_select", p.secondary)):
        out[f"vim.{mode}.background"] = accent
        out[f"vim.{mode}.foreground"] = p.bg
    return out


def status() -> dict[str, Color]:
    p, ink = SHX, SHX.text
    accents = {"conflict": p.warning, "created": p.success, "deleted": p.danger, "error": p.danger,
               "hidden": p.faint, "hint": p.muted, "ignored": p.faint, "info": p.primary, "modified": p.primary,
               "predictive": p.faint, "renamed": p.secondary, "success": p.success, "unreachable": p.faint,
               "warning": p.warning}
    quiet = {"hidden", "ignored", "predictive", "unreachable", "hint"}
    out: dict[str, Color] = {}
    for name, accent in accents.items():
        out[name] = accent
        out[f"{name}.background"] = ink.alpha(0.05) if name in quiet else accent.alpha(0.12)
        out[f"{name}.border"] = p.border if name in quiet else accent.alpha(0.5)
    return out


def syntax() -> dict[str, dict]:
    p = SHX

    def style(color: Color, *, italic: bool = False, bold: bool = False) -> dict:
        out: dict = {"color": color.hex_str, "font_style": None, "font_weight": None}
        if italic:
            out["font_style"] = "italic"
        if bold:
            out["font_weight"] = 700
        return out

    s = {
        "attribute": style(X["keyword"]),
        "boolean": style(X["keyword"]),
        "comment": style(X["comment"]),
        "comment.doc": style(X["comment"]),
        "concept": style(X["type"]),
        "constant": style(X["enumMember"]),
        "constant.builtin": style(X["keyword"]),
        "constant.macro": style(X["macro"]),
        "constructor": style(X["type"]),
        "diff.minus": style(p.danger),
        "diff.plus": style(p.success),
        "diff.delta": style(p.warning),
        "embedded": style(X["text"]),
        "emphasis": style(X["text"], italic=True),
        "emphasis.strong": style(X["text"], bold=True),
        "enum": style(X["type"]),
        "function": style(X["function"]),
        "function.decorator": style(X["macro"]),
        "function.special": style(X["macro"]),  # Rust macro calls (println!)
        "hint": style(p.muted),
        "keyword": style(X["keyword"]),
        "keyword.control": style(X["control"]),
        "keyword.directive": style(X["preprocessor"]),
        "keyword.preproc": style(X["preprocessor"]),
        "label": style(X["label"]),
        "lifetime": style(X["label"]),
        "link_text": style(p.primary),
        "link_uri": style(p.primary),
        "markup.heading": style(X["type"], bold=True),
        "markup.link.url": style(p.primary),
        "module": style(X["namespace"]),
        "namespace": style(X["namespace"]),
        "number": style(X["number"]),
        "operator": style(X["operator"]),
        "predictive": style(p.faint, italic=True),
        "preproc": style(X["preprocessor"]),
        "primary": style(X["text"]),
        "property": style(X["field"]),
        "punctuation": style(X["text"]),
        "punctuation.bracket": style(X["text"]),
        "punctuation.delimiter": style(X["text"]),
        "punctuation.list_marker": style(X["macro"]),
        "punctuation.markup": style(p.muted),
        "punctuation.special": style(X["escape"]),  # ${ } in template strings
        "selector": style(X["type"]),
        "selector.pseudo": style(X["type"]),
        "strikethrough": style(p.muted),  # no strikethrough in Zed's highlight styles
        "string": style(X["string"]),
        "string.escape": style(X["escape"]),
        "string.regex": style(X["string"]),
        "string.special": style(X["escape"]),
        "string.special.path": style(X["string"]),
        "string.special.symbol": style(X["enumMember"]),
        "tag": style(X["type"]),
        "text.literal": style(X["string"]),
        "title": style(X["type"], bold=True),
        "type": style(X["type"]),
        "variable": style(X["text"]),
        "variable.member": style(X["field"]),
        "variable.parameter": style(X["parameter"]),
        "variable.special": style(X["keyword"]),  # self, this
        "variant": style(X["enumMember"]),
    }
    return dict(sorted(s.items()))


def theme_family(info: BuildInfo) -> dict:
    style: dict = {"background.appearance": "opaque"}
    style["accents"] = [c.hex_str for c in X["brace"]]  # rainbow brackets and indent guides
    for key, color in {**colors(), **status()}.items():
        style[key] = color.hex_str
    players = [(SHX.primary, UI.selection_a)]
    for accent in (SHX.secondary, SHX.success, SHX.warning, SHX.highlight, SHX.danger, SHX.teal, SHX.orange):
        players.append((accent, accent.alpha(0.24)))
    style["players"] = [{"cursor": c.hex_str, "background": c.hex_str, "selection": sel.hex_str}
                        for c, sel in players]
    style["syntax"] = syntax()
    return {
        "$schema": load_data("zed")["schema"],
        "name": "ShX",
        "author": "ShInUeXx",
        "themes": [{"name": "ShX", "appearance": "dark", "style": style}],
    }


def manifest(info: BuildInfo) -> str:
    def q(s: str) -> str:
        return json.dumps(s)  # a TOML basic string has JSON's escapes

    return (
        f"# {info.summary()}\n"
        f"id = {q('shx-theme')}\n"
        f"name = {q('ShX Theme')}\n"
        f"version = {q(info.version)}\n"
        "schema_version = 1\n"
        f"authors = [{q('ShInUeXx')}]\n"
        f"description = {q('ShX Design System: navy chrome, terminal-black editor, neon accents.')}\n"
        f"repository = {q(info.repo_url)}\n"
    )


def build(info: BuildInfo) -> Files:
    return {
        MANIFEST: manifest(info).encode("utf-8"),
        THEME_FILE: (json.dumps(theme_family(info), indent=2) + "\n").encode("utf-8"),
    }


def best_key(capture: str, keys: list[str]) -> str | None:
    """Zed's rule (language/src/highlight_map.rs): a key matches when each of its parts occurs among the
    capture's parts, in order; the key with the most parts wins."""
    best, best_len = None, 0
    for key in keys:
        parts = iter(capture.split("."))
        if all(any(part == key_part for part in parts) for key_part in key.split(".")):
            n = key.count(".") + 1
            if n > best_len:
                best, best_len = key, n
    return best


def check(files: Files) -> str:
    known = load_data("zed")
    family = json.loads(files[THEME_FILE])
    style = family["themes"][0]["style"]
    colour_keys = set(known["colors"]) | set(known["status"])
    allowed = colour_keys | set(known["style"])
    unknown = set(style) - allowed
    deprecated = set(style) & set(known["deprecated"])
    missing = colour_keys - set(known["deprecated"]) - set(style)
    if unknown or deprecated or missing:
        raise SystemExit(f"Zed: unknown keys {sorted(unknown)}, deprecated {sorted(deprecated)}, "
                         f"missing {sorted(missing)}")
    keys = list(style["syntax"])
    unused = [k for k in keys if k not in known["syntax"] and not any(best_key(c, [k]) for c in known["captures"])]
    if unused:
        raise SystemExit(f"Zed: syntax styles no theme or grammar uses: {unused}")
    unstyled = [c for c in known["captures"] if c not in UNSTYLED_CAPTURES and not best_key(c, keys)]
    if unstyled:
        raise SystemExit(f"Zed: captures without a syntax style: {unstyled}")
    if not files[MANIFEST].decode().count('schema_version = 1'):
        raise SystemExit("Zed: extension.toml needs schema_version = 1")

    c = Contrast()
    code = UI.code
    for key, s in style["syntax"].items():
        fg = Color.hex(s["color"])
        if key in ("comment", "comment.doc", "predictive", "punctuation.markup", "hint"):
            c.deemphasised(f"syntax {key}", fg, code)
        else:
            c.text(f"syntax {key}", fg, code)
    c.text("editor text", UI.text, code)
    c.deemphasised("line numbers", UI.dim, code)
    c.text("active line number", UI.line_number_active, UI.line_highlight)
    c.text("text on panel", UI.text, UI.panel)
    c.text("muted text on panel", UI.muted, UI.panel)
    c.deemphasised("placeholder text", UI.faint, UI.raised)
    for mode in ("normal", "insert", "replace", "visual"):
        c.text(f"vim {mode} mode", Color.hex(style[f"vim.{mode}.foreground"]), Color.hex(style[f"vim.{mode}.background"]))
    return (f"{len(style) - 4} colours (every non-deprecated key of the schema), {len(keys)} syntax styles covering "
            f"the {len(known['captures'])} captures of Zed's grammars, " + c.check("Zed"))


TARGET = Target(
    id="zed",
    title="Zed",
    artifact="Zed",
    folder="shx-theme",
    supports="Zed with theme schema v0.2.0",
    build=build,
    check=check,
)
