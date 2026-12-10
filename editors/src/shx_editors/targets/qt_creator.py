"""Qt Creator: themes/shx.creatortheme (the IDE) and styles/shx.xml (the text editor colour scheme).

A user theme cannot include Qt Creator's own token files (includes resolve next to the theme file), so the
theme sets every key of Qt Creator's Color enum itself (data/qt-creator.json, from theme.h): the 2024 design
tokens (Token_*) from the palette, and every older key through one of those tokens or a palette colour.
The colour scheme sets every text style Qt Creator names (texteditorconstants.cpp).
"""

from __future__ import annotations

import xml.etree.ElementTree as ET

from ..buildinfo import BuildInfo
from ..common import ANSI, SHX, UI, X, Color, Contrast, header, lines, load_data
from . import Files, Target

THEME = "themes/shx.creatortheme"
SCHEME = "styles/shx.xml"


def _argb(c: Color) -> str:
    return f"{c.a:02x}{c.r:02x}{c.g:02x}{c.b:02x}"


def palette() -> dict[str, Color]:
    """[Palette]: named colours the [Colors] section refers to."""
    p, u = SHX, UI
    named = {
        "shxBg": p.bg, "shxSurface": p.surface, "shxSurface2": p.surface2, "shxSurface3": p.surface3,
        "shxCode": u.code, "shxText": u.text, "shxMuted": u.muted, "shxFaint": u.faint, "shxDim": u.dim,
        "shxBorder": p.border_solid, "shxPrimary": p.primary, "shxSecondary": p.secondary, "shxSuccess": p.success,
        "shxWarning": p.warning, "shxDanger": p.danger, "shxHighlight": p.highlight, "shxTeal": p.teal,
        "shxOrange": p.orange,
    }
    return named


def tokens() -> dict[str, str | Color]:
    """Qt Creator's design tokens (dark.figmatokens in Qt Creator) in ShX colours."""
    p, u = SHX, UI

    def note(accent: Color, name: str) -> dict[str, Color | str]:
        return {f"Token_Notification_{name}_Default": accent,
                f"Token_Notification_{name}_Muted": accent.mix(p.bg, 0.55),
                f"Token_Notification_{name}_Subtle": accent.alpha(0.14).over(p.surface)}

    t: dict[str, str | Color] = {
        "Token_Basic_Black": "shxCode",
        "Token_Basic_White": "shxText",
        "Token_Basic_Inverted": "shxText",
        "Token_Accent_Default": "shxPrimary",
        "Token_Accent_Muted": p.primary.mix(p.bg, 0.7),
        "Token_Accent_Subtle": p.primary.alpha(0.22).over(p.surface),
        "Token_Background_Default": "shxBg",       # window, mode bar
        "Token_Background_Muted": "shxSurface",    # panels, tool bars, popups
        "Token_Background_Subtle": "shxSurface2",  # inputs, disabled fills
        "Token_Foreground_Default": "shxSurface3",
        "Token_Foreground_Muted": p.primary.alpha(0.24).over(p.bg),  # selection
        "Token_Foreground_Subtle": u.text.alpha(0.08).over(p.bg),    # hover
        "Token_Text_Default": "shxText",
        "Token_Text_Muted": "shxMuted",
        "Token_Text_Subtle": "shxFaint",
        "Token_Text_Accent": "shxPrimary",
        "Token_Text_On_Accent": "shxBg",
        "Token_Stroke_Strong": "shxMuted",
        "Token_Stroke_Muted": "shxSurface3",
        "Token_Stroke_Subtle": "shxBorder",
        "Token_Gradient01_Start": "shxPrimary",
        "Token_Gradient01_End": "shxSecondary",
        "Token_Gradient02_Start": "shxSuccess",
        "Token_Gradient02_End": "shxPrimary",
    }
    t.update(note(p.warning, "Alert"))
    t.update(note(p.success, "Success"))
    t.update(note(p.primary, "Neutral"))
    t.update(note(p.danger, "Danger"))
    return t


