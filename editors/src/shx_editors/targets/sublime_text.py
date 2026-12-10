"""Sublime Text 4: ShX.sublime-color-scheme, loose and packed as "ShX Theme.sublime-package".

The rules use the TextMate scopes of the VS Code theme plus the names of Sublime's own scope naming
guidelines (variable.function for calls, meta.annotation, entity.name.constant...). Colours are variables,
so a rule reads var(keyword), not a hex value.
"""

from __future__ import annotations

import json
import re

from ..buildinfo import BuildInfo
from ..common import BLACK, SHX, UI, X, Color, Contrast, load_data, zip_bytes, zip_stamp
from . import Files, Target

SCHEME = "ShX.sublime-color-scheme"
PACKAGE = "ShX Theme.sublime-package"


def variables() -> dict[str, Color]:
    p = SHX
    v: dict[str, Color] = {name: X[name] for name in ("text", "operator", "local", "global", "comment", "docTag",
                                                      "keyword", "control", "preprocessor", "macro", "type",
                                                      "function", "parameter", "field", "enumMember", "namespace",
                                                      "string", "escape", "number", "label", "excluded", "error")}
    for i, c in enumerate(X["brace"], 1):
        v[f"brace{i}"] = c
    v.update({"bg": UI.code, "chrome": UI.chrome, "panel": UI.panel, "raised": UI.raised, "muted": UI.muted,
              "faint": UI.faint, "dim": UI.dim, "primary": p.primary, "success": p.success, "warning": p.warning,
              "danger": p.danger, "highlight": p.highlight})
    return v


def globals_() -> dict[str, str]:
    p, u = SHX, UI
    popup_css = (f"html {{ background-color: {u.panel.hex_str}; color: {u.text.hex_str}; }} "
                 f"a {{ color: {p.primary.hex_str}; }} code {{ background-color: {u.code.hex_str}; }}")
    return {
        "background": "var(bg)",
        "foreground": "var(text)",
        "invisibles": u.whitespace.hex_str,
        "caret": u.cursor.hex_str,
        "block_caret": u.cursor.alpha(0.6).hex_str,
        "line_highlight": u.line_highlight.hex_str,
        "misspelling": "var(danger)",
        "fold_marker": "var(muted)",
        "minimap_border": p.muted.alpha(0.28).hex_str,
        "accent": "var(primary)",
        "popup_css": popup_css,
        "phantom_css": popup_css,
        "gutter": "var(bg)",
        "gutter_foreground": "var(dim)",
        "gutter_foreground_highlight": "var(primary)",
        "line_diff_width": "2",
        "line_diff_added": "var(success)",
        "line_diff_modified": "var(primary)",
        "line_diff_deleted": "var(danger)",
        "selection": u.selection_a.hex_str,
        "inactive_selection": u.inactive_selection_a.hex_str,
        "selection_border_width": "0",
        "highlight": "var(warning)",
        "find_highlight": "var(warning)",
        "find_highlight_foreground": p.bg.hex_str,  # page-colour text on the accent
        "scroll_highlight": p.warning.alpha(0.7).hex_str,
        "scroll_selected_highlight": p.primary.alpha(0.7).hex_str,
        "rulers": p.surface2.hex_str,
        "guide": u.indent_guide.hex_str,
        "active_guide": u.indent_guide_active.hex_str,
        "stack_guide": p.muted.alpha(0.2).hex_str,
        "brackets_options": "underline",
        "brackets_foreground": "var(primary)",
        "bracket_contents_options": "underline",
        "bracket_contents_foreground": p.primary.alpha(0.6).hex_str,
        "tags_options": "stippled_underline",
        "tags_foreground": "var(primary)",
        "shadow": BLACK.alpha(0.28).hex_str,
        "shadow_width": "6",
    }


def rule(name: str, scopes: list[str], color: str, font_style: str | None = None) -> dict:
    out = {"name": name, "scope": ", ".join(scopes), "foreground": f"var({color})"}
    if font_style:
        out["font_style"] = font_style
    return out


