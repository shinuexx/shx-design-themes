"""Notepad++: themes/ShX.xml, every lexer and style of Notepad++'s stylers.model.xml in ShX colours.

data/notepad-plus-plus.json holds the model's lexers and style names (no colours). Each style gets a role
from its name (COMMENT LINE -> comment, INSTRUCTION WORD -> keyword, ...); numbered keyword lists get
distinct roles, and the ANSI styles ("RED on BLACK") take the palette's terminal colours.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET

from ..buildinfo import BuildInfo
from ..common import ANSI, SHX, UI, X, Color, Contrast, header, load_data
from . import Files, Target

FILE = "themes/ShX.xml"
BOLD, ITALIC, UNDERLINE = 1, 2, 4


def _hex(c: Color) -> str:
    """RRGGBB without '#', as Notepad++ writes it; translucent colours are flattened over the code background."""
    c = c if c.a == 255 else c.over(UI.code)
    return f"{c.r:02X}{c.g:02X}{c.b:02X}"


# Numbered keyword lists (KEYWORD2, USER KEYWORDS 3, ...) get distinct roles, in this order after the first.
SECONDARY = ("type", "function", "enumMember", "macro", "field", "namespace", "label", "escape")

# Ordered: the first matching rule wins. Patterns match the upper-cased style name.
RULES: list[tuple[str, str]] = [
    (r"^(DEFAULT( STYLE| TEXT STYLE)?|TEXT|WHITE ?SPACE|IDENTIFIERS?|NAME|WORD IN QUOTE|IN QUOTE)$", "text"),
    (r"COMMENT DOC KEYWORD|DOC(UMENTATION)? (HELPER|MACRO)|COMMENT KEY|DSC COMMENT", "docTag"),
    (r"COMMENT|^POD|^COMMENT-BLOCKS$", "comment"),
    (r"DIFF ADDITION|^ADDED$|^INSERTED$", "added"),
    (r"DIFF DELETION|^DELETED$|^REMOVED KEY$", "deleted"),
    (r"DIFF CHANGED|^CHANGED$", "changed"),
    (r"DIFF MESSAGE|^SEARCH HEADER$|^FILE HEADER$|^HEADER STATEMENT$", "info"),
    (r"ERROR|ILLEGAL|INVALID|UNKNOWN|BAD |_WRONG|NOT CLOSED|EOL OPEN|^STRING EOL|GARBAGE|TOO MANY", "error"),
    (r"^(HEADER|H[1-6]|TITLE|MAJOR|SECTION|SUB ?SECTIONS?|MAIN SECTIONS|SECTION GROUP|SUBSECTION)$", "heading"),
    (r"STRONG|^BOLD$", "strong"),
    (r"^EM[12]|EMPHASIS|^ITALIC$", "emphasis"),
    (r"URL|URI|LINK|EMAIL|COMPACT IRI|HYPERLINK", "link"),
    (r"STRIKE", "strike"),
    (r"^(ULIST|OLIST)$|LIST MARKER|BULLET", "list"),
    (r"^(HRULE|BLOCKQUOTE|PREFACE)$", "muted"),
    (r"^(CODE2?|CODEBLOCK|INLINE CODE|BACKTICKS?)$", "string"),
    (r"HEX ?NUMBER|HEXADECIMAL|BINNUMBER|NUMBER|NUMERIC|DIGIT|^INTEGER|^FLOAT|MONEY|DATE|TIME \{|PAIR \(|TUPLE \(",
     "number"),
    (r"ESCAPE|SPECIAL CHAR|ENTITY|FORMAT IDENTIFIER|PLACEHOLDER|INTERPOLAT|VAR IN (STRING|HEREDOC|BACKTICK|REGEX)",
     "escape"),
    (r"REGEX|REGEXP", "regex"),
    (r"PREPROC|DIRECTIVE|PRAGMA|IFDEF|IF DEFINE|^DEFINE|INCLUDE|^IMPORT$|SHEBANG|COMMENT LINE BANG", "preprocessor"),
    (r"MACRO|DECORATOR|ANNOTATION", "macro"),
    (r"STRING|CHARACTER|^CHAR$|QUOTE|HEREDOC|HERE (Q|STRING|DELIM|CHARACTER)|VERBATIM|CDATA|BACKTICK|TRIPLE|"
     r"LITERAL STRING|RAW|^MULTILINESTRING$|^STRING2$|SIMPLESTRING|DOUBLESTRING", "string"),
    (r"^(OPERATORS?|OPERATOR2|STD OPERATOR|Q OPERATOR|OPERATOR; EITHER SYMBOLIC OR LITERAL|ASSIGNMENT|INFIX|"
     r"INFIXEOL|QUESTION MARK)$", "operator"),
    (r"DELIMITER|PUNCTUATION|BRACES|BRACE|PAREN|OPERATORS \(DELIMITERS\)|DIVISION|SUB BRACE|CONTINUATION", "text"),
    (r"^(LABEL|LABEL TO JUMP|REFERENCE \(TO A LABEL\))", "label"),
    (r"\bTYPE|CLASS NAME|^CLASS$|\bSTRUCT|ENUM DOMAINS|INTERFACE|TYPEDEF|DATA TYPE|STD PACKAGE|MODULE NAME", "type"),
    (r"FUNC|METHOD|CMDLET|BUILT-?IN|BUILIN|CALLABLE|PROCEDURE|^PROC|DEF NAME|SUBROUTINE|CORE API|PLUGIN", "function"),
    (r"PARAM|ARGUMENT|POSITIONAL", "parameter"),
    (r"GLOBAL|ENVIRONMENT VARIABLE|PREDEFINED VARIABLE|SERVER-GLOBAL", "global"),
    (r"INSTANCE|CLASS VAR|PROPERTY|FIELD|MEMBER|^KEY$|ATTRIBUTE|SELF", "field"),
    (r"CONSTANT|PREDEFINED|ENUM|SYMBOL TABLE|^VALUE$|DEFVAL", "enumMember"),
    (r"^(BOOL|NIL|TRUE|FALSE|NULL)$", "keyword"),
    (r"VARIABLE|^VAR$|SCALAR|ARRAY|HASH|COMPLEX VARIABLE", "text"),
    (r"NAMESPACE|MODULE|PACKAGE|IMPORT", "namespace"),
    (r"^TAG|TAGNAME|ELEMENT|^NODE NAME|SELECTOR|PSEUDO", "tag"),
    (r"INSTRUCTION|KEYWORD|KEYWORDS|^KWS|STATEMENT|RESERVED|^WORD$|COMMAND|OPCODE|^INSTR$|DECLARATION|"
     r"MODIFIER|QUALIFIER|DESCRIPTORS|^SPECIAL$", "keyword"),
]
COMPILED = [(re.compile(p), role) for p, role in RULES]

# Names without a generic word to go by, or a lexer using a generic name for something specific.
OVERRIDES = {
    ("rust", "LIFETIME"): "label",
    ("cpp", "USERLITERAL"): "number",
    ("javascript", "TEMPLATE LIT. (CLIENT)"): "string",
    ("javascript", "TEMPLATE LIT. (SERVER)"): "string",
    ("javascript", "SYMBOLS"): "operator",
    ("toml", "TABLE"): "heading",
    ("yaml", "REFERENCE"): "label",
    ("yaml", "DOCUMENT"): "muted",
    ("makefile", "TARGET"): "function",
    ("asm", "REGISTER"): "enumMember",
    ("mmixal", "REGISTER"): "enumMember",
    ("erlang", "ATOM"): "enumMember",
    ("erlang", "RECORD"): "type",
    ("haskell", "CAPITAL"): "type",
    ("haskell", "DATA"): "keyword",
    ("go", "PREDECLARED IDENTIFIERS"): "function",
    ("nim", "HIGHLIGHTED IDENTIFIERS"): "enumMember",
    ("css", "ID"): "type",
    ("css", "MEDIA"): "keyword",
    ("css", "IMPORTANT"): "keyword",
    ("latex", "MATH INLINE"): "escape",
    ("latex", "MATH BLOCK"): "escape",
    ("powershell", "ALIAS"): "function",
    ("mssql", "COL NAME"): "field",
    ("mssql", "COL NAME IN []'S"): "field",
    ("mssql", "SYSTEM TABLE"): "type",
    ("mssql", "SYSTEM STORED PROC"): "function",
    ("registry", "ADDED KEY"): "added",
    ("registry", "VALUE NAME"): "field",
    ("registry", "GUID IN KEY PATH"): "escape",
    ("diff", "POSITION"): "info",
    ("lisp", "SYMBOL"): "enumMember",
    ("scheme", "SYMBOL"): "enumMember",
    ("smalltalk", "SYMBOL"): "enumMember",
    ("cmake", "WHILEDEF"): "keyword",
    ("cmake", "FOREACHDEF"): "keyword",
    ("perl", "DATA SECTION"): "comment",
    ("ruby", "DATA SECTION"): "comment",
    ("html", "SGML DEFAULT"): "text",
    ("ruby", "SYMBOL"): "enumMember",
    ("html", "ATTRIBUTE"): "attribute",
    ("html", "ATTRIBUTE UNKNOWN"): "error",
    ("xml", "ATTRIBUTE"): "attribute",
    ("asp", "ATTRIBUTE"): "attribute",
    ("php", "ATTRIBUTE"): "attribute",
    ("css", "ATTRIBUTE"): "attribute",
    ("xml", "TAG END"): "muted",
    ("xml", "XML START"): "muted",
    ("xml", "XML END"): "muted",
    ("ini", "ASSIGNMENT"): "operator",
    ("props", "KEY"): "field",
}

ANSI_NAMES = {"BLACK": "black", "RED": "red", "GREEN": "green", "YELLOW": "yellow", "BLUE": "blue",
              "MAGENTA": "magenta", "CYAN": "cyan", "WHITE": "white"}
ANSI_STYLE = re.compile(r"^(BOLD )?(DEFAULT|BLACK|RED|GREEN|YELLOW|BLUE|MAGENTA|CYAN|WHITE) ON "
                        r"(DEFAULT|BLACK|RED|GREEN|YELLOW|BLUE|MAGENTA|CYAN|WHITE)$")


def roles() -> dict[str, tuple[Color, int]]:
    p = SHX
    r = {name: (X[name], 0) for name in ("text", "comment", "docTag", "keyword", "type", "function", "parameter",
                                         "field", "enumMember", "namespace", "string", "escape", "number",
                                         "operator", "preprocessor", "macro", "label", "global")}
    r.update({
        "regex": (X["string"], 0),
        "error": (X["error"], 0),
        "added": (p.success, 0),
        "deleted": (p.danger, 0),
        "changed": (p.warning, 0),
        "info": (p.primary, BOLD),
        "heading": (X["type"], BOLD),
        "strong": (X["text"], BOLD),
        "emphasis": (X["text"], ITALIC),
        "link": (p.primary, UNDERLINE),
        "strike": (p.muted, 0),
        "list": (X["macro"], 0),
        "muted": (p.muted, 0),
        "tag": (X["type"], 0),
        "attribute": (X["keyword"], 0),
    })
    return r


def classify(lexer: str, name: str) -> str:
    key = name.upper()
    if (lexer, key) in OVERRIDES:
        return OVERRIDES[(lexer, key)]
    if key.startswith("USER ATTRIBUTES"):
        return "attribute"
    if key.startswith("USER TAGS"):
        return "tag"
    m = re.match(r"^(?:USER )?(?:KEYWORDS?|WORDS?|USER KEYWORDS|KEYWORD SET|USER|PREWORD) ?(\d)$", key)
    if m:
        n = int(m.group(1))
        return "keyword" if n <= 1 else SECONDARY[(n - 2) % len(SECONDARY)]
    hexfile = {"RECSTART": "keyword", "BYTECOUNT": "number", "RECCOUNT": "number", "CHECKSUM": "string",
               "NOADDRESS": "muted", "DATA_EVEN": "field", "DATA_ODD": "text", "DATA_EMPTY": "muted"}
    if lexer in ("ihex", "srec", "tehex") and (key in hexfile or key.endswith("ADDRESS")):
        return hexfile.get(key, "type")
    for pattern, role in COMPILED:
        if pattern.search(key):
            return role
    return "text"


ERRORLIST_ANSI = {"BLACK": "black", "RED": "red", "GREEN": "green", "BROWN": "yellow", "BLUE": "blue",
                  "MAGENTA": "magenta", "CYAN": "cyan", "GRAY": "white", "DARK GRAY": "brightBlack",
                  "BRIGHT RED": "brightRed", "BRIGHT GREEN": "brightGreen", "YELLOW": "brightYellow",
                  "BRIGHT BLUE": "brightBlue", "BRIGHT MAGENTA": "brightMagenta", "BRIGHT CYAN": "brightCyan",
                  "WHITE": "brightWhite"}


def is_ansi(name: str) -> bool:
    key = name.upper()
    return bool(ANSI_STYLE.match(key)) or key.removeprefix("ANSI COLOR ") in ERRORLIST_ANSI and key.startswith("ANSI")


def style_colors(lexer: str, name: str) -> tuple[Color, Color, int]:
    """(foreground, background, fontStyle) of one style."""
    if lexer == "searchResult" and name == "Hit Word":
        return SHX.bg, SHX.warning, BOLD
    if lexer == "searchResult" and name == "Current line background colour":
        return UI.text, UI.line_highlight, 0
    if name.upper().startswith("ANSI COLOR ") and name.upper()[11:] in ERRORLIST_ANSI:
        return ANSI[ERRORLIST_ANSI[name.upper()[11:]]], UI.code, 0
    m = ANSI_STYLE.match(name.upper())
    if m:
        fg = UI.text if m.group(2) == "DEFAULT" else ANSI[ANSI_NAMES[m.group(2)]]
        bg = UI.code if m.group(3) == "DEFAULT" else ANSI[ANSI_NAMES[m.group(3)]]
        return fg, bg, BOLD if m.group(1) else 0
    color, font = roles()[classify(lexer, name)]
    return color, UI.code, font


def globals_() -> dict[str, dict[str, Color | int | str]]:
    p, u = SHX, UI
    tab_tints = (p.warning, p.success, p.primary, p.danger, p.secondary)
    g: dict[str, dict[str, Color | int | str]] = {
        "Default Style": {"fg": u.text, "bg": u.code, "fontName": "Consolas", "fontSize": "10"},
        "Indent guideline style": {"fg": u.indent_guide, "bg": u.code},
        "Brace highlight style": {"fg": p.primary, "bg": u.bracket_match, "fontStyle": BOLD},
        "Bad brace colour": {"fg": p.danger, "bg": u.code},
        "Current line background colour": {"bg": u.line_highlight},
        "Selected text colour": {"fg": u.text, "bg": u.selection},
        "Multi-selected text color": {"bg": u.selection},
        "Caret colour": {"fg": u.cursor},
        "Multi-edit carets color": {"fg": p.secondary},
        "Edge colour": {"fg": p.surface2},
        "Line number margin": {"fg": u.dim, "bg": u.code},
        "Bookmark margin": {"bg": u.code},
        "Change History margin": {"bg": u.code},
        "Change History modified": {"fg": p.primary, "bg": p.primary},
        "Change History revert modified": {"fg": p.warning, "bg": p.warning},
        "Change History revert origin": {"fg": p.teal, "bg": p.teal},
        "Change History saved": {"fg": p.success, "bg": p.success},
        "Fold": {"fg": u.muted, "bg": u.code},
        "Fold active": {"fg": p.primary},
        "Fold margin": {"fg": u.code, "bg": u.code},
        "White space symbol": {"fg": u.whitespace},
        # Indicators: Notepad++ draws them translucent over the text, so solid accents.
        "Smart Highlighting": {"bg": p.primary},
        "Find Mark Style": {"bg": p.warning},
        "Mark Style 1": {"bg": p.primary},
        "Mark Style 2": {"bg": p.secondary},
        "Mark Style 3": {"bg": p.success},
        "Mark Style 4": {"bg": p.warning},
        "Mark Style 5": {"bg": p.highlight},
        "Find matches highlight all": {"bg": p.teal},
        "Tags match highlighting": {"bg": p.secondary},
        "Tags attribute": {"bg": p.warning},
        "Find status: Not found": {"fg": p.danger},
        "Find status: Message": {"fg": p.primary},
        "Find status: Search end reached": {"fg": p.success},
        "Active tab focused indicator": {"fg": p.primary},
        "Active tab unfocused indicator": {"fg": u.muted},
        "Active tab text": {"fg": u.text},
        "Inactive tabs": {"fg": u.muted, "bg": u.panel},
        "URL hovered": {"fg": p.primary},
        "Document map": {"fg": p.primary, "bg": u.code},
        "EOL custom color": {"fg": u.whitespace},
        "Non-printing characters custom color": {"fg": u.whitespace},
        "Global override": {"fg": u.text, "bg": u.code, "fontName": "Consolas"},
    }
    for i, tint in enumerate(tab_tints, 1):
        g[f"Tab color {i}"] = {"bg": tint.mix(p.text, 0.35).mix(Color(255, 255, 255), 0.5)}
        g[f"Tab color dark mode {i}"] = {"bg": tint.mix(u.panel, 0.45)}
    return g


def render(info: BuildInfo) -> bytes:
    model = load_data("notepad-plus-plus")
    root = ET.Element("NotepadPlus", {"modelDate": model["modelDate"]})
    lexers = ET.SubElement(root, "LexerStyles")
    for lexer in model["lexers"]:
        lt = ET.SubElement(lexers, "LexerType", {"name": lexer["name"], "desc": lexer["desc"], "ext": lexer["ext"]})
        for s in lexer["styles"]:
            fg, bg, font = style_colors(lexer["name"], s["name"])
            attrs = {"name": s["name"], "styleID": s["styleID"], "fgColor": _hex(fg), "bgColor": _hex(bg),
                     "fontName": "", "fontStyle": str(font), "fontSize": ""}
            for extra in ("keywordClass", "colorStyle"):
                if extra in s:
                    attrs[extra] = s[extra]
            ET.SubElement(lt, "WordsStyle", attrs)
    widgets = ET.SubElement(root, "GlobalStyles")
    values = globals_()
    for w in model["globals"]:
        v = values[w["name"]]
        attrs = {"name": w["name"], "styleID": w["styleID"]}
        if "fgColor" in w["attributes"] or "fg" in v:
            attrs["fgColor"] = _hex(v.get("fg", UI.text))  # type: ignore[arg-type]
        if "bgColor" in w["attributes"] or "bg" in v:
            attrs["bgColor"] = _hex(v.get("bg", UI.code))  # type: ignore[arg-type]
        if "fontName" in w["attributes"]:
            attrs["fontName"] = str(v.get("fontName", ""))
        if "fontStyle" in w["attributes"]:
            attrs["fontStyle"] = str(v.get("fontStyle", 0))
        if "fontSize" in w["attributes"]:
            attrs["fontSize"] = str(v.get("fontSize", ""))
        ET.SubElement(widgets, "WidgetStyle", attrs)
    ET.indent(root, space="    ")
    comment = "\n".join(f"    {line}" for line in header(info, "Notepad++"))
    body = ET.tostring(root, encoding="unicode")
    text = f'<?xml version="1.0" encoding="UTF-8"?>\n<!--\n{comment}\n-->\n{body}\n'
    return text.encode("utf-8")


def build(info: BuildInfo) -> Files:
    return {FILE: render(info)}


def check(files: Files) -> str:
    model = load_data("notepad-plus-plus")
    root = ET.fromstring(files[FILE])
    errors = []
    theme_lexers = {lt.get("name"): lt for lt in root.find("LexerStyles")}  # type: ignore[union-attr]
    for lexer in model["lexers"]:
        lt = theme_lexers.get(lexer["name"])
        if lt is None:
            errors.append(f"lexer {lexer['name']} missing")
            continue
        ids = [(ws.get("name"), ws.get("styleID")) for ws in lt]
        if ids != [(s["name"], s["styleID"]) for s in lexer["styles"]]:
            errors.append(f"lexer {lexer['name']}: styles differ from the model")
    widget_names = [w.get("name") for w in root.find("GlobalStyles")]  # type: ignore[union-attr]
    if widget_names != [w["name"] for w in model["globals"]]:
        errors.append("global styles differ from the model")
    unused = set(globals_()) - set(widget_names)
    if unused:
        errors.append(f"global styles the model does not have: {sorted(unused)}")
    if errors:
        raise SystemExit("Notepad++:\n  " + "\n  ".join(errors))

    c = Contrast()
    counts: dict[str, int] = {}
    for lexer in model["lexers"]:
        for s in lexer["styles"]:
            role = "ansi" if is_ansi(s["name"]) else classify(lexer["name"], s["name"])
            counts[role] = counts.get(role, 0) + 1
            if role == "ansi":
                continue  # the terminal's own combinations, such as RED on RED
            fg, bg, _ = style_colors(lexer["name"], s["name"])
            label = f"{lexer['name']}/{s['name']}"
            (c.deemphasised if role in ("comment", "muted", "strike") else c.text)(label, fg, bg)
    c.deemphasised("line numbers", UI.dim, UI.code)
    n_styles = sum(len(lx["styles"]) for lx in model["lexers"])
    top = ", ".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda kv: -kv[1])[:6])
    return (f"{len(model['lexers'])} lexers, {n_styles} styles and {len(widget_names)} global styles of the "
            f"{model['modelDate']} model ({top}, ...), " + c.check("Notepad++"))


TARGET = Target(
    id="notepad-plus-plus",
    title="Notepad++",
    artifact="NotepadPlusPlus",
    folder="ShX-NotepadPlusPlus",
    supports="Notepad++ 8.x (styles of the model dated as in data/notepad-plus-plus.json)",
    build=build,
    check=check,
)
