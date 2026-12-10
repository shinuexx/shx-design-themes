"""Eclipse: ShX.epf, preferences to import (File > Import > General > Preferences) on top of the Dark theme.

The preference keys come from the mappings of the Eclipse Color Theme project (data/eclipse.json): text editors,
Java (JDT), C/C++ (CDT), the debug console, Ant, PDE, the WST XML/HTML/CSS/DTD editors and PyDev. Each key
maps to a role, the role to a palette colour. WST stores a whole style per key ("#RRGGBB | null | bold |
italic | strikethrough | underline"), everything else "r,g,b".
"""

from __future__ import annotations

from ..buildinfo import BuildInfo
from ..common import SHX, UI, X, Color, Contrast, header, lines, load_data
from . import Files, Target

FILE = "ShX.epf"
WST = {"org.eclipse.wst.xml.ui", "org.eclipse.wst.html.ui", "org.eclipse.wst.css.ui", "org.eclipse.wst.dtd.ui"}

# Keys the Eclipse Color Theme mappings do not have (newer, or annotation colours of the text editors).
EXTRA = {
    "org.eclipse.ui.editors": {
        "errorIndicationColor": "error", "warningIndicationColor": "warning", "infoIndicationColor": "info",
        "taskIndicationColor": "commentTaskTag", "bookmarkIndicationColor": "info",
        "spellingIndicationColor": "error", "linked.slave.color": "info",
    },
    "org.eclipse.jdt.ui": {"java_keyword_return": "control"},
}
EXTRA_SEMANTIC = {
    "org.eclipse.jdt.ui": {
        "semanticHighlighting.abstractClass": "class", "semanticHighlighting.inheritedField": "field",
        "semanticHighlighting.annotationElementReference": "annotation", "semanticHighlighting.varKeyword": "keyword",
        "semanticHighlighting.restrictedKeywords": "keyword", "semanticHighlighting.record": "class",
    },
    "org.eclipse.cdt.ui": {
        "semanticHighlighting.globalVariable": "global", "semanticHighlighting.macroSubstitution": "macro",
        "semanticHighlighting.label": "label", "semanticHighlighting.overloadedOperator": "method",
    },
}
# Where a mapping's role is not the one the ShX themes use for that element.
OVERRIDE = {
    "org.eclipse.cdt.ui": {"c_type": "class", "pp_directive": "preprocessor", "pp_header": "string",
                           "semanticHighlighting.namespace": "namespace", "semanticHighlighting.macroDefinition": "macro",
                           "semanticHighlighting.enumerator": "constant", "inactiveCodeColor": "excluded"},
    "org.python.pydev": {"PARENS_COLOR": "foreground", "SELF_COLOR": "keyword"},
    "org.eclipse.ant.ui": {"org.eclipse.ant.ui.tagsColor": "tag", "org.eclipse.ant.ui.dtdColor": "tagBorder"},
    "org.eclipse.pde.ui": {"editor.color.tag": "tag", "editor.color.header_attributes": "field",
                           "editor.color.instr": "tagBorder"},
}
WST_ROLES = {
    "tagBorder": "tagBorder", "tagName": "tag", "tagAttributeName": "attribute", "tagAttributeEquals": "operator",
    "tagAttributeValue": "string", "xmlContent": "foreground", "commentBorder": "multiLineComment",
    "commentText": "multiLineComment", "entityReference": "escape", "doctypeName": "keyword",
    "doctypeExternalPubref": "string", "doctypeExtrenalSysref": "string", "doctypeExternalId": "keyword",
    "declBoder": "tagBorder", "declBorder": "tagBorder", "cdataBorder": "tagBorder", "cdataText": "string",
    "piBorder": "tagBorder", "piContent": "foreground",
    # CSS
    "PROPERTY_NAME": "field", "CLASS": "class", "ATTRIBUTE_VALUE": "string", "UNIVERSAL": "operator",
    "COMBINATOR": "operator", "SEMI_COLON": "foreground", "ATTRIBUTE_DELIM": "tagBorder", "SELECTOR": "tag",
    "URI": "string", "ATTRIBUTE_NAME": "attribute", "COLON": "foreground", "ID": "class", "NORMAL": "foreground",
    "STRING": "string", "CURLY_BRACE": "foreground", "PSEUDO": "class", "COMMENT": "multiLineComment",
    "PROPERTY_VALUE": "foreground", "ATMARK_RULE": "keyword", "ATTRIBUTE_OPERATOR": "operator", "MEDIA": "keyword",
    # DTD
    "dtdDefault": "foreground", "dtdKeyword": "keyword", "dtdData": "foreground", "dtdString": "string",
    "dtdSymbol": "operator", "dtdTag": "tagBorder", "dtdTagName": "tag", "dtdComment": "multiLineComment",
}