def colors() -> dict[str, str | Color]:
    """[Colors]: every key of Qt Creator's Color enum."""
    p, u = SHX, UI
    tk = "Token_"
    c: dict[str, str | Color] = dict(tokens())
    via = {
        # Shell
        "BackgroundColorDark": "Background_Default", "BackgroundColorHover": "Foreground_Subtle",
        "BackgroundColorNormal": "Background_Default", "BackgroundColorSelected": "Foreground_Muted",
        "BackgroundColorDisabled": "Background_Subtle", "BadgeLabelBackgroundColorChecked": "Background_Default",
        "BadgeLabelBackgroundColorUnchecked": "Foreground_Muted", "BadgeLabelTextColorChecked": "Text_Default",
        "BadgeLabelTextColorUnchecked": "Text_Default", "ComboBoxTextColor": "Text_Muted",
        "DockWidgetResizeHandleColor": "Stroke_Subtle", "EditorPlaceholderColor": "Background_Muted",
        "FancyToolBarSeparatorColor": "Stroke_Subtle", "FancyTabBarSelectedBackgroundColor": "Background_Muted",
        "FancyTabWidgetDisabledSelectedTextColor": "Text_Subtle",
        "FancyTabWidgetDisabledUnselectedTextColor": "Text_Subtle",
        "FancyTabWidgetEnabledSelectedTextColor": "Text_Default",
        "FancyTabWidgetEnabledUnselectedTextColor": "Text_Muted", "FancyToolButtonHoverColor": "Foreground_Subtle",
        "FancyToolButtonSelectedColor": "Foreground_Muted", "FancyToolButtonHighlightColor": "Accent_Default",
        "InfoBarBackground": "Notification_Alert_Subtle", "InfoBarText": "Text_Default",
        "MenuBarItemTextColorDisabled": "Text_Subtle", "MenuBarItemTextColorNormal": "Text_Default",
        "MenuItemTextColorDisabled": "Text_Subtle", "MenuItemTextColorNormal": "Text_Default",
        "MiniProjectTargetSelectorBackgroundColor": "Background_Muted",
        "MiniProjectTargetSelectorBorderColor": "Stroke_Subtle", "MiniProjectTargetSelectorTextColor": "Text_Muted",
        "OutputPaneButtonFlashColor": "Notification_Danger_Default",
        "OutputPaneToggleButtonTextColorChecked": "Text_Default",
        "OutputPaneToggleButtonTextColorUnchecked": "Text_Muted", "PanelStatusBarBackgroundColor": "Background_Muted",
        "PanelTextColorDark": "Text_Default", "PanelTextColorMid": "Text_Muted", "PanelTextColorLight": "Text_Default",
        "ProgressBarColorError": "Notification_Danger_Default",
        "ProgressBarColorFinished": "Notification_Success_Default", "ProgressBarColorNormal": "Accent_Default",
        "ProgressBarTitleColor": "Text_Default", "ProgressBarBackgroundColor": "Background_Subtle",
        "SplitterColor": "Stroke_Subtle", "TextColorDisabled": "Text_Subtle",
        "TextColorError": "Notification_Danger_Default", "TextColorLink": "Text_Accent",
        "TextColorNormal": "Text_Default",
        # QPalette
        "PaletteWindow": "Background_Default", "PaletteWindowText": "Text_Default", "PaletteBase": "Background_Muted",
        "PaletteAlternateBase": "Background_Subtle", "PaletteToolTipBase": "Background_Muted",
        "PaletteToolTipText": "Text_Default", "PaletteText": "Text_Default", "PaletteButton": "Background_Subtle",
        "PaletteButtonText": "Text_Default", "PaletteBrightText": "Text_Default",
        "PaletteHighlight": "Foreground_Muted", "PaletteHighlightedText": "Text_Default",
        "PaletteLink": "Text_Accent", "PaletteLinkVisited": "Text_Accent", "PaletteLight": "Foreground_Default",
        "PaletteMidlight": "Stroke_Muted", "PaletteDark": "Background_Default", "PaletteMid": "Stroke_Muted",
        "PaletteShadow": "Basic_Black", "PalettePlaceholderText": "Text_Subtle", "PaletteAccent": "Accent_Default",
        # Icons
        "IconsBaseColor": "Text_Muted", "IconsDisabledColor": "Text_Subtle",
        "IconsInfoColor": "Notification_Neutral_Default", "IconsInfoToolBarColor": "Notification_Neutral_Default",
        "IconsWarningColor": "Notification_Alert_Default", "IconsWarningToolBarColor": "Notification_Alert_Default",
        "IconsErrorColor": "Notification_Danger_Default", "IconsErrorToolBarColor": "Notification_Danger_Default",
        "IconsRunColor": "Notification_Success_Default", "IconsRunToolBarColor": "Notification_Success_Default",
        "IconsStopColor": "Notification_Danger_Default", "IconsStopToolBarColor": "Notification_Danger_Default",
        "IconsInterruptColor": "Notification_Neutral_Default",
        "IconsInterruptToolBarColor": "Notification_Neutral_Default", "IconsDebugColor": "Text_Muted",
        "IconsNavigationArrowsColor": "Notification_Alert_Default", "IconsBuildHammerHandleColor": "Text_Muted",
        "IconsBuildHammerHeadColor": "Text_Muted",
        # Marks and panes
        "CodeModel_Error_TextMarkColor": "Notification_Danger_Default",
        "CodeModel_Warning_TextMarkColor": "Notification_Alert_Default",
        "CodeModel_Info_TextMarkColor": "Notification_Neutral_Default",
        "Bookmarks_TextMarkColor": "Notification_Neutral_Muted",
        "Debugger_Breakpoint_TextMarkColor": "Notification_Danger_Default",
        "ProjectExplorer_TaskError_TextMarkColor": "Notification_Danger_Default",
        "ProjectExplorer_TaskWarn_TextMarkColor": "Notification_Alert_Default",
        "Debugger_WatchItem_ValueNormal": "Text_Default", "Debugger_WatchItem_ValueInvalid": "Text_Subtle",
        "Debugger_WatchItem_ValueChanged": "Notification_Danger_Default",
        "TextEditor_SearchResult_ScrollBarColor": "Notification_Alert_Default",
        "TextEditor_Selection_ScrollBarColor": "Foreground_Muted",
        "TextEditor_CurrentLine_ScrollBarColor": "Foreground_Default",
        "TextEditor_MergeConflictCurrent_ScrollBarColor": "Notification_Success_Default",
        "TextEditor_MergeConflictIncoming_ScrollBarColor": "Notification_Neutral_Default",
        "TextEditor_MergeConflictBase_ScrollBarColor": "Text_Muted",
        "Timeline_TextColor": "Text_Default", "Timeline_BackgroundColor1": "Background_Default",
        "Timeline_BackgroundColor2": "Background_Muted", "Timeline_DividerColor": "Stroke_Subtle",
        "Timeline_HighlightColor": "Accent_Default", "Timeline_PanelBackgroundColor": "Background_Muted",
        "Timeline_PanelHeaderColor": "Background_Muted", "Timeline_HandleColor": "Text_Subtle",
        "Timeline_RangeColor": "Foreground_Muted",
        "ChatUserMessageBackground": "Notification_Neutral_Subtle", "ChatToolCallBackground": "Background_Subtle",
        "ChatPlanBackground": "Notification_Alert_Subtle",
    }
    for key, token in via.items():
        c[key] = tk + token
    for key in [k for k in load_data("qt-creator")["colors"] if k.startswith("Palette") and k.endswith("Disabled")]:
        base = key.removesuffix("Disabled")
        c[key] = "Token_Text_Subtle" if "Text" in base or "Link" in base else "Token_Background_Subtle"
    c.update({
        "DetailsWidgetBackgroundColor": u.text.alpha(0.05).over(p.surface),
        "TextColorHighlightBackground": u.find_match,
        # Code model icons: the syntax colours
        "IconsCodeModelKeywordColor": X["keyword"], "IconsCodeModelClassColor": X["type"],
        "IconsCodeModelStructColor": X["type"], "IconsCodeModelFunctionColor": X["function"],
        "IconsCodeModelVariableColor": X["field"], "IconsCodeModelEnumColor": X["enumMember"],
        "IconsCodeModelMacroColor": X["macro"], "IconsCodeModelAttributeColor": X["macro"],
        "IconsCodeModelUniformColor": X["parameter"], "IconsCodeModelVaryingColor": X["global"],
        "IconsCodeModelOverlayBackgroundColor": p.bg.alpha(0.7), "IconsCodeModelOverlayForegroundColor": u.text,
        # Output panes
        "OutputPanes_DebugTextColor": "shxMuted", "OutputPanes_ErrorMessageTextColor": "shxDanger",
        "OutputPanes_MessageOutput": "shxPrimary", "OutputPanes_NormalMessageTextColor": "shxTeal",
        "OutputPanes_StdErrTextColor": "shxDanger", "OutputPanes_StdOutTextColor": "shxText",
        "OutputPanes_WarningMessageTextColor": "shxWarning", "OutputPanes_TestPassTextColor": "shxSuccess",
        "OutputPanes_TestFailTextColor": "shxDanger", "OutputPanes_TestXFailTextColor": p.soft(p.success),
        "OutputPanes_TestXPassTextColor": p.soft(p.danger), "OutputPanes_TestSkipTextColor": "shxMuted",
        "OutputPanes_TestWarnTextColor": "shxWarning", "OutputPanes_TestFatalTextColor": "shxDanger",
        "OutputPanes_TestDebugTextColor": "shxTeal", "OutputPanes_SearchResultBackgroundColor": u.find_match,
        "Debugger_LogWindow_LogInput": "shxPrimary", "Debugger_LogWindow_LogStatus": "shxSuccess",
        "Debugger_LogWindow_LogTime": "shxMuted",
        # Version control
        "VcsBase_FileStatusUnknown_TextColor": "shxText", "VcsBase_FileUntracked_TextColor": "shxFaint",
        "VcsBase_FileAdded_TextColor": "shxSuccess", "VcsBase_FileModified_TextColor": "shxPrimary",
        "VcsBase_FileDeleted_TextColor": "shxDanger", "VcsBase_FileRenamed_TextColor": "shxSecondary",
        "VcsBase_FileUnmerged_TextColor": "shxWarning",
        # Terminal
        "TerminalForeground": "shxText", "TerminalBackground": "shxCode", "TerminalSelection": u.selection_a,
        "TerminalFindMatch": u.find_match_a,
    })
    for i, color in enumerate(ANSI.values()):
        c[f"TerminalAnsi{i}"] = color
    return c


