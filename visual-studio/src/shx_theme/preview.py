"""An HTML mock-up of Visual Studio 2026 painted with the compiled theme's own token values.

It reads colours from the Theme model (not from the palette), so what you see is what the .pkgdef
contains. Open build/preview.html in a browser to judge a colour change before installing.
"""

from __future__ import annotations

import html
import re

from .palette import Color
from .theme import (FIND_RESULTS, LANGUAGE_SERVICE, MEF, OUTPUT_WINDOW, SHELL, SHELL_INTERNAL,
                    TEXT_MANAGER, TEXT_MARKER)
from .vstheme import Theme

# Code sample: ⟦role|text⟧ marks a coloured token, everything else is plain text.
SAMPLE = r"""⟦pp|#include⟧ ⟦str|<cstdint>⟧
⟦pp|#include⟧ ⟦str|"nbt/tag.hpp"⟧

⟦kw|namespace⟧ ⟦ns|shx⟧⟦op|::⟧⟦ns|nbt⟧ ⟦b1|{⟧

⟦cm|/// Reads one named tag from a big-endian stream.⟧
⟦kw|template⟧ ⟦op|<⟧⟦kw|typename⟧ ⟦type|Stream⟧⟦op|>⟧
⟦type|Tag⟧ ⟦fn|read_named⟧⟦b1|(⟧⟦type|Stream⟧⟦op|&⟧ ⟦param|in⟧, ⟦ns|std⟧⟦op|::⟧⟦type|size_t⟧ ⟦param|depth⟧⟦b1|)⟧ ⟦b1|{⟧
    ⟦macro|SHX_ASSERT⟧⟦b2|(⟧⟦param|in⟧⟦op|.⟧⟦mfn|good⟧⟦b3|()⟧⟦b2|)⟧;
    ⟦ctl|if⟧ ⟦b2|(⟧⟦param|depth⟧ ⟦op|>⟧ ⟦macro|SHX_MAX_DEPTH⟧⟦b2|)⟧ ⟦b2|{⟧
        ⟦ctl|throw⟧ ⟦type|ParseError⟧⟦b3|(⟧⟦str|"nesting too deep⟧⟦esc|\n⟧⟦str|"⟧⟦b3|)⟧;
    ⟦b2|}⟧
    ⟦kw|const⟧ ⟦kw|auto⟧ ⟦sel|⟦local|id⟧ ⟦op|=⟧ ⟦kw|static_cast⟧⟦op|<⟧⟦type|TagId⟧⟦op|>⟧⟦b2|(⟧⟦param|in⟧⟦op|.⟧⟦mfn|read_u8⟧⟦b3|()⟧⟦b2|)⟧⟧;
    ⟦ns|std⟧⟦op|::⟧⟦type|string⟧ ⟦local|name⟧ ⟦op|=⟧ ⟦param|in⟧⟦op|.⟧⟦mfn|read_string⟧⟦b2|()⟧;  ⟦cm|// modified UTF-8⟧
    ⟦param|in⟧⟦op|.⟧⟦field|offset⟧ ⟦op|+=⟧ ⟦num|1⟧;
    ⟦ctl|switch⟧ ⟦b2|(⟧⟦local|id⟧⟦b2|)⟧ ⟦b2|{⟧
        ⟦ctl|case⟧ ⟦type|TagId⟧⟦op|::⟧⟦enum|Int⟧:    ⟦ctl|return⟧ ⟦type|Tag⟧⟦b3|{⟧⟦local|name⟧, ⟦param|in⟧⟦op|.⟧⟦mfn|read_i32⟧⟦b1|()⟧⟦b3|}⟧;
        ⟦ctl|case⟧ ⟦type|TagId⟧⟦op|::⟧⟦enum|String⟧: ⟦ctl|return⟧ ⟦type|Tag⟧⟦b3|{⟧⟦local|name⟧, ⟦param|in⟧⟦op|.⟧⟦mfn|read_string⟧⟦b1|()⟧⟦b3|}⟧;
        ⟦ctl|default⟧:             ⟦ctl|return⟧ ⟦fn|read_compound⟧⟦b3|(⟧⟦param|in⟧, ⟦param|depth⟧ ⟦op|+⟧ ⟦num|1⟧⟦b3|)⟧;
    ⟦b2|}⟧
⟦b1|}⟧

⟦kw|constexpr⟧ ⟦ns|std⟧⟦op|::⟧⟦type|uint8_t⟧ ⟦glob|kEndTag⟧ ⟦op|=⟧ ⟦num|0x00⟧;  ⟦err|kEndTagg⟧
⟦b1|}⟧ ⟦cm|// namespace shx::nbt⟧"""