def rules() -> list[dict]:
    return [
        rule("Comments", ["comment", "punctuation.definition.comment"], "comment"),
        rule("Documentation tags", ["comment.block.documentation storage.type", "entity.name.tag.documentation",
                                    "keyword.other.documentation", "comment entity.name.tag"], "docTag"),
        rule("Strings", ["string", "punctuation.definition.string", "meta.string"], "string"),
        rule("Escapes and placeholders", ["constant.character.escape", "constant.other.placeholder",
                                          "constant.character.format.placeholder",
                                          "punctuation.section.interpolation", "punctuation.definition.template-expression",
                                          "punctuation.section.embedded"], "escape"),
        rule("Interpolated code", ["meta.interpolation", "source.embedded", "meta.embedded"], "text"),
        rule("Numbers", ["constant.numeric", "keyword.other.unit", "constant.other.color"], "number"),
        rule("Language constants", ["constant.language", "variable.language", "support.constant.language"], "keyword"),
        rule("Enum members and constants", ["entity.name.constant", "variable.other.constant", "constant.other.enum",
                                            "variable.other.enummember", "support.constant", "constant.other.symbol"],
             "enumMember"),
        rule("Keywords and storage", ["keyword", "storage", "storage.type", "storage.modifier", "keyword.declaration",
                                      "keyword.operator.word", "keyword.operator.new", "keyword.operator.wordlike",
                                      "keyword.operator.logical.python"], "keyword"),
        rule("Control flow", ["keyword.control", "keyword.control.flow", "keyword.control.conditional",
                              "keyword.control.loop", "keyword.control.exception"], "control"),
        rule("Punctuation", ["punctuation", "punctuation.separator", "punctuation.terminator",
                             "punctuation.section"], "text"),
        rule("Operators, scope resolution and member access", ["keyword.operator", "punctuation.accessor",
                                                               "punctuation.separator.namespace",
                                                               "punctuation.separator.scope-resolution"], "operator"),
        rule("Preprocessor", ["keyword.control.directive", "meta.preprocessor", "punctuation.definition.directive",
                              "keyword.control.import.c", "keyword.control.import.c++",
                              "keyword.other.preprocessor"], "preprocessor"),
        rule("Macros, decorators, attributes", ["entity.name.function.preprocessor", "support.function.macro",
                                                "meta.annotation", "variable.annotation",
                                                "punctuation.definition.annotation", "entity.name.function.decorator",
                                                "meta.decorator", "punctuation.decorator", "meta.attribute"], "macro"),
        rule("Types", ["entity.name.type", "entity.name.class", "entity.name.struct", "entity.name.enum",
                       "entity.name.union", "entity.name.interface", "entity.name.trait", "entity.name.impl",
                       "entity.other.inherited-class", "support.type", "support.class", "storage.type.primitive",
                       "storage.type.built-in", "variable.other.type"], "type"),
        rule("Functions", ["entity.name.function", "variable.function", "support.function",
                           "meta.function-call entity.name.function", "entity.name.function.constructor"], "function"),
        rule("Parameters", ["variable.parameter", "meta.function.parameters variable"], "parameter"),
        rule("Fields and properties", ["variable.other.member", "variable.other.property",
                                       "variable.other.object.property", "entity.name.variable.field",
                                       "support.variable.property", "meta.mapping.key string",
                                       "entity.name.tag.yaml"], "field"),
        rule("Variables", ["variable", "variable.other", "variable.other.readwrite", "entity.name.variable"], "text"),
        rule("Local variables", ["variable.other.local"], "local"),
        rule("Global variables", ["variable.other.global"], "global"),
        rule("Namespaces and modules", ["entity.name.namespace", "entity.name.module", "entity.name.package",
                                        "meta.path", "support.module", "meta.import entity.name"], "namespace"),
        rule("Labels", ["entity.name.label", "punctuation.definition.label"], "label"),
        rule("Markup: tags", ["entity.name.tag", "meta.tag.sgml.doctype"], "type"),
        rule("Markup: attributes", ["entity.other.attribute-name"], "keyword"),
        rule("Markup: tag punctuation", ["punctuation.definition.tag", "punctuation.definition.entity"], "muted"),
        rule("Markup: entities", ["constant.character.entity"], "escape"),
        rule("CSS selectors", ["entity.other.attribute-name.class.css", "entity.other.attribute-name.id.css",
                               "entity.other.pseudo-class.css", "entity.other.pseudo-element.css",
                               "entity.name.tag.css"], "type"),
        rule("CSS properties", ["support.type.property-name.css", "meta.property-name"], "field"),
        rule("CSS values", ["support.constant.property-value.css", "meta.property-value.css"], "text"),
        rule("JSON keys", ["meta.mapping.key.json string", "support.type.property-name.json"], "type"),
        rule("Regular expressions", ["string.regexp"], "string"),
        rule("Regex: anchors and quantifiers", ["keyword.control.anchor.regexp", "keyword.operator.quantifier.regexp",
                                                "keyword.operator.or.regexp"], "escape"),
        rule("Regex: classes and groups", ["constant.other.character-class.regexp",
                                           "punctuation.definition.group.regexp"], "keyword"),
        rule("Markdown headings", ["markup.heading", "entity.name.section.markdown",
                                   "punctuation.definition.heading.markdown"], "type", "bold"),
        rule("Markdown bold", ["markup.bold"], "text", "bold"),
        rule("Markdown italic", ["markup.italic"], "text", "italic"),
        rule("Markdown code", ["markup.raw", "markup.raw.inline", "markup.raw.code-fence"], "string"),
        rule("Markdown links", ["markup.underline.link", "meta.link.inline", "string.other.link"], "primary"),
        rule("Markdown quotes", ["markup.quote"], "muted", "italic"),
        rule("Markdown lists", ["punctuation.definition.list_item.markdown", "markup.list.numbered.bullet",
                                "punctuation.definition.list.begin.markdown"], "macro"),
        rule("Diff inserted", ["markup.inserted", "meta.diff.header.to-file"], "success"),
        rule("Diff deleted", ["markup.deleted", "meta.diff.header.from-file"], "danger"),
        rule("Diff changed", ["markup.changed"], "warning"),
        rule("Diff headers", ["meta.diff.range", "meta.diff.header"], "primary"),
        rule("Invalid", ["invalid", "invalid.illegal"], "danger"),
        rule("Deprecated", ["invalid.deprecated"], "warning", "italic"),
    ]


