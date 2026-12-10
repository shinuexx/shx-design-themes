#!/usr/bin/env python3
"""Regenerates data/*.json: the identifiers the editor themes are checked against, extracted from the
editors' own sources (key names, group names, style names; no colours or other content is copied).

    python3 scripts/update_data.py --zed ~/src/zed --neovim ~/src/neovim --notepad-plus-plus ~/src/npp \
        --qt-creator ~/src/qt-creator --windows-terminal ~/src/terminal --eclipse-color-theme ~/src/ect

Each option is a git checkout (a sparse one is enough, see the paths below); only the targets given are
updated. data/sublime-text.json is maintained by hand from the Sublime Text documentation (closed source).
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def source(checkout: Path, paths: list[str]) -> dict:
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=checkout, capture_output=True, text=True, check=True).stdout.strip()

    url = git("remote", "get-url", "origin").removesuffix(".git")
    return {"repo": url, "commit": git("rev-parse", "HEAD"), "date": git("log", "-1", "--format=%cs"), "paths": paths}


def write(name: str, data: dict) -> None:
    path = DATA / f"{name}.json"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {path}")


def rust_struct_keys(text: str, struct: str) -> tuple[list[str], list[str]]:
    """Serialized field names of a serde struct (the rename if there is one, else the field name), and the
    deprecated ones among them."""
    match = re.search(rf"pub struct {struct} \{{(.*?)\n\}}", text, re.S)
    if not match:
        raise SystemExit(f"struct {struct} not found")
    keys, deprecated, rename, flagged = [], [], None, False
    for line in match.group(1).splitlines():
        line = line.strip()
        r = re.search(r'rename = "([^"]+)"', line)
        if r:
            rename = r.group(1)
        if line.startswith("#[deprecated") or (line.startswith("///") and "deprecated" in line.lower()):
            flagged = True
        f = re.match(r"pub (\w+):", line)
        if f:
            key = rename or f.group(1)
            keys.append(key)
            if flagged or f.group(1).startswith("deprecated_"):
                deprecated.append(key)
            rename, flagged = None, False
    return keys, deprecated


def zed(root: Path) -> None:
    theme_rs = "crates/settings_content/src/theme.rs"
    text = (root / theme_rs).read_text(encoding="utf-8")
    one = json.loads((root / "assets/themes/one/one.json").read_text(encoding="utf-8"))
    grammars = sorted(root.glob("crates/grammars/src/*/highlights.scm"))
    captures = set()
    for g in grammars:
        query = re.sub(r'"(?:[^"\\]|\\.)*"|;[^\n]*', "", g.read_text(encoding="utf-8"))  # strings, comments
        captures |= set(re.findall(r"@([a-z][a-z_.0-9]*)", query))
    colors, deprecated = rust_struct_keys(text, "ThemeColorsContent")
    status, deprecated_status = rust_struct_keys(text, "StatusColorsContent")
    write("zed", {
        "source": source(root, [theme_rs, "assets/themes/one/one.json", "crates/grammars/src/*/highlights.scm"]),
        "schema": one["$schema"],
        "style": ["background.appearance", "accents", "players", "syntax"],
        "colors": colors,
        "status": status,
        "deprecated": deprecated + deprecated_status,
        # Syntax names of Zed's own One theme, and the captures of the grammars built into Zed.
        "syntax": list(one["themes"][0]["style"]["syntax"]),
        "captures": sorted(captures),
    })


def neovim(root: Path) -> None:
    path = "src/nvim/highlight_group.c"
    text = (root / path).read_text(encoding="utf-8")

    def groups(array: str) -> list[str]:
        body = re.search(rf"static const char \*{array}\[\] = \{{(.*?)\n\}};", text, re.S)
        if not body:
            raise SystemExit(f"{array} not found")
        out = []
        for literal in re.findall(r'"([^"]*)"', body.group(1)):
            words = literal.split()
            if words and words[0] == "default":
                words = words[1:]
            if words and words[0] != "link" and not words[0].startswith(("=", "-")):
                out.append(words[0])
        return list(dict.fromkeys(out))

    write("neovim", {
        "source": source(root, [path]),
        # Groups Neovim's default colour scheme colours for a dark background (highlight_init_dark):
        # a theme that leaves one of them out shows Neovim's default colour there.
        "dark": groups("highlight_init_dark"),
    })


def notepad_plus_plus(root: Path) -> None:
    path = "PowerEditor/src/stylers.model.xml"
    tree = ET.parse(root / path)
    model = tree.getroot()
    lexers = []
    for lexer in model.find("LexerStyles"):
        styles = []
        for s in lexer:
            entry = {"name": s.get("name"), "styleID": s.get("styleID")}
            for attr in ("keywordClass", "colorStyle"):
                if s.get(attr) is not None:
                    entry[attr] = s.get(attr)
            styles.append(entry)
        lexers.append({"name": lexer.get("name"), "desc": lexer.get("desc"), "ext": lexer.get("ext"), "styles": styles})
    widgets = []
    for w in model.find("GlobalStyles"):
        widgets.append({"name": w.get("name"), "styleID": w.get("styleID"),
                        "attributes": [a for a in ("fgColor", "bgColor", "fontName", "fontStyle", "fontSize")
                                       if w.get(a) is not None]})
    write("notepad-plus-plus", {
        "source": source(root, [path]),
        "modelDate": model.get("modelDate"),
        "lexers": lexers,
        "globals": widgets,
    })


def qt_creator(root: Path) -> None:
    theme_h = "src/libs/utils/theme/theme.h"
    constants = "src/plugins/texteditor/texteditorconstants.cpp"
    header = (root / theme_h).read_text(encoding="utf-8")

    def enum(name: str) -> list[str]:
        body = re.search(rf"enum {name} \{{(.*?)\}};", header, re.S)
        if not body:
            raise SystemExit(f"enum {name} not found")
        body_text = re.sub(r"/\*.*?\*/|//[^\n]*", "", body.group(1), flags=re.S)
        return [m.split("=")[0].strip() for m in body_text.split(",") if m.strip()]

    styles_text = (root / constants).read_text(encoding="utf-8")
    name_for_style = re.search(r"const char \*nameForStyle\(TextStyle style\)\s*\{(.*?)\n\}", styles_text, re.S)
    if not name_for_style:
        raise SystemExit("nameForStyle not found")
    sentinels = {"LastStyleSentinel", "Unknown Style"}
    styles = [s for s in re.findall(r'return "([^"]+)";', name_for_style.group(1)) if s not in sentinels]
    write("qt-creator", {
        "source": source(root, [theme_h, constants]),
        "colors": enum("Color"),
        "flags": enum("Flag"),
        "styles": list(dict.fromkeys(styles)),
    })


def windows_terminal(root: Path) -> None:
    path = "doc/cascadia/profiles.schema.json"
    schema = json.loads((root / path).read_text(encoding="utf-8"))
    defs = schema["$defs"]
    scheme = defs["SchemeList"]["items"] if "items" in defs["SchemeList"] else defs["SchemeList"]
    write("windows-terminal", {
        "source": source(root, [path]),
        "scheme": list(scheme["properties"]),
        "theme": list(defs["Theme"]["properties"]),
        "tab": list(defs["TabTheme"]["properties"]),
        "tabRow": list(defs["TabRowTheme"]["properties"]),
        "window": list(defs["WindowTheme"]["properties"]),
    })


ECLIPSE_PLUGINS = ["org.eclipse.ui.editors", "org.eclipse.jdt.ui", "org.eclipse.cdt.ui", "org.eclipse.debug.ui",
                   "org.eclipse.ant.ui", "org.eclipse.pde.ui", "org.eclipse.wst.xml.ui", "org.eclipse.wst.html.ui",
                   "org.eclipse.wst.css.ui", "org.eclipse.wst.dtd.ui", "org.python.pydev"]


def eclipse(root: Path) -> None:
    folder = "com.github.eclipsecolortheme/mappings"
    plugins = {}
    for plugin in ECLIPSE_PLUGINS:
        tree = ET.parse(root / folder / f"{plugin}.xml").getroot()
        plain = {m.get("pluginKey"): m.get("themeKey") for m in tree.iter("mapping")}
        semantic = {m.get("pluginKey"): m.get("themeKey") for m in tree.iter("semanticHighlightingMapping")}
        plugins[plugin] = {"mappings": plain, "semantic": semantic}
    write("eclipse", {
        "source": source(root, [f"{folder}/{p}.xml" for p in ECLIPSE_PLUGINS]),
        "plugins": plugins,
    })


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for option in ("zed", "neovim", "notepad-plus-plus", "qt-creator", "windows-terminal", "eclipse-color-theme"):
        parser.add_argument(f"--{option}", type=Path, metavar="CHECKOUT")
    args = parser.parse_args()
    jobs = {"zed": zed, "neovim": neovim, "notepad_plus_plus": notepad_plus_plus, "qt_creator": qt_creator,
            "windows_terminal": windows_terminal, "eclipse_color_theme": eclipse}
    done = 0
    for option, job in jobs.items():
        checkout = getattr(args, option)
        if checkout:
            job(checkout.expanduser().resolve())
            done += 1
    if not done:
        parser.error("give at least one checkout")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