FLAGS = {
    "DrawTargetSelectorBottom": False, "DrawSearchResultWidgetFrame": False, "DrawIndicatorBranch": True,
    "DrawToolBarHighlights": False, "DrawToolBarBorders": True, "ComboBoxDrawTextShadow": False,
    "DerivePaletteFromTheme": True, "DerivePaletteFromThemeIfNeeded": False, "FlatToolBars": True,
    "FlatSideBarIcons": True, "FlatProjectsMode": True, "FlatMenuBar": True, "ToolBarIconShadow": False,
    "WindowColorAsBase": False, "DarkUserInterface": True,
}


def render_theme(info: BuildInfo) -> str:
    def value(v: str | Color) -> str:
        return v if isinstance(v, str) else _argb(v)

    return lines(
        [f"; {line}" for line in header(info, "Qt Creator")],
        "[General]",
        "ThemeName=ShX",
        "PreferredStyles=",
        # Qt Creator looks for the default scheme in its installation only, so a bundled dark scheme until
        # ShX is chosen in Preferences > Text Editor > Font & Colors.
        "DefaultTextEditorColorScheme=dark-2024.xml",
        "DefaultToolbarStyle=Relaxed",
        "",
        "[Palette]",
        [f"{k}={_argb(v)}" for k, v in palette().items()],
        "",
        "[Colors]",
        [f"{k}={value(v)}" for k, v in colors().items()],
        "",
        "[Flags]",
        [f"{k}={'true' if v else 'false'}" for k, v in FLAGS.items()],
    )