def scheme() -> dict:
    return {
        "name": "ShX",
        "author": "ShInUeXx",
        "variables": {k: c.hex_str for k, c in variables().items()},
        "globals": globals_(),
        "rules": rules(),
    }


def build(info: BuildInfo) -> Files:
    text = (json.dumps(scheme(), indent=4) + "\n").encode("utf-8")
    package = zip_bytes({SCHEME: text, "buildinfo.json": info.to_json().encode("utf-8")}, zip_stamp(info))
    return {SCHEME: text, PACKAGE: package}


def check(files: Files) -> str:
    known = load_data("sublime-text")
    s = json.loads(files[SCHEME])
    errors = []
    errors += [f"unknown top-level key {k}" for k in s if k not in known["top"]]
    errors += [f"unknown global {k}" for k in s["globals"] if k not in known["globals"]]
    variables_ = s["variables"]

    def resolve(value: str, where: str) -> Color | None:
        m = re.fullmatch(r"var\(([\w-]+)\)", value)
        if m:
            if m.group(1) not in variables_:
                errors.append(f"{where}: undefined variable {m.group(1)}")
                return None
            return Color.hex(variables_[m.group(1)])
        return Color.hex(value) if value.startswith("#") else None

    for key, value in s["globals"].items():
        resolve(value, f"globals.{key}")
    c = Contrast()
    background = Color.hex(variables_["bg"])
    for r in s["rules"]:
        errors += [f"rule {r.get('name')}: unknown property {k}" for k in r if k not in known["rule"]]
        if not r.get("scope"):
            errors.append(f"rule {r.get('name')}: no scope")
        for style in r.get("font_style", "").split():
            if style not in known["font_style"]:
                errors.append(f"rule {r['name']}: unknown font_style {style}")
        fg = resolve(r["foreground"], f"rule {r['name']}")
        if fg is None:
            continue
        if r["foreground"] in ("var(comment)", "var(muted)"):
            c.deemphasised(r["name"], fg, background)
        else:
            c.text(r["name"], fg, background)
    if errors:
        raise SystemExit("Sublime Text:\n  " + "\n  ".join(errors))
    c.deemphasised("gutter", Color.hex(variables_["dim"]), background)
    c.text("find highlight", Color.hex(s["globals"]["find_highlight_foreground"]), SHX.warning)
    return (f"{len(s['globals'])} globals and {len(s['rules'])} rules, all documented, every var() defined, "
            + c.check("Sublime Text"))


TARGET = Target(
    id="sublime-text",
    title="Sublime Text",
    artifact="SublimeText",
    folder="ShX-SublimeText",
    supports="Sublime Text 4",
    build=build,
    check=check,
)
