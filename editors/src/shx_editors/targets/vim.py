"""Vim and Neovim: colors/shx.vim and colors/shx.lua, generated from one table of highlight groups.

":colorscheme shx" finds colors/shx.vim first in both editors (Neovim tries .vim before .lua). In Vim it sets
the groups with :highlight; in Neovim it hands over to colors/shx.lua, which also sets the tree-sitter,
LSP semantic token and diagnostic groups. Both set true colours (gui*) and xterm-256 approximations (cterm*)
for terminals without 'termguicolors'.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..buildinfo import BuildInfo
from ..common import ANSI, SHX, UI, X, Color, Contrast, header, hex6, lines, load_data, xterm256
from . import Files, Target

VIM_FILE = "colors/shx.vim"
LUA_FILE = "colors/shx.lua"
BOTH, NVIM, VIM = "both", "nvim", "vim"


@dataclass(frozen=True)
class Hl:
    fg: Color | None = None
    bg: Color | None = None
    sp: Color | None = None
    attrs: tuple[str, ...] = ()  # bold, italic, underline, undercurl, strikethrough, reverse
    link: str | None = None


@dataclass
class Groups:
    items: dict[str, tuple[Hl, str]] = field(default_factory=dict)

    def add(self, name: str, hl: Hl, where: str = BOTH) -> None:
        if name in self.items:
            raise ValueError(f"highlight group {name} is set twice")
        self.items[name] = (hl, where)

    def fg(self, name: str, color: Color, *attrs: str, where: str = BOTH) -> None:
        self.add(name, Hl(fg=color, attrs=attrs), where)

    def link(self, name: str, target: str, where: str = BOTH) -> None:
        self.add(name, Hl(link=target), where)


def opaque(c: Color, base: Color) -> Color:
    return c if c.a == 255 else c.over(base)


def groups() -> Groups:
    p, u = SHX, UI
    g = Groups()
    a = g.add
    status_bar = p.surface2.alpha(0.52).over(p.bg)
    float_border = p.border.over(u.panel)
    pmenu_sel = p.primary.alpha(0.18).over(u.panel)

    # Editor
    a("Normal", Hl(fg=u.text, bg=u.code))
    a("NormalFloat", Hl(fg=u.text, bg=u.panel), NVIM)
    a("NormalNC", Hl(link="Normal"), NVIM)
    a("FloatBorder", Hl(fg=float_border, bg=u.panel), NVIM)
    a("FloatTitle", Hl(fg=p.primary, bg=u.panel, attrs=("bold",)), NVIM)
    a("FloatFooter", Hl(fg=u.muted, bg=u.panel), NVIM)
    a("FloatShadow", Hl(bg=p.bg), NVIM)
    a("FloatShadowThrough", Hl(bg=p.bg), NVIM)
    a("ColorColumn", Hl(bg=u.line_highlight))
    a("Conceal", Hl(fg=u.faint))
    a("Cursor", Hl(fg=u.code, bg=u.cursor))
    a("lCursor", Hl(fg=u.code, bg=u.cursor))
    a("CursorIM", Hl(fg=u.code, bg=u.cursor))
    a("TermCursor", Hl(fg=u.code, bg=u.cursor), NVIM)
    a("CursorColumn", Hl(bg=u.line_highlight))
    a("CursorLine", Hl(bg=u.line_highlight))
    a("CursorLineNr", Hl(fg=u.line_number_active, attrs=("bold",)))
    a("LineNr", Hl(fg=u.dim))
    a("SignColumn", Hl(fg=u.dim, bg=u.code))
    a("FoldColumn", Hl(fg=u.dim, bg=u.code))
    a("Folded", Hl(fg=u.muted, bg=u.panel))
    a("EndOfBuffer", Hl(fg=u.whitespace))
    a("NonText", Hl(fg=u.whitespace))
    a("Whitespace", Hl(fg=u.whitespace), NVIM)
    a("SpecialKey", Hl(fg=u.whitespace))
    a("VertSplit", Hl(fg=p.border_solid, bg=u.code))
    a("WinSeparator", Hl(fg=p.border_solid, bg=u.code), NVIM)
    a("Visual", Hl(bg=u.selection))
    a("VisualNOS", Hl(bg=u.inactive_selection))
    a("Search", Hl(fg=u.text, bg=u.find_match))
    a("IncSearch", Hl(fg=p.bg, bg=p.warning, attrs=("bold",)))
    a("CurSearch", Hl(fg=p.bg, bg=p.warning, attrs=("bold",)))
    a("Substitute", Hl(fg=p.bg, bg=p.danger), NVIM)
    a("MatchParen", Hl(bg=u.bracket_match, attrs=("bold",)))
    a("QuickFixLine", Hl(bg=p.primary.alpha(0.18).over(u.code), attrs=("bold",)))
    a("Directory", Hl(fg=p.primary))
    a("Title", Hl(fg=p.primary, attrs=("bold",)))
    a("ErrorMsg", Hl(fg=p.danger, attrs=("bold",)))
    a("WarningMsg", Hl(fg=p.warning))
    a("ModeMsg", Hl(fg=u.text, attrs=("bold",)))
    a("MoreMsg", Hl(fg=p.success))
    a("OkMsg", Hl(fg=p.success), NVIM)
    a("Question", Hl(fg=p.success))
    a("MsgArea", Hl(fg=u.text), NVIM)
    a("MsgSeparator", Hl(fg=float_border, bg=u.panel), NVIM)
    a("WildMenu", Hl(fg=p.bg, bg=p.primary))
    a("Pmenu", Hl(fg=u.text, bg=u.panel))
    a("PmenuSel", Hl(fg=u.text, bg=pmenu_sel, attrs=("bold",)))
    a("PmenuSbar", Hl(bg=u.raised))
    a("PmenuThumb", Hl(bg=p.muted.alpha(0.45).over(u.panel)))
    a("PmenuKind", Hl(fg=p.secondary, bg=u.panel), NVIM)
    a("PmenuKindSel", Hl(fg=p.secondary, bg=pmenu_sel), NVIM)
    a("PmenuExtra", Hl(fg=u.muted, bg=u.panel), NVIM)
    a("PmenuExtraSel", Hl(fg=u.muted, bg=pmenu_sel), NVIM)
    a("PmenuMatch", Hl(fg=p.primary, bg=u.panel, attrs=("bold",)), NVIM)
    a("PmenuMatchSel", Hl(fg=p.primary, bg=pmenu_sel, attrs=("bold",)), NVIM)
    a("StatusLine", Hl(fg=u.text, bg=status_bar))
    a("StatusLineNC", Hl(fg=u.muted, bg=u.chrome))
    a("StatusLineTerm", Hl(fg=u.text, bg=status_bar), VIM)
    a("StatusLineTermNC", Hl(fg=u.muted, bg=u.chrome), VIM)
    a("TabLine", Hl(fg=u.muted, bg=u.panel))
    a("TabLineFill", Hl(bg=u.chrome))
    a("TabLineSel", Hl(fg=u.text, bg=u.code, attrs=("bold",)))
    a("WinBar", Hl(fg=u.text, bg=u.code, attrs=("bold",)), NVIM)
    a("WinBarNC", Hl(fg=u.muted, bg=u.code), NVIM)
    a("ToolbarLine", Hl(bg=u.panel), VIM)
    a("ToolbarButton", Hl(fg=u.text, bg=u.raised, attrs=("bold",)), VIM)
    a("PopupSelected", Hl(link="PmenuSel"), VIM)
    a("PopupNotification", Hl(fg=u.text, bg=u.panel), VIM)
    a("MessageWindow", Hl(fg=u.text, bg=u.panel), VIM)
    a("DiffAdd", Hl(bg=u.added_bg))
    a("DiffChange", Hl(bg=u.modified_bg))
    a("DiffDelete", Hl(fg=p.danger, bg=u.deleted_bg))
    a("DiffText", Hl(bg=p.primary.alpha(0.32).over(u.code), attrs=("bold",)))
    a("Added", Hl(fg=p.success), NVIM)
    a("Changed", Hl(fg=p.primary), NVIM)
    a("Removed", Hl(fg=p.danger), NVIM)
    a("SpellBad", Hl(sp=p.danger, attrs=("undercurl",)))
    a("SpellCap", Hl(sp=p.warning, attrs=("undercurl",)))
    a("SpellLocal", Hl(sp=p.primary, attrs=("undercurl",)))
    a("SpellRare", Hl(sp=p.secondary, attrs=("undercurl",)))
    a("RedrawDebugNormal", Hl(attrs=("reverse",)), NVIM)
    a("RedrawDebugClear", Hl(bg=p.warning), NVIM)
    a("RedrawDebugComposed", Hl(bg=p.success), NVIM)
    a("RedrawDebugRecompose", Hl(bg=p.danger), NVIM)
    a("debugPC", Hl(bg=p.primary.alpha(0.18).over(u.code)), VIM)
    a("debugBreakpoint", Hl(fg=p.bg, bg=p.danger), VIM)

    # Syntax (the legacy groups every syntax file uses)
    g.fg("Comment", X["comment"])
    g.fg("Constant", X["enumMember"])
    g.fg("String", X["string"])
    g.fg("Character", X["string"])
    g.fg("Number", X["number"])
    g.fg("Float", X["number"])
    g.fg("Boolean", X["keyword"])
    g.fg("Identifier", X["text"])
    g.fg("Function", X["function"])
    g.fg("Statement", X["keyword"])
    g.fg("Conditional", X["control"])
    g.fg("Repeat", X["control"])
    g.fg("Label", X["label"])
    g.fg("Operator", X["operator"])
    g.fg("Keyword", X["keyword"])
    g.fg("Exception", X["control"])
    g.fg("PreProc", X["preprocessor"])
    g.fg("Include", X["preprocessor"])
    g.fg("Define", X["preprocessor"])
    g.fg("Macro", X["macro"])
    g.fg("PreCondit", X["preprocessor"])
    g.fg("Type", X["type"])
    g.fg("StorageClass", X["keyword"])
    g.fg("Structure", X["type"])
    g.fg("Typedef", X["type"])
    g.fg("Special", X["escape"])
    g.fg("SpecialChar", X["escape"])
    g.fg("Tag", X["type"])
    g.fg("Delimiter", X["text"])
    g.fg("SpecialComment", X["docTag"])
    g.fg("Debug", p.danger)
    g.fg("Underlined", p.primary, "underline")
    g.fg("Ignore", u.faint)
    g.fg("Error", X["error"], "bold")
    g.add("Todo", Hl(fg=p.highlight, attrs=("bold",)))
    g.add("Bold", Hl(attrs=("bold",)), NVIM)
    g.add("Italic", Hl(attrs=("italic",)), NVIM)

    # Diagnostics (Neovim)
    for name, color in (("Error", p.danger), ("Warn", p.warning), ("Info", p.primary), ("Hint", p.muted),
                        ("Ok", p.success)):
        g.fg(f"Diagnostic{name}", color, where=NVIM)
        a(f"DiagnosticUnderline{name}", Hl(sp=color, attrs=("undercurl",)), NVIM)
        a(f"DiagnosticVirtualText{name}", Hl(fg=color, bg=color.alpha(0.1).over(u.code)), NVIM)
        g.link(f"DiagnosticSign{name}", f"Diagnostic{name}", NVIM)
        g.link(f"DiagnosticFloating{name}", f"Diagnostic{name}", NVIM)
    a("DiagnosticDeprecated", Hl(sp=p.muted, attrs=("strikethrough",)), NVIM)
    a("DiagnosticUnnecessary", Hl(fg=u.faint), NVIM)
    a("LspReferenceText", Hl(bg=u.word_highlight), NVIM)
    a("LspReferenceRead", Hl(bg=u.word_highlight), NVIM)
    a("LspReferenceWrite", Hl(bg=p.secondary.alpha(0.22).over(u.code)), NVIM)
    a("LspInlayHint", Hl(fg=u.faint, bg=p.text.alpha(0.04).over(u.code)), NVIM)
    a("LspCodeLens", Hl(fg=u.muted), NVIM)
    a("LspSignatureActiveParameter", Hl(fg=p.primary, attrs=("bold",)), NVIM)

    # Tree-sitter captures (Neovim 0.10+ names)
    ts = {
        "@variable": X["text"], "@variable.builtin": X["keyword"], "@variable.parameter": X["parameter"],
        "@variable.parameter.builtin": X["keyword"], "@variable.member": X["field"], "@property": X["field"],
        "@constant": X["enumMember"], "@constant.builtin": X["keyword"], "@constant.macro": X["macro"],
        "@module": X["namespace"], "@module.builtin": X["namespace"], "@label": X["label"],
        "@string": X["string"], "@string.documentation": X["string"], "@string.regexp": X["string"],
        "@string.escape": X["escape"], "@string.special": X["escape"], "@string.special.symbol": X["enumMember"],
        "@string.special.path": X["string"], "@character": X["string"], "@character.special": X["escape"],
        "@boolean": X["keyword"], "@number": X["number"], "@number.float": X["number"],
        "@type": X["type"], "@type.builtin": X["type"], "@type.definition": X["type"],
        "@attribute": X["macro"], "@attribute.builtin": X["macro"],
        "@function": X["function"], "@function.builtin": X["function"], "@function.call": X["function"],
        "@function.method": X["function"], "@function.method.call": X["function"], "@function.macro": X["macro"],
        "@constructor": X["type"], "@operator": X["operator"],
        "@keyword": X["keyword"], "@keyword.coroutine": X["control"], "@keyword.function": X["keyword"],
        "@keyword.operator": X["keyword"], "@keyword.import": X["keyword"], "@keyword.type": X["keyword"],
        "@keyword.modifier": X["keyword"], "@keyword.repeat": X["control"], "@keyword.return": X["control"],
        "@keyword.debug": X["control"], "@keyword.exception": X["control"], "@keyword.conditional": X["control"],
        "@keyword.conditional.ternary": X["operator"], "@keyword.directive": X["preprocessor"],
        "@keyword.directive.define": X["preprocessor"],
        "@punctuation.delimiter": X["text"], "@punctuation.bracket": X["text"], "@punctuation.special": X["escape"],
        "@comment": X["comment"], "@comment.documentation": X["comment"],
        "@tag": X["type"], "@tag.builtin": X["type"], "@tag.attribute": X["keyword"], "@tag.delimiter": p.muted,
        "@markup.heading": X["type"], "@markup.quote": p.muted, "@markup.math": X["escape"],
        "@markup.link": p.primary, "@markup.link.label": p.primary, "@markup.raw": X["string"],
        "@markup.list": X["macro"], "@markup.list.checked": p.success, "@markup.list.unchecked": p.muted,
        "@diff.plus": p.success, "@diff.minus": p.danger, "@diff.delta": p.warning,
        # Neovim 0.9 names, renamed in 0.10
        "@field": X["field"], "@parameter": X["parameter"], "@method": X["function"], "@method.call": X["function"],
        "@namespace": X["namespace"], "@include": X["keyword"], "@repeat": X["control"],
        "@conditional": X["control"], "@exception": X["control"], "@storageclass": X["keyword"],
        "@define": X["preprocessor"], "@preproc": X["preprocessor"], "@debug": X["control"],
        "@string.regex": X["string"], "@text.literal": X["string"], "@text.uri": p.primary,
        "@text.reference": p.primary,
    }
    for name, color in ts.items():
        g.fg(name, color, where=NVIM)
    a("@markup.strong", Hl(attrs=("bold",)), NVIM)
    a("@markup.italic", Hl(attrs=("italic",)), NVIM)
    a("@markup.strikethrough", Hl(attrs=("strikethrough",)), NVIM)
    a("@markup.underline", Hl(attrs=("underline",)), NVIM)
    a("@markup.link.url", Hl(fg=p.primary, attrs=("underline",)), NVIM)
    a("@string.special.url", Hl(fg=p.primary, attrs=("underline",)), NVIM)
    a("@text.title", Hl(fg=X["type"], attrs=("bold",)), NVIM)
    a("@text.strong", Hl(attrs=("bold",)), NVIM)
    a("@text.emphasis", Hl(attrs=("italic",)), NVIM)
    for name, color in (("error", p.danger), ("warning", p.warning), ("todo", p.highlight), ("note", p.primary)):
        a(f"@comment.{name}", Hl(fg=color, attrs=("bold",)), NVIM)
    for old, new in (("@text.todo", "@comment.todo"), ("@text.note", "@comment.note"),
                     ("@text.warning", "@comment.warning"), ("@text.danger", "@comment.error")):
        g.link(old, new, NVIM)

    # LSP semantic tokens
    lsp = {
        "class": X["type"], "decorator": X["macro"], "enum": X["type"], "enumMember": X["enumMember"],
        "function": X["function"], "interface": X["type"], "macro": X["macro"], "method": X["function"],
        "namespace": X["namespace"], "parameter": X["parameter"], "property": X["field"], "struct": X["type"],
        "type": X["type"], "typeParameter": X["type"], "variable": X["text"], "concept": X["type"],
        "label": X["label"], "lifetime": X["label"], "selfKeyword": X["keyword"],
    }
    for name, color in lsp.items():
        g.fg(f"@lsp.type.{name}", color, where=NVIM)
    # clangd's scope modifiers: locals and globals in their own colours, as in the Visual Studio theme
    g.fg("@lsp.typemod.variable.functionScope", X["local"], where=NVIM)
    g.fg("@lsp.typemod.variable.globalScope", X["global"], where=NVIM)
    g.fg("@lsp.typemod.variable.fileScope", X["global"], where=NVIM)
    a("@lsp.mod.deprecated", Hl(attrs=("strikethrough",)), NVIM)

    # Popular plugins: gitsigns, indent-blankline, telescope, nvim-cmp, rainbow-delimiters
    g.fg("GitSignsAdd", p.success, where=NVIM)
    g.fg("GitSignsChange", p.primary, where=NVIM)
    g.fg("GitSignsDelete", p.danger, where=NVIM)
    g.fg("IblIndent", u.indent_guide, where=NVIM)
    g.fg("IblScope", u.indent_guide_active, where=NVIM)
    a("TelescopeNormal", Hl(link="NormalFloat"), NVIM)
    a("TelescopeBorder", Hl(link="FloatBorder"), NVIM)
    a("TelescopeTitle", Hl(link="FloatTitle"), NVIM)
    a("TelescopeSelection", Hl(link="PmenuSel"), NVIM)
    a("TelescopeMatching", Hl(fg=p.primary, attrs=("bold",)), NVIM)
    a("CmpItemAbbrMatch", Hl(fg=p.primary, attrs=("bold",)), NVIM)
    a("CmpItemAbbrMatchFuzzy", Hl(fg=p.primary), NVIM)
    a("CmpItemAbbrDeprecated", Hl(fg=u.faint, attrs=("strikethrough",)), NVIM)
    a("CmpItemKind", Hl(fg=p.secondary), NVIM)
    a("CmpItemMenu", Hl(fg=u.muted), NVIM)
    for i, name in enumerate(("Red", "Yellow", "Blue", "Orange", "Green", "Violet", "Cyan")):
        g.fg(f"RainbowDelimiter{name}", X["brace"][i % 3], where=NVIM)
    return g


# ---------------------------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------------------------

def _cterm_attrs(attrs: tuple[str, ...]) -> str:
    mapped = ["underline" if a == "undercurl" else a for a in attrs]
    return ",".join(dict.fromkeys(mapped)) or "NONE"


def vim_line(name: str, hl: Hl) -> str:
    if hl.link:
        return f"hi! link {name} {hl.link}"
    parts = [f"hi {name}"]
    parts.append(f"guifg={hex6(hl.fg)}" if hl.fg else "guifg=NONE")
    parts.append(f"guibg={hex6(hl.bg)}" if hl.bg else "guibg=NONE")
    if hl.sp:
        parts.append(f"guisp={hex6(hl.sp)}")
    parts.append(f"gui={','.join(hl.attrs) or 'NONE'}")
    parts.append(f"ctermfg={xterm256(hl.fg)}" if hl.fg else "ctermfg=NONE")
    parts.append(f"ctermbg={xterm256(hl.bg)}" if hl.bg else "ctermbg=NONE")
    parts.append(f"cterm={_cterm_attrs(hl.attrs)}")
    return " ".join(parts)


def lua_line(name: str, hl: Hl) -> str:
    if hl.link:
        return f"hl({_lua_str(name)}, {{ link = {_lua_str(hl.link)} }})"
    fields = []
    if hl.fg:
        fields += [f"fg = '{hex6(hl.fg)}'", f"ctermfg = {xterm256(hl.fg)}"]
    if hl.bg:
        fields += [f"bg = '{hex6(hl.bg)}'", f"ctermbg = {xterm256(hl.bg)}"]
    if hl.sp:
        fields.append(f"sp = '{hex6(hl.sp)}'")
    fields += [f"{attr} = true" for attr in hl.attrs]
    cterm = [f"{('underline' if a == 'undercurl' else a)} = true" for a in dict.fromkeys(hl.attrs)]
    if cterm:
        fields.append("cterm = { " + ", ".join(dict.fromkeys(cterm)) + " }")
    return f"hl({_lua_str(name)}, {{ {', '.join(fields)} }})"


def _lua_str(s: str) -> str:
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"


def render_vim(info: BuildInfo, g: Groups) -> str:
    ansi = ", ".join(f"'{hex6(c)}'" for c in ANSI.values())
    return lines(
        [f'" {line}' for line in header(info, "Vim and Neovim")],
        "",
        "\" Neovim: the full scheme, with tree-sitter, LSP and diagnostic groups, is colors/shx.lua.",
        "if has('nvim')",
        "  runtime colors/shx.lua",
        "  finish",
        "endif",
        "",
        "hi clear",
        "if exists('syntax_on')",
        "  syntax reset",
        "endif",
        "set background=dark",
        "let g:colors_name = 'shx'",
        "",
        [vim_line(name, hl) for name, (hl, where) in g.items.items() if where in (BOTH, VIM)],
        "",
        "\" Terminal windows (:terminal), in ANSI order",
        f"let g:terminal_ansi_colors = [{ansi}]",
    )


def render_lua(info: BuildInfo, g: Groups) -> str:
    return lines(
        [f"-- {line}" for line in header(info, "Vim and Neovim")],
        "",
        "vim.cmd('highlight clear')",
        "if vim.fn.exists('syntax_on') == 1 then",
        "  vim.cmd('syntax reset')",
        "end",
        "vim.o.background = 'dark'",
        "vim.g.colors_name = 'shx'",
        "",
        "local function hl(name, spec)",
        "  vim.api.nvim_set_hl(0, name, spec)",
        "end",
        "",
        [lua_line(name, hl) for name, (hl, where) in g.items.items() if where in (BOTH, NVIM)],
        "",
        "-- Terminal buffers (:terminal), in ANSI order",
        [f"vim.g.terminal_color_{i} = '{hex6(c)}'" for i, c in enumerate(ANSI.values())],
    )


def build(info: BuildInfo) -> Files:
    g = groups()
    return {VIM_FILE: render_vim(info, g).encode("utf-8"), LUA_FILE: render_lua(info, g).encode("utf-8")}


def check(files: Files) -> str:
    g = groups()
    names = set(g.items)
    errors = []
    for name, (hl, where) in g.items.items():
        if hl.link and hl.link not in names:
            errors.append(f"{name} links to {hl.link}, which the scheme does not set")
        if hl.link and where == BOTH and g.items[hl.link][1] == NVIM:
            errors.append(f"{name} links to the Neovim-only group {hl.link}")
        if where in (BOTH, VIM) and name.startswith("@"):
            errors.append(f"{name}: Vim has no tree-sitter groups")
    missing = [n for n in load_data("neovim")["dark"] if n not in names]
    if missing:
        errors.append(f"groups Neovim's default scheme colours but ShX does not set: {missing}")
    vim_text = files[VIM_FILE].decode()
    if "if has('nvim')" not in vim_text.split("hi clear")[0]:
        errors.append("shx.vim must hand over to shx.lua in Neovim before setting any group")
    if errors:
        raise SystemExit("Vim/Neovim:\n  " + "\n  ".join(errors))

    c = Contrast()
    for name, (hl, _) in g.items.items():
        if not hl.fg:
            continue
        bg = hl.bg or UI.code
        if name in ("Comment", "@comment", "@comment.documentation", "LineNr", "NonText", "EndOfBuffer",
                    "Whitespace", "SpecialKey", "Conceal", "Ignore", "DiagnosticUnnecessary", "LspInlayHint",
                    "CmpItemAbbrDeprecated", "IblIndent", "IblScope", "SignColumn", "FoldColumn", "VertSplit",
                    "WinSeparator", "FloatBorder", "MsgSeparator", "DiagnosticHint", "DiagnosticVirtualTextHint"):
            if name in ("NonText", "EndOfBuffer", "Whitespace", "SpecialKey", "IblIndent", "IblScope", "VertSplit",
                        "WinSeparator", "FloatBorder", "MsgSeparator"):
                continue  # decoration, not text
            c.deemphasised(name, hl.fg, bg)
        else:
            c.text(name, hl.fg, bg)
    vim_groups = sum(1 for _, w in g.items.values() if w in (BOTH, VIM))
    nvim_groups = sum(1 for _, w in g.items.values() if w in (BOTH, NVIM))
    return (f"{vim_groups} Vim groups, {nvim_groups} Neovim groups (every group Neovim's default scheme colours), "
            + c.check("Vim/Neovim"))


TARGET = Target(
    id="vim",
    title="Vim and Neovim",
    artifact="Vim",
    folder="shx",
    supports="Vim 8.2+, Neovim 0.9+ (tree-sitter names of 0.10+ and 0.9)",
    build=build,
    check=check,
)
