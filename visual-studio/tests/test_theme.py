"""Run with: python -m unittest discover -s tests"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from shx_theme import buildinfo, colorcompiler  # noqa: E402
from shx_theme.palette import SHX, Color  # noqa: E402
from shx_theme.theme import SHELL, SHELL_INTERNAL, build_theme  # noqa: E402
from shx_theme.tokens import SHELL_INTERNAL_TOKENS, SHELL_TOKENS  # noqa: E402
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
        self.assertEqual(buildinfo.numeric_version("1.2.3-SNAPSHOT", self.info()), "1.2.3.12")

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


if __name__ == "__main__":
    unittest.main()
