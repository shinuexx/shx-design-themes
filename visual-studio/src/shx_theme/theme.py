"""Maps the ShX palette onto Visual Studio 2026 colour tokens.

Three layers, in the order Visual Studio 2026 reads them:

1. Fluent shell tokens (categories "Shell" and "ShellInternal"): every one of the 122 tokens in
   https://learn.microsoft.com/visualstudio/extensibility/ux-guidelines/theme-color-token-reference
2. A few legacy shell tokens that older tool windows still read (the same set Mads Kristensen's
   Blue Steel pack sets for VS 2026).
3. Editor colours: Fonts and Colors defaults for code, Output, Find Results, Immediate and Command.

Anything not set here falls back to the built-in Dark theme (FallbackId).
"""

from __future__ import annotations

from dataclasses import dataclass

from .palette import BLACK, WHITE, Color, Palette
from .vstheme import AUTO, DARK_THEME, Category, Theme

# Category GUIDs (fixed by Visual Studio)
SHELL = "{73708ded-2d56-4aad-b8eb-73b20d3f4bff}"
SHELL_INTERNAL = "{5af241b7-5627-4d12-bfb1-2b67d11127d7}"
ENVIRONMENT = "{624ed9c3-bdfd-41fa-96c3-7c824ea32e3d}"
TREE_VIEW = "{92ecf08e-8b13-4cf4-99e9-ae2692382185}"
HEADER = "{4997f547-1379-456e-b985-2f413cdfa536}"
TEXT_MANAGER = "{58e96763-1d3b-4e05-b6ba-ff7115fd0b7b}"
LANGUAGE_SERVICE = "{e0187991-b458-4f7e-8ca9-42c9a573b56c}"
MEF = "{75a05685-00a8-4ded-bae5-e7a50bfa929a}"
TEXT_MARKER = "{ff349800-ea43-46c1-8c98-878e78f46501}"
OUTPUT_WINDOW = "{9973efdf-317d-431c-8bc1-5e88cbfd4f7f}"
FIND_RESULTS = "{5c48b2cb-0366-4fbf-9786-0bb37e945687}"
IMMEDIATE_WINDOW = "{6bb65c5a-2f31-4bde-9f48-8a38dc0c63e7}"
COMMAND_WINDOW = "{ee1be240-4e81-4beb-8eea-54322b6b1bf5}"


@dataclass(frozen=True)
class Syntax:
    """Code colours by role. The brand signature sets the tone:
    `auto ShX = website_of("ShInUeXx"); render(&ShX);` -> keyword violet, name cyan,
    function green, string yellow, punctuation in text colour."""

    text: Color
    operator: Color
    local: Color
    global_: Color
    comment: Color
    doc_tag: Color
    keyword: Color
    control: Color
    preprocessor: Color
    macro: Color
    type: Color
    function: Color
    parameter: Color
    field: Color
    enum_member: Color
    namespace: Color
    string: Color
    escape: Color
    number: Color
    label: Color
    excluded: Color
    brace: tuple[Color, Color, Color]
    error: Color


def syntax_of(p: Palette) -> Syntax:
    return Syntax(
        text=p.text,
        operator=p.teal.mix(p.muted, 0.75),
        local=p.soft(p.orange, 0.4),
        global_=p.orange,
        comment=p.faint,
        doc_tag=p.muted,
        keyword=p.secondary,
        control=p.secondary,
        preprocessor=p.highlight,
        macro=p.highlight,
        type=p.primary,
        function=p.success,
        parameter=p.soft(p.primary),
        field=p.soft(p.secondary, 0.7),
        enum_member=p.soft(p.highlight),
        namespace=p.muted,
        string=p.warning,
        escape=p.highlight,
        number=p.danger,
        label=p.highlight,
        excluded=p.dim,
        brace=(p.primary, p.secondary, p.highlight),
        error=p.danger,
    )


@dataclass(frozen=True)
class Surfaces:
    """Where each DS surface lands in the IDE."""

    environment: Color  # main window, title bar, menu bar
    panel: Color        # tool-window and document "cards"
    raised: Color       # hovered / raised controls
    pressed: Color
    code: Color         # editor, Output, Find Results...: the DS terminal background


def surfaces_of(p: Palette) -> Surfaces:
    return Surfaces(environment=p.bg, panel=p.surface, raised=p.surface_2, pressed=p.surface_3, code=p.terminal)


