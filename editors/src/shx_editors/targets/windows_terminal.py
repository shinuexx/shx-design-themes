"""Windows Terminal: a JSON fragment with the ShX colour scheme, and the ShX window theme to paste into settings.

Fragments can add colour schemes but not themes (learn.microsoft.com/windows/terminal/json-fragment-extensions),
so the theme (tab row, tabs, window frame) is a separate snippet for settings.json.
"""

from __future__ import annotations

import json

from ..buildinfo import BuildInfo
from ..common import ANSI, SHX, UI, Color, Contrast, hex6, load_data
from . import Files, Target

NAME = "ShX"
FRAGMENT = "Fragments/ShX/shx.json"
SNIPPET = "settings-theme.json"

# Windows Terminal calls ANSI magenta "purple".
SCHEME_NAMES = {"magenta": "purple", "brightMagenta": "brightPurple"}


def scheme() -> dict:
    out = {
        "name": NAME,
        "background": hex6(UI.code),
        "foreground": hex6(UI.text),
        "cursorColor": hex6(UI.cursor),
        # Drawn translucent over the text by the terminal itself, so an opaque accent.
        "selectionBackground": hex6(SHX.primary),
    }
    for name, color in ANSI.items():
        out[SCHEME_NAMES.get(name, name)] = hex6(color)
    return out


def theme() -> dict:
    return {
        "name": NAME,
        "tab": {
            # The active tab merges into the terminal below it, like the editor tab in the VS Code theme.
            "background": "terminalBackground",
            "unfocusedBackground": hex6(UI.chrome),
            "showCloseButton": "hover",
            "iconStyle": "default",
        },
        "tabRow": {"background": hex6(UI.chrome), "unfocusedBackground": hex6(UI.chrome)},
        "window": {
            "applicationTheme": "dark",
            "useMica": False,
            # The neon hairline around the active window, as in the VS Code theme. Frame colours need Windows 11
            # and, per Microsoft's docs, Windows Terminal Preview; the stable release ignores them.
            "frame": hex6(SHX.primary),
            "unfocusedFrame": hex6(UI.border),
        },
    }


def build(info: BuildInfo) -> Files:
    fragment = {"schemes": [scheme()]}
    snippet = {
        "theme": NAME,
        "themes": [theme()],
        "profiles": {"defaults": {"colorScheme": NAME}},
    }

    def dump(data: dict) -> bytes:
        return (json.dumps(data, indent=4) + "\n").encode("utf-8")

    return {FRAGMENT: dump(fragment), SNIPPET: dump(snippet)}


def check(files: Files) -> str:
    known = load_data("windows-terminal")
    fragment = json.loads(files[FRAGMENT])
    snippet = json.loads(files[SNIPPET])
    s = fragment["schemes"][0]
    # A fragment's scheme must name itself and define every colour of the table (black ... brightWhite).
    unknown = set(s) - set(known["scheme"])
    missing = set(known["scheme"]) - set(s)
    if unknown or missing:
        raise SystemExit(f"Windows Terminal scheme: unknown keys {sorted(unknown)}, missing {sorted(missing)}")
    t = snippet["themes"][0]
    for part, keys in (("", known["theme"]), ("tab", known["tab"]), ("tabRow", known["tabRow"]),
                       ("window", known["window"])):
        obj = t[part] if part else t
        bad = set(obj) - set(keys)
        if bad:
            raise SystemExit(f"Windows Terminal theme {part or 'root'}: unknown keys {sorted(bad)}")
    if snippet["theme"] != t["name"] or snippet["profiles"]["defaults"]["colorScheme"] != s["name"]:
        raise SystemExit("Windows Terminal: the snippet must select the ShX theme and scheme")

    c = Contrast()
    c.text("foreground", UI.text, UI.code)
    for name in ("red", "green", "yellow", "blue", "purple", "cyan", "white", "brightRed", "brightGreen",
                 "brightYellow", "brightBlue", "brightPurple", "brightCyan", "brightWhite"):
        c.text(name, Color.hex(s[name]), UI.code)
    c.deemphasised("brightBlack", Color.hex(s["brightBlack"]), UI.code)
    return f"{len(s) - 1} scheme colours, theme keys known to Windows Terminal, " + c.check("Windows Terminal")


TARGET = Target(
    id="windows-terminal",
    title="Windows Terminal",
    artifact="WindowsTerminal",
    folder="ShX-WindowsTerminal",
    supports="Windows Terminal 1.16+ (themes); colour scheme in any version with fragments",
    build=build,
    check=check,
)