def roles() -> dict[str, Color]:
    """Theme keys of the Eclipse Color Theme mappings (plus a few of our own) -> colours."""
    p, u = SHX, UI
    r = {
        "foreground": u.text, "background": u.code, "selectionForeground": u.text, "selectionBackground": u.selection,
        "currentLine": u.line_highlight, "lineNumber": u.dim, "printMargin": p.surface2,
        "singleLineComment": X["comment"], "multiLineComment": X["comment"], "commentTaskTag": p.highlight,
        "javadoc": X["comment"], "javadocLink": p.primary, "javadocTag": X["docTag"], "javadocKeyword": X["docTag"],
        "class": X["type"], "interface": X["type"], "enum": X["type"], "typeArgument": X["type"],
        "typeParameter": X["type"], "method": X["function"], "methodDeclaration": X["function"],
        "staticMethod": X["function"], "inheritedMethod": X["function"], "abstractMethod": X["function"],
        "bracket": X["text"], "number": X["number"], "string": X["string"], "operator": X["operator"],
        "keyword": X["keyword"], "control": X["control"], "annotation": X["macro"], "macro": X["macro"],
        "localVariable": X["local"], "localVariableDeclaration": X["local"], "parameterVariable": X["parameter"],
        "field": X["field"], "staticField": X["field"], "staticFinalField": X["enumMember"],
        "constant": X["enumMember"], "deprecatedMember": X["text"], "global": X["global"], "label": X["label"],
        "namespace": X["namespace"], "preprocessor": X["preprocessor"], "excluded": X["excluded"],
        "escape": X["escape"], "tag": X["type"], "attribute": X["keyword"], "tagBorder": p.muted,
        "occurrenceIndication": u.word_highlight, "occurenceIndication": u.word_highlight,
        "writeOccurrenceIndication": p.secondary.alpha(0.22).over(u.code),
        "searchResultIndication": u.find_match, "filteredSearchResultIndication": u.find_highlight,
        "findScope": u.panel, "sourceHoverBackground": u.panel, "deletionIndication": p.danger,
        "debugCurrentInstructionPointer": p.primary.alpha(0.3).over(u.code),
        "debugSecondaryInstructionPointer": p.muted.alpha(0.25).over(u.code),
        "error": p.danger, "warning": p.warning, "info": p.primary,
    }
    return r


def entries() -> list[tuple[str, str, str]]:
    """(plugin, key, role) for every colour preference, in a stable order."""
    data = load_data("eclipse")["plugins"]
    out = []
    for plugin, maps in data.items():
        plain = {**maps["mappings"], **EXTRA.get(plugin, {})}
        semantic = {**maps["semantic"], **EXTRA_SEMANTIC.get(plugin, {})}
        override = OVERRIDE.get(plugin, {})
        for key, role in plain.items():
            if plugin in WST:
                role = WST_ROLES[key]
            out.append((plugin, key, override.get(key, role)))
        for key, role in semantic.items():
            out.append((plugin, f"{key}.color", override.get(key, role)))
    return out


def rgb(c: Color) -> str:
    c = c if c.a == 255 else c.over(UI.code)
    return f"{c.r},{c.g},{c.b}"


def render(info: BuildInfo) -> str:
    r = roles()
    out = [f"#{line}" for line in header(info, "Eclipse")]
    out += ["#Import with File > Import > General > Preferences, after switching to the Dark theme.",
            "file_export_version=3.0"]
    for plugin, key, role in entries():
        color = r[role]
        prefix = f"/instance/{plugin}/"
        if plugin in WST:
            out.append(f"{prefix}{key}=#{color.r:02X}{color.g:02X}{color.b:02X} | null | false | false | false | false")
            continue
        out.append(f"{prefix}{key}={rgb(color)}")
        if key.startswith("semanticHighlighting.") and key.endswith(".color"):
            base = key.removesuffix(".color")
            out.append(f"{prefix}{base}.enabled=true")
            if base.endswith("deprecatedMember"):
                out.append(f"{prefix}{base}.strikethrough=true")
        if key.startswith("AbstractTextEditor.Color."):
            out.append(f"{prefix}{key}.SystemDefault=false")
    return lines(out)


def build(info: BuildInfo) -> Files:
    # .epf is a Java properties file: ISO-8859-1, here plain ASCII
    return {FILE: render(info).encode("ascii")}


def check(files: Files) -> str:
    text = files[FILE].decode("ascii")
    errors = []
    keys = [line.split("=", 1)[0] for line in text.splitlines() if line and not line.startswith("#")]
    dupes = sorted({k for k in keys if keys.count(k) > 1})
    if dupes:
        errors.append(f"keys set twice: {dupes}")
    if "file_export_version=3.0" not in text:
        errors.append("missing file_export_version=3.0")
    r = roles()
    unknown_roles = sorted({role for _, _, role in entries() if role not in r})
    if unknown_roles:
        errors.append(f"roles without a colour: {unknown_roles}")
    if errors:
        raise SystemExit("Eclipse:\n  " + "\n  ".join(errors))
    c = Contrast()
    backgrounds = {"background", "currentLine", "selectionBackground", "sourceHoverBackground", "findScope",
                   "occurrenceIndication", "occurenceIndication", "writeOccurrenceIndication", "searchResultIndication",
                   "filteredSearchResultIndication", "debugCurrentInstructionPointer", "debugSecondaryInstructionPointer",
                   "printMargin", "deletionIndication", "error", "warning", "info", "commentTaskTag"}
    for plugin, key, role in entries():
        if role in backgrounds:
            continue
        label = f"{plugin}/{key}"
        if role in ("singleLineComment", "multiLineComment", "javadoc", "lineNumber", "tagBorder", "excluded"):
            c.deemphasised(label, r[role], UI.code)
        else:
            c.text(label, r[role], UI.code)
    c.text("selected text", r["selectionForeground"], r["selectionBackground"])
    c.text("task tags", r["commentTaskTag"], UI.code)
    plugins = len({p for p, _, _ in entries()})
    return f"{len(keys) - 1} preferences of {plugins} plug-ins, " + c.check("Eclipse")


TARGET = Target(
    id="eclipse",
    title="Eclipse",
    artifact="Eclipse",
    folder="ShX-Eclipse",
    supports="Eclipse IDE 2023-06+ with the Dark theme (JDT, CDT, WST, PDE, Ant, PyDev editors)",
    build=build,
    check=check,
)