ROLE_TOKENS = {
    "kw": (LANGUAGE_SERVICE, "Keyword"),
    "ctl": (MEF, "CppControlKeywordSyntacticTokenFormat"),
    "pp": (LANGUAGE_SERVICE, "Preprocessor Keyword"),
    "macro": (MEF, "CppMacroSemanticTokenFormat"),
    "type": (MEF, "CppTypeSemanticTokenFormat"),
    "fn": (MEF, "CppFunctionSemanticTokenFormat"),
    "mfn": (MEF, "CppMemberFunctionSemanticTokenFormat"),
    "param": (MEF, "CppParameterSemanticTokenFormat"),
    "field": (MEF, "CppMemberFieldSemanticTokenFormat"),
    "enum": (MEF, "CppEnumSemanticTokenFormat"),
    "ns": (MEF, "CppNamespaceSemanticTokenFormat"),
    "str": (LANGUAGE_SERVICE, "String"),
    "esc": (MEF, "CppStringEscapeCharacterSyntacticTokenFormat"),
    "num": (LANGUAGE_SERVICE, "Number"),
    "cm": (LANGUAGE_SERVICE, "Comment"),
    "op": (LANGUAGE_SERVICE, "Operator"),
    "local": (MEF, "CppLocalVariableSemanticTokenFormat"),
    "glob": (MEF, "CppGlobalVariableSemanticTokenFormat"),
    # C++ in Visual Studio classifies brackets as operators (no brace pair colours for C++).
    "b1": (LANGUAGE_SERVICE, "Operator"),
    "b2": (LANGUAGE_SERVICE, "Operator"),
    "b3": (LANGUAGE_SERVICE, "Operator"),
    "punct": (LANGUAGE_SERVICE, "Operator"),
}

LEGEND = [("kw", "keyword"), ("type", "type"), ("fn", "function"), ("param", "parameter"),
          ("local", "local"), ("glob", "global"), ("field", "field"), ("enum", "enum member"),
          ("str", "string"), ("num", "number"), ("op", "operator"), ("pp", "preprocessor / macro"),
          ("ns", "namespace"), ("cm", "comment")]

_TOKEN = re.compile(r"⟦(\w+)\|((?:[^⟦⟧]|⟦[^⟧]*⟧)*)⟧")


def _plain(text: str) -> str:
    """Plain text; the separators ; , : get the operator colour, as Visual Studio does in C++."""
    return "".join(f'<span class="punct">{part}</span>' if part in ";,:" else html.escape(part)
                   for part in re.split(r"([;,:])", text))


def _render_line(line: str) -> str:
    out: list[str] = []
    pos = 0
    for m in _TOKEN.finditer(line):
        out.append(_plain(line[pos:m.start()]))
        role, inner = m.group(1), m.group(2)
        out.append(f'<span class="{role}">{_render_line(inner) if "⟦" in inner else html.escape(inner)}</span>')
        pos = m.end()
    out.append(_plain(line[pos:]))
    return "".join(out)


class _Lookup:
    def __init__(self, theme: Theme) -> None:
        self._index = {(c.guid, e.name): e for c in theme.categories for e in c.entries.values()}

    def bg(self, guid: str, name: str) -> str:
        return self._css(self._index[(guid, name)].background)

    def fg(self, guid: str, name: str) -> str:
        return self._css(self._index[(guid, name)].foreground)

    @staticmethod
    def _css(value: object) -> str:
        if not isinstance(value, Color):
            raise ValueError(f"No concrete colour: {value!r}")
        return value.css


def render(theme: Theme, summary: str) -> str:
    t = _Lookup(theme)
    sh = lambda n: t.bg(SHELL, n)  # noqa: E731
    si = lambda n: t.bg(SHELL_INTERNAL, n)  # noqa: E731

    role_css = "\n".join(f"  .code .{role} {{ color: {t.fg(*token)}; }}" for role, token in ROLE_TOKENS.items())
    lines = SAMPLE.splitlines()
    current = 13
    code_rows = "\n".join(
        f'<div class="row{" current" if i == current else ""}"><span class="ln{" cur" if i == current else ""}">{i}</span>'
        f'<span class="src">{_render_line(line) or "&nbsp;"}</span></div>'
        for i, line in enumerate(lines, start=1)
    )
    legend = "".join(f'<span class="chip"><i class="{role}"></i>{label}</span>' for role, label in LEGEND)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>ShX theme preview</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500&family=Source+Sans+3:wght@400;600&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet">
