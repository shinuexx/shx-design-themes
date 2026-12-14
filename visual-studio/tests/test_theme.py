"""Run with: python -m unittest discover -s tests"""

from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from shx_theme import buildinfo, colorcompiler  # noqa: E402
import json  # noqa: E402

from shx_theme.palette import ANSI_NAMES, GOLDEN_FILE, RESOLVED, SHX, Color, resolve  # noqa: E402
from shx_theme.theme import SHELL, SHELL_INTERNAL, build_theme  # noqa: E402
from shx_theme.tokens import SHELL_INTERNAL_TOKENS, SHELL_TOKENS  # noqa: E402
from shx_theme.vsix import VsixSpec, build_vsix  # noqa: E402
from shx_theme.vstheme import to_xml  # noqa: E402

THEME_GUID = "{cf8da76a-4e57-4c63-a7c9-5ff7a5e2eb03}"


class ColorCompilerTest(unittest.TestCase):
    def test_single_colour_matches_hand_computed_bytes(self) -> None:
        xml = """<Themes><Theme Name="T" GUID="{11111111-2222-3333-4444-555555555555}"
                   FallbackId="{1ded0138-47ce-435e-84ef-9ec1f439b749}">
                 <Category Name="Shell" GUID="{73708ded-2d56-4aad-b8eb-73b20d3f4bff}">
                   <Color Name="AccentFillDefault"><Background Type="CT_RAW" Source="FF38BDF8"/></Color>
                 </Category></Theme></Themes>"""
        expected = bytes.fromhex(
            "3b000000"                          # total length 59
            "0b000000"                          # version 11
            "01000000"                          # one category
            "ed8d7073562dad4ab8eb73b20d3f4bff"  # Guid.ToByteArray() of {73708ded-...}
            "01000000"                          # one colour
            "11000000" + "AccentFillDefault".encode().hex() +
            "01" "38bdf8ff"                     # CT_RAW, stored as R G B A
            "00"                                # no foreground
        )
        pkgdef = colorcompiler.compile_pkgdef(xml)
        sections = colorcompiler.decode_pkgdef(pkgdef)
        root = "$RootKey$\\Themes\\{11111111-2222-3333-4444-555555555555}"
        self.assertEqual(sections[root], {"@": '"T"', "Name": '"T"',
                                          "FallbackId": '"{1ded0138-47ce-435e-84ef-9ec1f439b749}"'})
        data = sections[root + "\\Shell"]["Data"]
        self.assertEqual(bytes.fromhex(data[4:].replace(",", "")), expected)

    def test_automatic_colour_keeps_its_value(self) -> None:
        xml = """<Themes><Theme Name="T" GUID="{11111111-2222-3333-4444-555555555555}">
                 <Category Name="X" GUID="{58e96763-1d3b-4e05-b6ba-ff7115fd0b7b}">
                   <Color Name="Selected Text"><Background Type="CT_RAW" Source="4D38BDF8"/>
                     <Foreground Type="CT_AUTOMATIC" Source="00000000"/></Color>
                 </Category></Theme></Themes>"""
        sections = colorcompiler.decode_pkgdef(colorcompiler.compile_pkgdef(xml))
        data = next(v["Data"] for k, v in sections.items() if k.endswith("\\X"))
        _, colors = colorcompiler.decode_blob(bytes.fromhex(data[4:].replace(",", "")))
        self.assertEqual(colorcompiler.DecodedColor.argb(colors[0].background), "4D38BDF8")
        self.assertEqual((colors[0].foreground_type, colors[0].foreground), (colorcompiler.CT_AUTOMATIC, 0))

    def test_pkgdef_uses_crlf_and_blank_line_between_sections(self) -> None:
        theme = build_theme(SHX, "ShX", THEME_GUID)
        pkgdef = colorcompiler.compile_pkgdef(to_xml(theme))
        self.assertNotIn("\n", pkgdef.replace("\r\n", ""))
        self.assertIn('"FallbackId"="{1ded0138-47ce-435e-84ef-9ec1f439b749}"\r\n\r\n[', pkgdef)