def scheme_styles() -> dict[str, dict[str, str]]:
    p, u = SHX, UI

    def s(fg: Color | None = None, bg: Color | None = None, *, bold: bool = False, italic: bool = False,
          underline: tuple[Color, str] | None = None) -> dict[str, str]:
        out: dict[str, str] = {}
        if fg:
            out["foreground"] = fg.hex_str.lower() if fg.a == 255 else fg.over(u.code).hex_str.lower()
        if bg:
            out["background"] = bg.hex_str.lower() if bg.a == 255 else bg.over(u.code).hex_str.lower()
        if bold:
            out["bold"] = "true"
        if italic:
            out["italic"] = "true"
        if underline:
            out["underlineColor"] = underline[0].hex_str.lower()
            out["underlineStyle"] = underline[1]
        return out

    return {
        "Text": s(u.text, u.code),
        "Link": s(p.primary),
        "Selection": s(bg=u.selection),
        "LineNumber": s(u.dim, u.code),
        "SearchResult": s(bg=u.find_match),
        "SearchResultAlt1": s(u.text, p.primary.alpha(0.24)),
        "SearchResultAlt2": s(u.text, p.danger.alpha(0.24)),
        "SearchResultContainingFunction": s(u.text, u.line_highlight),
        "SearchScope": s(bg=p.secondary.alpha(0.16)),
        "Parentheses": s(p.primary, u.bracket_match, bold=True),
        "ParenthesesMismatch": s(p.bg, p.danger),
        "AutoComplete": s(u.text, p.surface2),
        "CurrentLine": s(bg=u.line_highlight),
        "CurrentLineNumber": s(u.line_number_active, bold=True),
        "Occurrences": s(bg=u.word_highlight),
        "Occurrences.Unused": s(u.faint, underline=(u.faint, "DotLine")),
        "Occurrences.Rename": s(u.text, p.danger.alpha(0.24)),
        "Number": s(X["number"]),
        "String": s(X["string"]),
        "Type": s(X["type"]),
        "Concept": s(X["type"]),
        "TemplateParameter": s(X["type"], italic=True),
        "Namespace": s(X["namespace"]),
        "Local": s(X["local"]),
        "Parameter": s(X["parameter"]),
        "Global": s(X["global"]),
        "Field": s(X["field"]),
        "Static": s(italic=True),
        "VirtualMethod": s(italic=True),
        "Function": s(X["function"]),
        "Keyword": s(X["keyword"]),
        "PrimitiveType": s(X["type"]),
        "Operator": s(X["operator"]),
        "Overloaded Operator": s(X["function"]),
        "Punctuation": s(X["text"]),
        "Preprocessor": s(X["preprocessor"]),
        "Macro": s(X["macro"]),
        "Label": s(X["label"]),
        "Attribute": s(X["macro"]),
        "Comment": s(X["comment"]),
        "Doxygen.Comment": s(X["comment"]),
        "Doxygen.Tag": s(X["docTag"]),
        "VisualWhitespace": s(u.whitespace),
        "TrailingWhitespace": s(bg=p.danger.alpha(0.3)),
        "QmlLocalId": s(X["local"]),
        "QmlExternalId": s(X["global"]),
        "QmlTypeId": s(X["type"]),
        "QmlRootObjectProperty": s(X["field"]),
        "QmlScopeObjectProperty": s(X["field"]),
        "QmlExternalObjectProperty": s(X["field"], italic=True),
        "JsScopeVar": s(X["local"]),
        "JsImportVar": s(X["namespace"]),
        "JsGlobalVar": s(X["global"]),
        "QmlStateName": s(X["enumMember"]),
        "Binding": s(X["field"]),
        "DisabledCode": s(X["excluded"]),
        "InlayText": s(u.faint, italic=True),
        "AddedLine": s(p.success),
        "RemovedLine": s(p.danger),
        "DiffFile": s(p.primary, bold=True),
        "DiffLocation": s(p.secondary),
        "DiffFileLine": s(u.muted, u.panel),
        "DiffContextLine": s(u.muted, u.panel),
        "DiffSourceLine": s(bg=u.deleted_bg),
        "DiffSourceChar": s(bg=p.danger.alpha(0.35)),
        "DiffDestLine": s(bg=u.added_bg),
        "DiffDestChar": s(bg=p.success.alpha(0.35)),
        "MergeConflictCurrent": s(bg=p.success.alpha(0.14)),
        "MergeConflictIncoming": s(bg=p.primary.alpha(0.14)),
        "MergeConflictBase": s(bg=p.muted.alpha(0.14)),
        "LogChangeLine": s(p.danger),
        "LogAuthorName": s(p.secondary),
        "LogCommitDate": s(p.primary),
        "LogCommitHash": s(p.warning),
        "LogCommitSubject": s(u.text),
        "LogCommitFooter": s(u.muted),
        "LogDecoration": s(p.success),
        "Error": s(underline=(p.danger, "WaveUnderline")),
        "ErrorContext": s(underline=(p.danger, "DotLine")),
        "SpellError": s(underline=(p.danger, "DashUnderline")),
        "Warning": s(underline=(p.warning, "WaveUnderline")),
        "WarningContext": s(underline=(p.warning, "DotLine")),
        "Info": s(underline=(p.primary, "WaveUnderline")),
        "InfoContext": s(underline=(p.primary, "DotLine")),
        "Declaration": s(),
        "FunctionDefinition": s(),
        "OutputArgument": s(italic=True),
        "StaticMember": s(italic=True),
        "CocoCodeAdded": s(bg=p.primary.alpha(0.14)),
        "CocoPartiallyCovered": s(bg=p.warning.alpha(0.14)),
        "CocoNotCovered": s(bg=p.danger.alpha(0.14)),
        "CocoFullyCovered": s(bg=p.success.alpha(0.14)),
        "CocoManuallyValidated": s(bg=p.secondary.alpha(0.14)),
        "CocoDeadCode": s(bg=p.muted.alpha(0.14)),
        "CocoExecutionCountTooLow": s(bg=p.orange.alpha(0.14)),
        "CocoNotCoveredInfo": s(bg=p.danger.alpha(0.3)),
        "CocoCoveredInfo": s(bg=p.success.alpha(0.3)),
        "CocoManuallyValidatedInfo": s(bg=p.secondary.alpha(0.3)),
        "Markdown.Heading": s(X["type"], bold=True),
        "Markdown.Emphasis": s(italic=True),
        "Markdown.Strong": s(bold=True),
        "Markdown.Strikethrough": s(u.muted),
        "Markdown.Link": s(p.primary),
        "Markdown.Code": s(X["string"]),
        "Markdown.Blockquote": s(u.muted, italic=True),
        "Markdown.List": s(X["macro"]),
        "Markdown.Rule": s(u.muted),
        "Markdown.Table": s(X["text"]),
    }