<style>
  :root {{ color-scheme: dark; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 32px; background: {si("EnvironmentBackground")}; font: 13px/1.45 "Segoe UI Variable", "Source Sans 3", system-ui, sans-serif; color: {sh("TextFillPrimary")}; }}
  .window {{ width: 1240px; margin: 0 auto; border: 1px solid {si("EnvironmentBorder")}; border-radius: 8px; overflow: hidden; background: {si("EnvironmentBackground")}; box-shadow: 0 32px 80px rgba(0,0,0,.42); }}
  .titlebar {{ display: flex; align-items: center; gap: 14px; height: 40px; padding: 0 12px; }}
  .logo {{ width: 18px; height: 18px; border-radius: 4px; background: {si("EnvironmentLogo")}; }}
  .menu span {{ margin-right: 14px; }}
  .search {{ margin-left: 24px; width: 280px; height: 26px; border-radius: 8px; background: {sh("ControlFillDefault")}; border: 1px solid {sh("ControlStrokeDefault")}; color: {sh("TextFillSecondary")}; padding: 3px 10px; }}
  .title {{ margin-left: auto; font-family: "Space Grotesk", sans-serif; font-weight: 700; letter-spacing: -.055em; }}
  .title b {{ color: {sh("AccentFillDefault")}; }}
  .caption {{ display: flex; gap: 0; margin-left: 12px; }}
  .caption span {{ width: 40px; text-align: center; color: {sh("TextFillSecondary")}; }}
  .caption .close {{ background: {si("CaptionControlCloseFillPrimary")}; color: {si("CaptionControlCloseTextFillPrimary")}; border-radius: 4px; }}
  .toolbar {{ display: flex; gap: 8px; height: 38px; align-items: center; padding: 0 12px; }}
  .btn {{ padding: 3px 12px; border-radius: 999px; background: {sh("ControlFillDefault")}; border: 1px solid {sh("ControlStrokeDefault")}; }}
  .btn.primary {{ background: {sh("AccentFillDefault")}; color: {sh("TextOnAccentFillPrimary")}; border-color: transparent; font-weight: 600; }}
  .workspace {{ display: grid; grid-template-columns: 270px 1fr; grid-template-rows: 1fr 168px; gap: 6px; padding: 0 6px 6px; height: 860px; }}
  .card {{ background: {sh("SurfaceBackgroundFillDefault")}; border: 1px solid {sh("SurfaceStrokeDefault")}; border-radius: 8px; overflow: hidden; display: flex; flex-direction: column; }}
  .header {{ height: 32px; display: flex; align-items: center; gap: 6px; padding: 0 10px; background: {si("EnvironmentHeader")}; color: {sh("TextFillSecondary")}; font-weight: 600; border-bottom: 1px solid {sh("DividerStrokeDefault")}; }}
  .solution {{ grid-row: 1 / 3; }}
  .tree {{ padding: 6px; }}
  .tree div {{ padding: 3px 8px; border-radius: 6px; white-space: nowrap; }}
  .tree .muted {{ color: {sh("TextFillSecondary")}; }}
  .tree .selected {{ background: {sh("SubtleFillSecondary")}; position: relative; }}
  .tree .selected::before {{ content: ""; position: absolute; left: 0; top: 6px; bottom: 6px; width: 3px; border-radius: 3px; background: {sh("AccentFillDefault")}; }}
  .tabs {{ display: flex; gap: 2px; padding: 4px 6px 0; background: {si("EnvironmentTab")}; }}
  .tab {{ padding: 6px 14px; border-radius: 8px 8px 0 0; color: {sh("TextFillSecondary")}; }}
  .tab.active {{ background: {t.bg(TEXT_MANAGER, "Plain Text")}; color: {sh("TextFillPrimary")}; box-shadow: inset 0 2px 0 {sh("AccentFillDefault")}; }}
  .code {{ flex: 1; background: {t.bg(TEXT_MANAGER, "Plain Text")}; color: {t.fg(TEXT_MANAGER, "Plain Text")}; font: 13.5px/1.6 "Fira Code", "Cascadia Mono", Consolas, monospace; padding: 8px 0; overflow: hidden; }}
  .row {{ display: flex; white-space: pre; border: 1px solid transparent; }}
  .row.current {{ background: {t.bg(MEF, "CurrentLineActiveFormat")}; border-color: {t.fg(MEF, "CurrentLineActiveFormat")}; }}
  .ln {{ width: 52px; padding-right: 16px; text-align: right; color: {t.fg(TEXT_MANAGER, "Line Number")}; flex: none; }}
  .ln.cur {{ color: {t.fg(TEXT_MANAGER, "Selected Line Number")}; }}
  .code .sel {{ background: {t.bg(TEXT_MANAGER, "Selected Text")}; }}
  .code .err {{ text-decoration: underline wavy {t.fg(TEXT_MARKER, "compiler error")}; text-underline-offset: 3px; }}
{role_css}
  .output .body {{ flex: 1; background: {t.bg(OUTPUT_WINDOW, "Plain Text")}; color: {t.fg(OUTPUT_WINDOW, "Plain Text")}; font: 12.5px/1.6 "Fira Code", Consolas, monospace; padding: 6px 12px; white-space: pre; }}
  .output .ok {{ color: {sh("SystemFillSuccess")}; }} .output .warn {{ color: {sh("SystemFillCaution")}; }}
  .statusbar {{ display: flex; gap: 22px; height: 26px; align-items: center; padding: 0 12px; background: {si("StatusBarBackgroundFillRest")}; color: {si("StatusBarTextFillRest")}; font-size: 12px; }}
  .statusbar .right {{ margin-left: auto; display: flex; gap: 22px; }}
  .states {{ width: 1240px; margin: 18px auto 0; display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }}
  .states div {{ height: 26px; border-radius: 6px; padding: 3px 12px; font-size: 12px; font-weight: 600; }}
  .legend {{ width: 1240px; margin: 14px auto 0; display: flex; flex-wrap: wrap; gap: 8px; }}
  .chip {{ display: inline-flex; align-items: center; gap: 8px; padding: 4px 12px; border-radius: 999px; border: 1px solid {sh("CardStrokeDefault")}; background: {sh("CardBackgroundFillDefault")}; font: 12px "Fira Code", monospace; color: {sh("TextFillSecondary")}; }}
  .chip i {{ width: 10px; height: 10px; border-radius: 50%; display: inline-block; }}
{chr(10).join(f"  .chip i.{role} {{ background: {t.fg(*token)}; }}" for role, token in ROLE_TOKENS.items())}
  footer {{ width: 1240px; margin: 14px auto 0; color: {sh("TextFillTertiary")}; font: 12px "Fira Code", monospace; }}