def build_theme(p: Palette, name: str, guid: str) -> Theme:
    theme = Theme(name=name, guid=guid, fallback_id=DARK_THEME)
    s = surfaces_of(p)
    _shell(theme.category("Shell", SHELL), p, s)
    _shell_internal(theme.category("ShellInternal", SHELL_INTERNAL), p, s)
    _legacy_shell(theme, p, s)
    _editor(theme, p, s, syntax_of(p))
    return theme


# --------------------------------------------------------------------------------------------
# 1. Fluent shell tokens
# --------------------------------------------------------------------------------------------

def _shell(c: Category, p: Palette, s: Surfaces) -> None:
    ink = p.text            # "white" of the Fluent dark ramp, tinted to the DS text colour
    on_accent = p.bg        # DS primary button: accent background, page-colour text

    # Accent: DS primary (#38BDF8). Hover/pressed keep Fluent's alpha steps.
    c.bg("AccentFillDefault", p.primary)
    c.bg("AccentFillSecondary", p.primary.alpha(0.90))
    c.bg("AccentFillTertiary", p.primary.alpha(0.80))
    c.bg("AccentFillAlt", p.soft(p.primary))
    c.bg("AccentFillDisabled", ink.alpha(0.16))
    c.bg("AccentFillSenary", p.primary.alpha(0.12))
    c.bg("AccentFillSelectedTextBackground", p.primary.mix(p.bg, 0.45))
    c.bg("AccentFillSelectedTextBackgroundSubtle", p.primary.alpha(0.40))
    c.bg("AccentTextFillPrimary", p.primary)
    c.bg("AccentTextFillSecondary", p.soft(p.primary))
    c.bg("AccentTextFillTertiary", p.primary.mix(p.bg, 0.80))
    c.bg("AccentTextFillDisabled", ink.alpha(0.36))

    # Cards: DS panels are rgba(17,24,39,.68-.72) with a 1px border.
    c.bg("CardBackgroundFillDefault", p.surface.alpha(0.72))
    c.bg("CardBackgroundFillSecondary", p.surface_2.alpha(0.72))
    c.bg("CardBackgroundFillTertiary", p.surface_3.alpha(0.72))
    c.bg("CardStrokeDefault", p.border)
    c.bg("CardStrokeDefaultSolid", p.border_solid)
    c.bg("CardStrokeDefaultSolidAlt", p.terminal)

    # Controls: subtle text-tinted overlays (Fluent structure) with the DS border.
    c.bg("ControlFillDefault", ink.alpha(0.07))
    c.bg("ControlFillSecondary", ink.alpha(0.10))
    c.bg("ControlFillTertiary", ink.alpha(0.04))
    c.bg("ControlFillQuaternary", ink.alpha(0.07))
    c.bg("ControlFillDisabled", ink.alpha(0.04))
    c.bg("ControlFillTransparent", ink.alpha(0))
    c.bg("ControlFillActiveInput", p.bg.alpha(0.76))       # DS input: rgba(11,16,32,.76)
    c.bg("ControlAltFillTransparent", ink.alpha(0))
    c.bg("ControlAltFillSecondary", BLACK.alpha(0.10))
    c.bg("ControlAltFillTertiary", ink.alpha(0.04))
    c.bg("ControlAltFillQuaternary", ink.alpha(0.07))
    c.bg("ControlAltFillDisabled", ink.alpha(0))
    c.bg("ControlSolidFillDefault", p.muted.mix(p.surface, 0.30))
    c.bg("ControlOnImageFillDefault", p.surface.alpha(0.70))
    c.bg("ControlOnImageFillSecondary", p.surface_2)
    c.bg("ControlOnImageFillTertiary", p.bg)
    c.bg("ControlOnImageFillDisabled", p.surface.alpha(0))
    c.bg("ControlStrokeDefault", p.border)
    c.bg("ControlStrokeSecondary", p.muted.alpha(0.18))
    c.bg("ControlStrokeTransparent", ink.alpha(0))
    c.bg("ControlStrokeOnAccentDefault", WHITE.alpha(0.08))
    c.bg("ControlStrokeOnAccentSecondary", BLACK.alpha(0.14))
    c.bg("ControlStrokeOnAccentTertiary", BLACK.alpha(0.22))
    c.bg("ControlStrokeOnAccentDisabled", BLACK.alpha(0.20))
    c.bg("ControlStrokeForStrongFillWhenOnImage", BLACK.alpha(0.42))
    c.bg("ControlStrongFillDefault", p.muted.alpha(0.60))
    c.bg("ControlStrongFillDisabled", p.muted.alpha(0.25))
    c.bg("ControlStrongStrokeDefault", p.muted.alpha(0.70))
    c.bg("ControlStrongStrokeDisabled", p.muted.alpha(0.20))

    c.bg("DividerStrokeDefault", p.muted.alpha(0.18))

    # Focus: DS focus ring = primary.
    c.bg("FocusStrokeOuter", p.primary)
    c.bg("FocusStrokeInner", p.terminal.alpha(0.70))

    c.bg("HyperlinkFillPrimary", p.primary)
    c.bg("HyperlinkFillSecondary", p.soft(p.primary))
    c.bg("HyperlinkFillTertiary", p.primary.alpha(0.90))
    c.bg("HyperlinkFillDisabled", ink.alpha(0.36))

    # Layers and surfaces: navy page, gray-900 cards, terminal-black alt base.
    c.bg("LayerFillDefault", p.surface_2.alpha(0.30))
    c.bg("LayerFillAlt", ink.alpha(0.05))
    c.bg("SolidBackgroundFillBase", s.environment)
    c.bg("SolidBackgroundFillBaseAlt", s.code)
    c.bg("SolidBackgroundFillSecondary", p.sidebar)
    c.bg("SolidBackgroundFillTertiary", s.panel)
    c.bg("SolidBackgroundFillQuaternary", p.surface_2.mix(p.surface, 0.5))
    c.bg("SolidBackgroundFillQuinary", p.surface_2)
    c.bg("SolidBackgroundFillSenary", p.surface_3)
    c.bg("SurfaceBackgroundFillDefault", s.panel)
    c.bg("SurfaceStrokeDefault", p.border)
    c.bg("SurfaceStrokeFlyout", p.border)

    c.bg("ShadowFlyout", BLACK.alpha(0.28))                # DS shadow-md
    c.bg("SmokeFillDefault", p.terminal.alpha(0.55))
    c.bg("SmokeFillInverse", p.surface.alpha(0.70))

    c.bg("SubtleFillTransparent", ink.alpha(0))
    c.bg("SubtleFillSecondary", ink.alpha(0.07))
    c.bg("SubtleFillTertiary", ink.alpha(0.04))
    c.bg("SubtleFillDisabled", ink.alpha(0))

    # Status: DS success / warning / danger / primary, tints at .12 over the page.
    c.bg("SystemFillAttention", p.primary)
    c.bg("SystemFillAttentionBackground", p.primary.alpha(0.10))
    c.bg("SystemFillSolidAttentionBackground", p.tint(p.primary))
    c.bg("SystemFillSuccess", p.success)
    c.bg("SystemFillSuccessBackground", p.tint(p.success))
    c.bg("SystemFillCaution", p.warning)
    c.bg("SystemFillCautionBackground", p.tint(p.warning))
    c.bg("SystemFillCritical", p.danger)
    c.bg("SystemFillCriticalBackground", p.tint(p.danger))
    c.bg("SystemFillNeutral", p.muted.alpha(0.60))
    c.bg("SystemFillNeutralBackground", p.muted.alpha(0.06))
    c.bg("SystemFillSolidNeutral", p.muted)
    c.bg("SystemFillSolidNeutralBackground", p.surface_2)

    c.bg("TextFillPrimary", p.text)
    c.bg("TextFillSecondary", p.muted)
    c.bg("TextFillTertiary", p.faint)
    c.bg("TextFillDisabled", ink.alpha(0.36))
    c.bg("TextOnAccentFillPrimary", on_accent)
    c.bg("TextOnAccentFillSecondary", on_accent.alpha(0.70))
    c.bg("TextOnAccentFillDisabled", on_accent.alpha(0.50))
    c.bg("TextOnAccentFillSelectedText", WHITE)