class ThemeTest(unittest.TestCase):
    def test_sets_exactly_the_fluent_tokens(self) -> None:
        theme = build_theme(SHX, "ShX", THEME_GUID)
        by_guid = {c.guid: set(c.entries) for c in theme.categories}
        self.assertEqual(by_guid[SHELL], SHELL_TOKENS)
        self.assertEqual(by_guid[SHELL_INTERNAL], SHELL_INTERNAL_TOKENS)

    def test_brand_colours_are_used(self) -> None:
        theme = build_theme(SHX, "ShX", THEME_GUID)
        shell = next(c for c in theme.categories if c.guid == SHELL).entries
        internal = next(c for c in theme.categories if c.guid == SHELL_INTERNAL).entries
        self.assertEqual(shell["AccentFillDefault"].background, Color.hex("#38BDF8"))
        self.assertEqual(internal["EnvironmentBackground"].background, Color.hex("#0B1020"))
        self.assertEqual(shell["TextOnAccentFillPrimary"].background, Color.hex("#0B1020"))


class PaletteTest(unittest.TestCase):
    def test_matches_the_shared_golden_file(self) -> None:
        """palette/shx.json must evaluate here exactly as in the VS Code and JetBrains builds."""
        self.assertEqual(RESOLVED.as_json(), json.loads(GOLDEN_FILE.read_text(encoding="utf-8")))

    def test_rounds_half_up_like_javascript_and_kotlin(self) -> None:
        self.assertEqual(Color.hex("#000000").alpha(0.3).a, 77)      # 76.5 -> 77, not banker's 76
        self.assertEqual(Color.hex("#A78BFA").mix(Color.hex("#E5E7EB"), 0.7), Color.hex("#B9A6F6"))

    def test_expressions(self) -> None:
        doc = {"tokens": {"bg": "#000000", "text": "#FFFFFF", "a": "#FF0000"},
               "derived": {"half": {"alpha": ["a", 0.5]}, "flat": {"over": ["half", "bg"]},
                           "soft": {"soft": ["a"]}, "tint": {"tint": ["a", 0.25]}},
               "syntax": {"list": ["a", "#00FF00"]}, "contrast": {"text": 4.5, "deemphasised": 3.0}}
        r = resolve(doc)
        self.assertEqual(r.derived["half"], Color(255, 0, 0, 128))
        self.assertEqual(r.derived["flat"], Color(128, 0, 0))
        self.assertEqual(r.derived["soft"], Color(255, 127, 127))  # alpha 128/255 of red over white
        self.assertEqual(r.derived["tint"], Color(64, 0, 0))
        self.assertEqual(r.syntax["list"], (Color(255, 0, 0), Color(0, 255, 0)))
        for bad in ({"mix": ["a"]}, {"nope": ["a"]}, "missing", {"alpha": ["a", "x"]}):
            with self.assertRaises(ValueError, msg=str(bad)):
                resolve({**doc, "derived": {"x": bad}})


    def test_contrast_thresholds_are_validated(self) -> None:
        """A missing or lowered threshold must fail, not silently weaken the contrast checks."""
        doc = {"tokens": {"bg": "#000000", "text": "#FFFFFF"}, "derived": {}, "syntax": {}}
        self.assertEqual(resolve({**doc, "contrast": {"text": 7, "deemphasised": 4.5}}).contrast,
                         {"text": 7.0, "deemphasised": 4.5})
        bad = [None, [], {}, {"text": 4.5}, {"deemphasised": 3.0}, {"text": "4.5", "deemphasised": 3.0},
               {"text": True, "deemphasised": 3.0}, {"text": float("nan"), "deemphasised": 3.0},
               {"text": float("inf"), "deemphasised": 3.0}, {"text": 4.4, "deemphasised": 3.0},
               {"text": 4.5, "deemphasised": 2.9}, {"text": 22, "deemphasised": 3.0},
               {"text": 4.5, "deemphasised": 5.0}, {"text": 4.5, "deemphasised": 3.0, "deemphasized": 3.0}]
        for contrast in bad:
            with self.assertRaises(ValueError, msg=repr(contrast)):
                resolve({**doc, "contrast": contrast})
        without = dict(doc)
        with self.assertRaises(ValueError):
            resolve(without)

    def test_shared_validation_cases(self) -> None:
        """palette/test-cases.json: the palettes the Python, Node and Kotlin evaluators must accept or reject alike."""
        cases = json.loads((GOLDEN_FILE.parent / "test-cases.json").read_text(encoding="utf-8"))
        for case in cases["cases"]:
            doc = {**cases["base"], **case["set"]}
            for key in case.get("remove", []):
                doc.pop(key, None)
            with self.subTest(case["name"]):
                if case["valid"]:
                    self.assertEqual(case["ansi"], len(resolve(doc).ansi))
                else:
                    with self.assertRaises(ValueError):
                        resolve(doc)
        self.assertEqual(list(RESOLVED.ansi), list(ANSI_NAMES))