</style>
</head>
<body>
<div class="window">
  <div class="titlebar">
    <div class="logo"></div>
    <div class="menu"><span>File</span><span>Edit</span><span>View</span><span>Git</span><span>Project</span><span>Build</span><span>Debug</span><span>Tools</span><span>Help</span></div>
    <div class="search">Search (Ctrl+Q)</div>
    <div class="title">Sh<b>X</b></div>
    <div class="caption"><span>&#8212;</span><span>&#9633;</span><span class="close">&#10005;</span></div>
  </div>
  <div class="toolbar"><span class="btn">Debug</span><span class="btn">x64</span><span class="btn primary">&#9654; Local Windows Debugger</span></div>
  <div class="workspace">
    <div class="card solution">
      <div class="header">Solution Explorer</div>
      <div class="tree">
        <div>&#9662; Solution 'nbt' (2 of 2 projects)</div>
        <div>&nbsp;&nbsp;&#9662; nbt</div>
        <div class="muted">&nbsp;&nbsp;&nbsp;&nbsp;&#9656; External Dependencies</div>
        <div>&nbsp;&nbsp;&nbsp;&nbsp;&#9662; include/nbt</div>
        <div>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tag.hpp</div>
        <div class="selected">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;reader.hpp</div>
        <div>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;snbt.hpp</div>
        <div>&nbsp;&nbsp;&nbsp;&nbsp;&#9656; src</div>
        <div>&nbsp;&nbsp;&#9656; nbt.tests</div>
      </div>
    </div>
    <div class="card editor">
      <div class="tabs"><span class="tab active">reader.hpp</span><span class="tab">tag.hpp</span><span class="tab">snbt.cpp</span></div>
      <div class="code">
{code_rows}
      </div>
    </div>
    <div class="card output">
      <div class="header">Output</div>
      <div class="body">Build started at 11:42...
1&gt;------ Build started: Project: nbt, Configuration: Debug x64 ------
1&gt;reader.cpp
1&gt;<span class="warn">snbt.cpp(88,17): warning C4244: conversion from 'int64_t' to 'int32_t'</span>
1&gt;nbt.vcxproj -&gt; D:\\dev\\nbt\\x64\\Debug\\nbt.lib
<span class="ok">========== Build: 1 succeeded, 0 failed, 0 up-to-date, 0 skipped ==========</span></div>
    </div>
  </div>
  <div class="statusbar"><span>&#10003; Ready</span><div class="right"><span>Ln 13, Col 52</span><span>Spaces: 4</span><span>UTF-8</span><span>main</span></div></div>
</div>
<div class="states">
  <div style="background:{si("StatusBarBackgroundFillSolutionLoading")};color:{si("StatusBarTextFillSolutionLoading")}">Loading solution...</div>
  <div style="background:{si("StatusBarBackgroundFillBuilding")};color:{si("StatusBarTextFillBuilding")}">Build started...</div>
  <div style="background:{si("StatusBarBackgroundFillDebugging")};color:{si("StatusBarTextFillDebugging")}">Debugging</div>
</div>
<div class="legend">{legend}</div>
<footer>{html.escape(summary)} &middot; Find Results bg {t.bg(FIND_RESULTS, "Plain Text")}</footer>
</body>
</html>
"""