def _shell_internal(c: Category, p: Palette, s: Surfaces) -> None:
    c.bg("EnvironmentBackground", s.environment)
    c.bg("EnvironmentBody", s.environment)
    c.bg("EnvironmentBodyText", p.text)
    c.bg("EnvironmentBorder", p.primary)                   # neon hairline around the active window
    c.bg("EnvironmentBorderInactive", p.border_solid)
    c.bg("EnvironmentHeader", s.panel)
    c.bg("EnvironmentHeaderInactive", s.panel)
    c.bg("EnvironmentTab", s.panel)
    c.bg("EnvironmentTabInactive", s.panel)
    c.bg("EnvironmentIndicator", p.primary.alpha(0.40))
    c.bg("EnvironmentLayeredBackground", p.surface_2.alpha(0.30))
    c.bg("EnvironmentLayeredBorder", p.border)
    c.bg("EnvironmentLogo", p.primary)
    c.bg("EnvironmentBadge", p.primary.alpha(0.12))

    # Window close button: DS "solid colour + page-colour glyph" pattern, in danger.
    c.bg("CaptionControlCloseFillPrimary", p.danger)
    c.bg("CaptionControlCloseFillSecondary", p.danger.alpha(0.85))
    c.bg("CaptionControlCloseTextFillPrimary", p.bg)
    c.bg("CaptionControlCloseTextFillSecondary", p.bg.alpha(0.80))

    # Status bar: the DS terminal bar at rest, neon when VS is busy.
    c.bg("StatusBarBackgroundFillRest", p.surface_2.alpha(0.52))
    c.bg("StatusBarTextFillRest", p.muted)
    c.bg("StatusBarTextFillDisabled", p.text.alpha(0.36))
    c.bg("StatusBarControlFillSecondary", p.text.alpha(0.12))
    c.bg("StatusBarBackgroundFillSolutionLoading", p.primary)
    c.bg("StatusBarTextFillSolutionLoading", p.bg)
    c.bg("StatusBarBackgroundFillBuilding", p.secondary)
    c.bg("StatusBarTextFillBuilding", p.bg)
    c.bg("StatusBarBackgroundFillDebugging", p.highlight)
    c.bg("StatusBarTextFillDebugging", p.bg)


