#!/usr/bin/env python3
"""Builds the ShX colour theme for Visual Studio 2026.

    python build.py                          # snapshot: dist/ShX-Theme-<version>.vsix
    python build.py --release-version 1.0.0  # release build

Only the Python 3.10+ standard library is needed; no Visual Studio SDK, no Windows.

Steps: BuildInfo -> theme model (src/shx_theme) -> build/ShX.vstheme -> build/ShX.pkgdef
-> self-check (decode the pkgdef, token coverage, contrast) -> build/preview.html -> VSIX.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from shx_theme import buildinfo, colorcompiler, preview  # noqa: E402
from shx_theme.palette import CONTRAST, GOLDEN_FILE, PALETTE_FILE, RESOLVED, SHX, Color  # noqa: E402
from shx_theme.theme import (LANGUAGE_SERVICE, MEF, SHELL, SHELL_INTERNAL, TEXT_MANAGER,  # noqa: E402
                             build_theme)
from shx_theme.tokens import SHELL_INTERNAL_TOKENS, SHELL_TOKENS  # noqa: E402
from shx_theme.vsix import VsixSpec, build_vsix  # noqa: E402
from shx_theme.vstheme import Theme, normalize_guid, to_xml  # noqa: E402

log = logging.getLogger("shx-theme")

BUILD = ROOT / "build"
DIST = ROOT / "dist"
ICON = ROOT / "assets" / "icon.png"
LICENSE = next((p for p in (ROOT / "LICENSE", ROOT.parent / "LICENSE") if p.exists()), None)


def read_properties(path: Path) -> dict[str, str]:
    props: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            key, _, value = line.partition("=")
            props[key.strip()] = value.strip()
    return props


def source_files() -> list[Path]:
    """Files hashed into SOURCE_HASH: every input of the VSIX build, i.e. the build script and
    project properties, the shared palette, the theme sources and assets, and the licence packaged
    as LICENSE.txt. The README and CHANGELOG are not packaged, so they are not inputs."""
    files = [ROOT / "build.py", ROOT / "project.properties", PALETTE_FILE]
    if LICENSE:
        files.append(LICENSE)
    for folder in ("src", "assets"):
        files += [p for p in (ROOT / folder).rglob("*")
                  if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"]
    return files


def write_build_info(info: buildinfo.BuildInfo) -> object:
    """Generates build/generated/build_info.py (+ .json) and imports it."""
    generated = BUILD / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    module_path = generated / "build_info.py"
    module_path.write_text(buildinfo.render_module(info), encoding="utf-8")
    (generated / "build_info.json").write_text(info.to_json(), encoding="utf-8")
    spec = importlib.util.spec_from_file_location("build_info", module_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# Contrast thresholds (palette/shx.json, "contrast"). Text and syntax colours meet WCAG AA for normal-size
# text (4.5:1). Comments are a deliberate stylistic exception: they are de-emphasised and only need 3:1,
# which is below WCAG AA.
TEXT_MIN_CONTRAST = CONTRAST["text"]
COMMENT_MIN_CONTRAST = CONTRAST["deemphasised"]

# Text/background pairs that must stay readable, with their minimum contrast ratio.
CONTRAST_RULES = [
    ("text on page", (SHELL, "TextFillPrimary"), (SHELL_INTERNAL, "EnvironmentBackground"), 7.0),
    ("text on panel", (SHELL, "TextFillPrimary"), (SHELL, "SurfaceBackgroundFillDefault"), 7.0),
    ("secondary text on panel", (SHELL, "TextFillSecondary"), (SHELL, "SurfaceBackgroundFillDefault"), 4.5),
    ("text on accent", (SHELL, "TextOnAccentFillPrimary"), (SHELL, "AccentFillDefault"), 4.5),
    ("accent text on page", (SHELL, "AccentTextFillPrimary"), (SHELL_INTERNAL, "EnvironmentBackground"), 4.5),
    ("status bar text", (SHELL_INTERNAL, "StatusBarTextFillRest"), (SHELL_INTERNAL, "EnvironmentBackground"), 4.5),
    ("status bar building", (SHELL_INTERNAL, "StatusBarTextFillBuilding"), (SHELL_INTERNAL, "StatusBarBackgroundFillBuilding"), 4.5),
    ("status bar debugging", (SHELL_INTERNAL, "StatusBarTextFillDebugging"), (SHELL_INTERNAL, "StatusBarBackgroundFillDebugging"), 4.5),
    ("status bar loading", (SHELL_INTERNAL, "StatusBarTextFillSolutionLoading"), (SHELL_INTERNAL, "StatusBarBackgroundFillSolutionLoading"), 4.5),
    ("close glyph", (SHELL_INTERNAL, "CaptionControlCloseTextFillPrimary"), (SHELL_INTERNAL, "CaptionControlCloseFillPrimary"), 4.5),
]
CODE_FOREGROUNDS = [
    (LANGUAGE_SERVICE, "Keyword"), (LANGUAGE_SERVICE, "String"), (LANGUAGE_SERVICE, "Number"),
    (LANGUAGE_SERVICE, "Preprocessor Keyword"), (MEF, "CppTypeSemanticTokenFormat"),
    (MEF, "CppFunctionSemanticTokenFormat"), (MEF, "CppParameterSemanticTokenFormat"),
    (MEF, "CppMemberFieldSemanticTokenFormat"), (MEF, "CppEnumSemanticTokenFormat"),
    (MEF, "CppNamespaceSemanticTokenFormat"), (MEF, "CppLocalVariableSemanticTokenFormat"),
    (MEF, "CppGlobalVariableSemanticTokenFormat"), (LANGUAGE_SERVICE, "Operator"), (TEXT_MANAGER, "Plain Text"),
]


def self_check(theme: Theme, pkgdef: str) -> None:
    """Reads the compiled pkgdef back and compares it with the model; checks coverage and contrast."""
    golden = json.loads(GOLDEN_FILE.read_text(encoding="utf-8"))
    assert RESOLVED.as_json() == golden, (
        f"{PALETTE_FILE.name} evaluates differently from {GOLDEN_FILE.name}: "
        "run python3 palette/resolve.py after changing the palette")
    sections = colorcompiler.decode_pkgdef(pkgdef)
    root = f"$RootKey$\\Themes\\{normalize_guid(theme.guid)}"
    registration = sections.get(root, {})
    assert registration.get("Name") == f'"{theme.name}"', "theme registration missing"
    assert registration.get("FallbackId") == f'"{normalize_guid(theme.fallback_id)}"', "FallbackId missing"

    decoded_total = 0
    for category in theme.categories:
        data = sections[f"{root}\\{category.name}"]["Data"]
        guid, colors = colorcompiler.decode_blob(bytes.fromhex(data[len("hex:"):].replace(",", "")))
        assert normalize_guid(str(guid)) == category.guid, f"{category.name}: wrong category GUID"
        by_name = {c.name: c for c in colors}
        assert list(by_name) == list(category.entries), f"{category.name}: entries differ"
        for entry in category.entries.values():
            got = by_name[entry.name]
            for side, want in (("background", entry.background), ("foreground", entry.foreground)):
                kind = getattr(got, f"{side}_type")
                value = getattr(got, side)
                if isinstance(want, Color):
                    assert kind == colorcompiler.CT_RAW and colorcompiler.DecodedColor.argb(value) == want.argb, \
                        f"{category.name}/{entry.name} {side}"
                elif want is None:
                    assert kind == colorcompiler.CT_INVALID, f"{category.name}/{entry.name} {side}"
                else:
                    assert kind == colorcompiler.CT_AUTOMATIC, f"{category.name}/{entry.name} {side}"
        decoded_total += len(colors)

    for guid, expected, label in ((SHELL, SHELL_TOKENS, "Shell"), (SHELL_INTERNAL, SHELL_INTERNAL_TOKENS, "ShellInternal")):
        actual = set(next(c for c in theme.categories if c.guid == guid).entries)
        missing, unknown = expected - actual, actual - expected
        assert not missing and not unknown, f"{label}: missing {sorted(missing)}, unknown {sorted(unknown)}"

    index = {(c.guid, e.name): e for c in theme.categories for e in c.entries.values()}
    page = index[(SHELL_INTERNAL, "EnvironmentBackground")].background
    code_bg = index[(TEXT_MANAGER, "Plain Text")].background
    failures: list[str] = []

    def solid(color: Color, base: Color) -> Color:
        return color.over(base) if color.a < 255 else color

    for label, fg_key, bg_key, minimum in CONTRAST_RULES:
        bg = solid(index[bg_key].background, page)
        ratio = solid(index[fg_key].background, bg).contrast(bg)
        log.debug("contrast %-26s %5.2f", label, ratio)
        if ratio < minimum:
            failures.append(f"{label}: {ratio:.2f} < {minimum}")
    for key in CODE_FOREGROUNDS:
        ratio = index[key].foreground.contrast(code_bg)
        log.debug("contrast %-26s %5.2f", key[1], ratio)
        if ratio < TEXT_MIN_CONTRAST:
            failures.append(f"code {key[1]}: {ratio:.2f} < {TEXT_MIN_CONTRAST}")
    comment = index[(LANGUAGE_SERVICE, "Comment")].foreground.contrast(code_bg)
    if comment < COMMENT_MIN_CONTRAST:
        failures.append(f"code Comment: {comment:.2f} < {COMMENT_MIN_CONTRAST} (deliberate exception, below WCAG AA)")
    if failures:
        raise SystemExit("Contrast check failed:\n  " + "\n  ".join(failures))
    log.info("Self-check passed: %d categories, %d colours, all 122 Fluent tokens, contrast OK "
             "(text and syntax >= %.1f:1, WCAG AA; comments >= %.0f:1 by design, below AA)",
             len(theme.categories), decoded_total, TEXT_MIN_CONTRAST, COMMENT_MIN_CONTRAST)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--release-version", help="build a release with this X.Y.Z instead of the snapshot version")
    parser.add_argument("-v", "--verbose", action="store_true", help="print the contrast table")
    args = parser.parse_args()
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO, format="%(message)s")

    props = read_properties(ROOT / "project.properties")
    base_version = args.release_version or props["version"]
    repo_url = props.get("repoUrl") or f"https://github.com/shinuexx/{ROOT.name}"
    info = buildinfo.create(props["name"], base_version, props["vsTarget"], repo_url,
                            buildinfo.collect(ROOT, source_files()))
    build_info = write_build_info(info)
    log.info(build_info.summary())

    theme = build_theme(SHX, props["themeName"], props["themeGuid"])
    theme_name = props["themeName"]
    xml = to_xml(theme, header_comment=f"Generated by build.py from src/shx_theme. {info.summary()}. Do not edit.")
    (BUILD / f"{theme_name}.vstheme").write_text(xml, encoding="utf-8")
    pkgdef = colorcompiler.compile_pkgdef(xml)
    # Microsoft's compiler writes UTF-8 with a BOM and CRLF line endings; do the same.
    (BUILD / f"{theme_name}.pkgdef").write_bytes(b"\xef\xbb\xbf" + pkgdef.encode("utf-8"))
    self_check(theme, pkgdef)

    (BUILD / "preview.html").write_text(preview.render(theme, info.summary()), encoding="utf-8")

    description = ("ShX Design System for Visual Studio 2026: navy shell, terminal-black editor, neon accents. "
                   f"Build: {info.summary()}")
    spec = VsixSpec(
        extension_id=props["extensionId"],
        version=info.vsix_version,
        publisher=props["publisher"],
        display_name=props["name"],
        description=description,
        tags="theme, color theme, dark, neon, ShX",
        vs_target=props["vsTarget"],
        more_info=repo_url,
        pkgdef_name=f"{theme_name}.pkgdef",
        icon_name=ICON.name if ICON.exists() else None,
        preview_name=None,
        license_name="LICENSE.txt" if LICENSE else None,
    )
    payload = {
        f"{theme_name}.pkgdef": (BUILD / f"{theme_name}.pkgdef").read_bytes(),
        "buildinfo.json": info.to_json().encode("utf-8"),
    }
    if ICON.exists():
        payload[f"Resources/{ICON.name}"] = ICON.read_bytes()
    if LICENSE:
        # LF like SOURCE_HASH reads it, so a checkout with core.autocrlf packages the same bytes.
        payload["LICENSE.txt"] = buildinfo.lf(LICENSE.read_bytes())
    stamp = (2026, 1, 1, 0, 0, 0)
    if info.commit_time:
        stamp = tuple(int(x) for x in info.commit_time[:19].replace("T", "-").replace(":", "-").split("-"))
    artifact = props.get("artifactName") or props["name"].replace(" ", "-")
    vsix_path = DIST / f"{artifact}-{base_version}.vsix"
    build_vsix(spec, payload, vsix_path, stamp)

    log.info("Theme   %s (%d colours)", BUILD / f"{theme_name}.vstheme", theme.entry_count())
    log.info("Preview %s", BUILD / "preview.html")
    log.info("VSIX    %s (manifest version %s)", vsix_path, info.vsix_version)
    return 0


if __name__ == "__main__":
    sys.exit(main())