def render_scheme(info: BuildInfo) -> str:
    root = ET.Element("style-scheme", {"version": "1.0", "name": "ShX"})
    for name, attrs in scheme_styles().items():
        ET.SubElement(root, "style", {"name": name, **attrs})
    ET.indent(root, space="  ")
    comment = "\n".join(f"  {line}" for line in header(info, "Qt Creator"))
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<!--\n{comment}\n-->\n{ET.tostring(root, encoding="unicode")}\n'


def build(info: BuildInfo) -> Files:
    return {THEME: render_theme(info).encode("utf-8"), SCHEME: render_scheme(info).encode("utf-8")}


def check(files: Files) -> str:
    known = load_data("qt-creator")
    errors = []
    sections: dict[str, dict[str, str]] = {}
    current = None
    for raw in files[THEME].decode().splitlines():
        line = raw.strip()
        if not line or line.startswith(";"):
            continue
        if line.startswith("["):
            current = line.strip("[]")
            sections[current] = {}
            continue
        key, _, value = line.partition("=")
        if current is None or key in sections[current]:
            errors.append(f"{key}: outside a section or set twice")
            continue
        sections[current][key] = value
    colors_ = sections.get("Colors", {})
    pal = sections.get("Palette", {})
    missing = [k for k in known["colors"] if k not in colors_]
    unknown = [k for k in colors_ if k not in known["colors"]]
    if missing or unknown:
        errors.append(f"[Colors]: missing {missing}, unknown {unknown}")
    if set(sections.get("Flags", {})) != set(known["flags"]):
        errors.append(f"[Flags] must set exactly {known['flags']}")

    def resolve(value: str, seen: tuple[str, ...] = ()) -> Color | None:
        if value in pal:
            return resolve(pal[value], seen)
        if value in colors_ and value not in seen:
            return resolve(colors_[value], (*seen, value))
        if len(value) == 8 and all(ch in "0123456789abcdef" for ch in value):
            return Color(int(value[2:4], 16), int(value[4:6], 16), int(value[6:8], 16), int(value[0:2], 16))
        return None

    resolved = {}
    for key, value in colors_.items():
        color = resolve(value)
        if color is None:
            errors.append(f"[Colors] {key}={value}: neither a palette name, a key nor aarrggbb")
        else:
            resolved[key] = color
    root = ET.fromstring(files[SCHEME])
    names = [s.get("name") for s in root]
    if sorted(names) != sorted(known["styles"]):
        errors.append(f"styles: missing {sorted(set(known['styles']) - set(names))}, "
                      f"unknown {sorted(set(names) - set(known['styles']))}")
    if errors:
        raise SystemExit("Qt Creator:\n  " + "\n  ".join(errors))

    c = Contrast()
    bg = Color.hex(root.find("style[@name='Text']").get("background"))  # type: ignore[union-attr]
    for style in root:
        fg = style.get("foreground")
        if not fg:
            continue
        name = style.get("name")
        back = Color.hex(style.get("background")) if style.get("background") else bg
        if name in ("Comment", "Doxygen.Comment", "LineNumber", "VisualWhitespace", "DisabledCode", "InlayText",
                    "Occurrences.Unused", "Markdown.Rule", "Markdown.Strikethrough", "DiffFileLine",
                    "DiffContextLine", "LogCommitFooter"):
            if name != "VisualWhitespace":
                c.deemphasised(f"scheme {name}", Color.hex(fg), back)
        else:
            c.text(f"scheme {name}", Color.hex(fg), back)
    for fg, bg_key in (("TextColorNormal", "BackgroundColorNormal"), ("PaletteText", "PaletteBase"),
                       ("PaletteWindowText", "PaletteWindow"), ("PaletteHighlightedText", "PaletteHighlight"),
                       ("PanelTextColorMid", "PanelStatusBarBackgroundColor"), ("InfoBarText", "InfoBarBackground"),
                       ("MenuItemTextColorNormal", "PaletteWindow"), ("TextColorLink", "PaletteBase"),
                       ("OutputPanes_StdOutTextColor", "TerminalBackground"),
                       ("OutputPanes_ErrorMessageTextColor", "TerminalBackground"),
                       ("OutputPanes_NormalMessageTextColor", "TerminalBackground")):
        c.text(f"theme {fg} on {bg_key}", resolved[fg], resolved[bg_key])
    c.deemphasised("theme TextColorDisabled", resolved["TextColorDisabled"], resolved["BackgroundColorNormal"])
    return (f"theme sets all {len(known['colors'])} colours and {len(known['flags'])} flags, "
            f"scheme all {len(known['styles'])} text styles, " + c.check("Qt Creator"))


TARGET = Target(
    id="qt-creator",
    title="Qt Creator",
    artifact="QtCreator",
    folder="ShX-QtCreator",
    supports="Qt Creator 14+ (2024 design tokens; theme keys as of data/qt-creator.json)",
    build=build,
    check=check,
)