# --------------------------------------------------------------------------------------------
# 2. Legacy shell tokens still read by older tool windows
# --------------------------------------------------------------------------------------------

def _legacy_shell(theme: Theme, p: Palette, s: Surfaces) -> None:
    env = theme.category("Environment", ENVIRONMENT)
    env.bg("Window", s.panel)
    env.set("ToolWindowBackground", background=s.panel, foreground=p.text)
    env.bg("BrandedUIBackground", s.environment)
    env.bg("ScrollBarBackground", s.panel)

    theme.category("TreeView", TREE_VIEW).set("Background", background=s.panel, foreground=p.text)
    theme.category("Header", HEADER).set("Default", background=p.surface_2.alpha(0.50), foreground=p.text)


# --------------------------------------------------------------------------------------------
# 3. Editor
# --------------------------------------------------------------------------------------------

def _editor(theme: Theme, p: Palette, s: Surfaces, x: Syntax) -> None:
    code = s.code

    # Plain text in every editor-like window uses the DS terminal colours.
    for name, guid in (("Output Window", OUTPUT_WINDOW), ("Find Results", FIND_RESULTS),
                       ("Immediate Window", IMMEDIATE_WINDOW), ("Command Window", COMMAND_WINDOW)):
        theme.category(name, guid).set("Plain Text", background=code, foreground=x.text)

    tm = theme.category("Text Editor Text Manager Items", TEXT_MANAGER)
    tm.set("Plain Text", background=code, foreground=x.text)
    tm.set("Selected Text", background=p.primary.alpha(0.30), foreground=AUTO)
    tm.set("Inactive Selected Text", background=p.surface_2, foreground=AUTO)
    tm.set("Indicator Margin", background=code, foreground=AUTO)
    tm.fg("Line Number", p.dim)
    tm.fg("Selected Line Number", p.primary)
    tm.fg("Visible Whitespace", p.surface_3)

    ls = theme.category("Text Editor Language Service Items", LANGUAGE_SERVICE)
    mef = theme.category("Text Editor MEF Items", MEF)

    # Core classifications. Visual Studio registers some of these under the language-service
    # category and some under MEF, depending on the language, so they are set in both.
    core = {
        "Text": x.text, "Identifier": x.text, "Keyword": x.keyword,
        "Comment": x.comment, "String": x.string, "String(C# @ Verbatim)": x.string,
        "Number": x.number, "Literal": x.number, "Operator": x.operator,
        "Preprocessor Keyword": x.preprocessor, "Excluded Code": x.excluded, "Type": x.type,
        "User Types": x.type, "User Types(Value types)": x.type, "User Types(Interfaces)": x.type,
        "User Types(Delegates)": x.type, "User Types(Enums)": x.type, "User Types(Type parameters)": x.type,
        "Error": x.error,
    }
    for name, color in core.items():
        ls.fg(name, color)
        mef.fg(name, color)

    markup = {
        # XML
        "XML Text": x.text, "XML Keyword": x.keyword, "XML Delimiter": p.muted, "XML Name": x.type,
        "XML Attribute": x.keyword, "XML Attribute Quotes": x.string, "XML Attribute Value": x.string,
        "XML Comment": x.comment, "XML CData Section": p.muted, "XML Processing Instruction": x.preprocessor,
        "XSLT Keyword": x.keyword,
        # XAML
        "XAML Text": x.text, "XAML Keyword": x.keyword, "XAML Delimiter": p.muted, "XAML Name": x.type,
        "XAML Attribute": x.keyword, "XAML Attribute Quotes": x.string, "XAML Attribute Value": x.string,
        "XAML Comment": x.comment, "XAML CData Section": p.muted,
        "XAML Processing Instruction": x.preprocessor, "XAML Markup Extension Class": x.function,
        "XAML Markup Extension Parameter Name": x.field, "XAML Markup Extension Parameter Value": x.string,
        # HTML
        "HTML Element Name": x.type, "HTML Attribute Name": x.keyword, "HTML Attribute": x.keyword,
        "HTML Attribute Value": x.string, "HTML Comment": x.comment, "HTML Tag Delimiter": p.muted,
        "HTML Operator": p.muted, "HTML Entity": x.escape, "HTML Server-Side Script": x.macro,
        # CSS
        "CSS Keyword": x.keyword, "CSS Comment": x.comment, "CSS Selector": x.type,
        "CSS Property Name": x.field, "CSS Property Value": x.text, "CSS String Value": x.string,
        # SQL
        "SQL Stored Procedure": x.function, "SQL System Table": x.type, "SQL System Function": x.function,
        "SQL Operator": x.operator, "SQL String": x.string, "SQLCMD Command": x.preprocessor,
    }
    for name, color in markup.items():
        ls.fg(name, color)
        mef.fg(name, color)

    # Roslyn (C#, VB) semantic classifications.
    roslyn = {
        "keyword - control": x.control, "keyword - contextual": x.keyword,
        "preprocessor text": x.preprocessor, "punctuation": x.text, "operator - overloaded": x.function,
        "string - verbatim": x.string, "string - escape character": x.escape,
        "class name": x.type, "record class name": x.type, "struct name": x.type,
        "record struct name": x.type, "interface name": x.type, "enum name": x.type,
        "delegate name": x.type, "module name": x.type, "type parameter name": x.type,
        "method name": x.function, "extension method name": x.function,
        "local name": x.local, "parameter name": x.parameter,
        "field name": x.field, "property name": x.field, "event name": x.field,
        "constant name": x.enum_member, "enum member name": x.enum_member,
        "namespace name": x.namespace, "label name": x.label,
        "xml doc comment - text": x.comment, "xml doc comment - comment": x.comment,
        "xml doc comment - delimiter": x.comment, "xml doc comment - name": x.doc_tag,
        "xml doc comment - attribute name": x.doc_tag, "xml doc comment - attribute quotes": x.comment,
        "xml doc comment - attribute value": x.comment, "xml doc comment - cdata section": x.comment,
        "xml doc comment - entity reference": x.escape,
        "xml doc comment - processing instruction": x.comment,
        "regex - text": x.string, "regex - comment": x.comment, "regex - character class": x.keyword,
        "regex - anchor": x.control, "regex - quantifier": x.escape, "regex - grouping": x.type,
        "regex - alternation": x.escape, "regex - self escaped character": x.string,
        "regex - other escape": x.escape,
        "json - comment": x.comment, "json - number": x.number, "json - string": x.string,
        "json - keyword": x.keyword, "json - text": x.text, "json - operator": x.operator,
        "json - punctuation": x.text, "json - property name": x.type, "json - constructor name": x.function,
        "JSON Property Name": x.type,
    }
    for name, color in roslyn.items():
        mef.fg(name, color)

    # C++ (MSVC IntelliSense semantic and syntactic tokens).
    cpp = {
        "CppMacroSemanticTokenFormat": x.macro,
        "CppEnumSemanticTokenFormat": x.enum_member,
        "CppGlobalVariableSemanticTokenFormat": x.global_,
        "CppLocalVariableSemanticTokenFormat": x.local,
        "CppParameterSemanticTokenFormat": x.parameter,
        "CppTypeSemanticTokenFormat": x.type,
        "CppRefTypeSemanticTokenFormat": x.type,
        "CppValueTypeSemanticTokenFormat": x.type,
        "CppClassTemplateSemanticTokenFormat": x.type,
        "CppGenericTypeSemanticTokenFormat": x.type,
        "CppFunctionSemanticTokenFormat": x.function,
        "CppMemberFunctionSemanticTokenFormat": x.function,
        "CppStaticMemberFunctionSemanticTokenFormat": x.function,
        "CppFunctionTemplateSemanticTokenFormat": x.function,
        "CppMemberFieldSemanticTokenFormat": x.field,
        "CppStaticMemberFieldSemanticTokenFormat": x.field,
        "CppPropertySemanticTokenFormat": x.field,
        "CppEventSemanticTokenFormat": x.field,
        "CppNamespaceSemanticTokenFormat": x.namespace,
        "CppLabelSemanticTokenFormat": x.label,
        "CppOperatorSemanticTokenFormat": x.function,
        "CppMemberOperatorSemanticTokenFormat": x.function,
        "CppNewDeleteSemanticTokenFormat": x.keyword,
        "CppUDLRawSemanticTokenFormat": x.number,
        "CppUDLNumberSemanticTokenFormat": x.number,
        "CppUDLStringSemanticTokenFormat": x.string,
        "CppControlKeywordSyntacticTokenFormat": x.control,
        "CppStringEscapeCharacterSyntacticTokenFormat": x.escape,
        "CppStringDelimiterCharacterSyntacticTokenFormat": x.string,
        "C/C++ User Keywords": x.keyword,
    }
    for name, color in cpp.items():
        mef.fg(name, color)

    # Brace pair colourisation (VS 2026) and brace matching.
    for level, color in zip(("one", "two", "three"), x.brace):
        mef.fg(f"brace pair level {level}", color)
    mef.fg("mismatched brace", x.error)
    mef.set("brace matching", background=p.primary.mix(code, 0.28), foreground=AUTO)

    # Editor chrome.
    mef.fg("Line Number", p.dim)
    mef.fg("Selected Line Number", p.primary)
    mef.set("CurrentLineActiveFormat", background=p.surface.mix(code, 0.55), foreground=p.surface_2)
    mef.set("CurrentLineInactiveFormat", background=code, foreground=p.surface)
    mef.fg("Block Structure Adornments", p.surface_3)
    mef.fg("urlformat", p.primary)
    mef.set("MarkerFormatDefinition/HighlightedReference", background=p.primary.mix(code, 0.22), foreground=AUTO)
    mef.set("MarkerFormatDefinition/HighlightedWrittenReference", background=p.secondary.mix(code, 0.24),
            foreground=AUTO)
    mef.set("MarkerFormatDefinition/HighlightedDefinition", background=p.primary.mix(code, 0.22), foreground=AUTO)
    mef.set("MarkerFormatDefinition/FindHighlight", background=p.warning.mix(code, 0.28), foreground=AUTO)
    mef.set("Peek Background", background=p.surface, foreground=AUTO)
    mef.set("Peek Background Unfocused", background=p.bg, foreground=AUTO)
    mef.fg("Peek Focused Border", p.primary)
    mef.fg("Peek Label Text", p.text)
    mef.set("Peek Highlighted Text", background=p.warning.mix(p.surface, 0.24), foreground=AUTO)
    mef.set("Peek Highlighted Text Unfocused", background=p.warning.mix(p.bg, 0.16), foreground=AUTO)
    mef.fg("Track reverted changes", p.primary)

    marker = theme.category("Text Editor Text Marker Items", TEXT_MARKER)
    marker.fg("compiler error", p.danger)
    marker.fg("syntax error", p.danger)
    marker.fg("compiler warning", p.warning)
    marker.fg("other error", p.secondary)
    marker.fg("hinted suggestion", p.muted)
    marker.set("Track Changes before save", background=p.warning, foreground=p.warning)
    marker.set("Track Changes after save", background=p.success, foreground=p.success)
    marker.set("Brace Matching (Rectangle)", background=p.primary.mix(code, 0.28), foreground=AUTO)
    marker.set("Breakpoint (Enabled)", background=p.danger.mix(code, 0.30), foreground=p.text)
    marker.set("Current Statement", background=p.warning.mix(code, 0.30), foreground=p.text)
    marker.set("Call Return", background=p.success.mix(code, 0.22), foreground=p.text)
    marker.set("Bookmark", background=p.secondary, foreground=p.secondary)
    marker.set("Code Snippet Field", background=p.secondary.mix(code, 0.22), foreground=AUTO)
    marker.set("Refactoring Background", background=p.primary.mix(code, 0.18), foreground=AUTO)
    marker.set("Refactoring Current Field", background=p.primary.mix(code, 0.30), foreground=AUTO)