class BuildInfoTest(unittest.TestCase):
    def info(self, sha: str = buildinfo.UNKNOWN, dirty: bool = False) -> buildinfo.SourceInfo:
        return buildinfo.SourceInfo("local", sha, sha[:7] if sha != buildinfo.UNKNOWN else sha, dirty,
                                    "main", None, 12, "src-0123456789ab")

    def test_versions(self) -> None:
        sha = "f0112bf0276ce39cf08a66fe4c5853c5652f3a52"
        self.assertEqual(buildinfo.full_version("1.0.0", self.info(sha)), "1.0.0")
        self.assertEqual(buildinfo.full_version("1.0.0-SNAPSHOT", self.info(sha)), "1.0.0-SNAPSHOT+f0112bf")
        self.assertEqual(buildinfo.full_version("1.0.0-SNAPSHOT", self.info(sha, True)), "1.0.0-SNAPSHOT+f0112bf.dirty")
        self.assertEqual(buildinfo.full_version("1.0.0-SNAPSHOT", self.info()), "1.0.0-SNAPSHOT+src-0123456789ab")
        self.assertEqual(buildinfo.numeric_version("1.2.3-SNAPSHOT", self.info()), "1.2.3.120")
        self.assertEqual(buildinfo.numeric_version("1.2.3-rc.2", self.info()), "1.2.3.122")
        self.assertEqual(buildinfo.numeric_version("1.2.3", self.info()), "1.2.3.129")
        for bad in ("1.2", "1.2.3-beta", "1.2.3-rc.0", "1.2.3-SNAPSHOT+x"):
            with self.assertRaises(ValueError, msg=bad):
                buildinfo.numeric_version(bad, self.info())

    def test_upgrade_order(self) -> None:
        """Each build in a typical release cycle must install over the previous one."""
        def version(base: str, commits: int) -> tuple[int, ...]:
            info = buildinfo.SourceInfo("local", "x", "x", False, "main", None, commits, "src-0")
            return tuple(int(part) for part in buildinfo.numeric_version(base, info).split("."))

        cycle = [("1.0.0-SNAPSHOT", 40), ("1.0.0-SNAPSHOT", 41), ("1.0.0-rc.1", 41), ("1.0.0-SNAPSHOT", 42),
                 ("1.0.0-rc.2", 43), ("1.0.0", 43), ("1.0.1-SNAPSHOT", 44)]
        versions = [version(base, commits) for base, commits in cycle]
        self.assertEqual(versions, sorted(versions))
        self.assertEqual(len(set(versions)), len(versions))
        with self.assertRaises(ValueError):
            version("1.0.0", 6554)

    def test_source_hash_covers_packaged_inputs(self) -> None:
        spec = importlib.util.spec_from_file_location("shx_build", ROOT / "build.py")
        build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build)
        files = {Path(os.path.relpath(f, ROOT)).as_posix() for f in build.source_files()}
        for name in ("build.py", "project.properties", "../palette/shx.json", "src/shx_theme/theme.py",
                     "assets/icon.png"):
            self.assertIn(name, files)
        self.assertTrue({"LICENSE", "../LICENSE"} & files, "LICENSE")

    def test_source_hash_accepts_files_outside_the_project(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "proj"
            root.mkdir()
            (Path(tmp) / "LICENSE").write_text("MIT\n")
            self.assertRegex(buildinfo.source_hash(root, [Path(tmp) / "LICENSE"]), r"^src-[0-9a-f]{12}$")

    def test_lf_normalises_text_only(self) -> None:
        """How SOURCE_HASH reads its inputs and how the licence is packaged."""
        self.assertEqual(b"a\nb\n", buildinfo.lf(b"a\r\nb\r\n"))
        self.assertEqual(b"\x89PNG\x00\r\n", buildinfo.lf(b"\x89PNG\x00\r\n"))  # binary stays as it is

    def test_source_hash_ignores_line_endings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.txt").write_bytes(b"one\r\ntwo\r\n")
            first = buildinfo.source_hash(root, [root / "a.txt"])
            (root / "a.txt").write_bytes(b"one\ntwo\n")
            self.assertEqual(first, buildinfo.source_hash(root, [root / "a.txt"]))
            self.assertRegex(first, r"^src-[0-9a-f]{12}$")

    def test_summary(self) -> None:
        info = buildinfo.create("ShX Theme", "1.0.0-SNAPSHOT", "[18.0,19.0)", "https://example", self.info())
        self.assertEqual(info.summary(), "ShX Theme 1.0.0-SNAPSHOT+src-0123456789ab (local, unknown, src-0123456789ab)")



class VsixTest(unittest.TestCase):
    """The VSIX must look like one the VSSDK build tools pack (CI compares with a real one: vssdk-reference/)."""

    SPEC = VsixSpec(extension_id="ShX.Test", version="1.2.3.4", publisher="ShInUeXx", display_name="ShX Theme",
                    description="Test", tags="theme", vs_target="[18.0,19.0)", more_info="https://example.com",
                    pkgdef_name="ShX.pkgdef", icon_name="icon.png", preview_name="preview.png",
                    license_name="LICENSE.txt")

    def build(self) -> dict[str, bytes]:
        import zipfile
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ShX.vsix"
            payload = {"ShX.pkgdef": b"x", "Resources/icon.png": b"i", "Resources/preview.png": b"p",
                       "LICENSE.txt": b"l"}
            build_vsix(self.SPEC, payload, path, (2026, 1, 1, 0, 0, 0))
            with zipfile.ZipFile(path) as zf:
                return {name: zf.read(name) for name in zf.namelist()}

    def test_metadata_follows_the_schema_order(self) -> None:
        import xml.etree.ElementTree as ET
        ns = "{http://schemas.microsoft.com/developer/vsx-schema/2011}"
        root = ET.fromstring(self.build()["extension.vsixmanifest"])
        names = [child.tag.removeprefix(ns) for child in root.find(f"{ns}Metadata")]
        schema = ["Identity", "DisplayName", "Description", "MoreInfo", "License", "GettingStartedGuide",
                  "ReleaseNotes", "Icon", "PreviewImage", "Tags", "Preview"]
        self.assertEqual([n for n in schema if n in names], names)

    def test_vssdk_18_metadata(self) -> None:
        """What the Marketplace checks for Visual Studio 2026 (as Microsoft.VSSDK.BuildTools 18.12 writes it)."""
        files = self.build()
        manifest = json.loads(files["manifest.json"])
        catalog = json.loads(files["catalog.json"])
        self.assertEqual("18.0", manifest["sdk"])
        self.assertEqual(["id", "version", "type", "sdk", "vsixId"], list(manifest)[:5])
        self.assertEqual({"Microsoft.VisualStudio.Component.CoreEditor": "18.0"}, manifest["dependencies"])
        self.assertEqual("ShX.Test,version=1.2.3.4,sdk=18.0", catalog["info"]["id"])
        component, vsix = catalog["packages"]
        self.assertEqual("18.0", component["dependencies"]["Microsoft.VisualStudio.Component.CoreEditor"])
        self.assertEqual(("Vsix", "18.0"), (vsix["type"], vsix["sdk"]))
        self.assertNotIn("sdk", component)

if __name__ == "__main__":
    unittest.main()
