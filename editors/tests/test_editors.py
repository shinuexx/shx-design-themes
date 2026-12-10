"""Run with: python -m unittest discover -s tests

The Vim, Neovim and Emacs tests load the generated themes in the real editors when they are installed (CI
installs them and sets SHX_REQUIRE_EDITORS=1, which turns a missing editor into a failure).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from shx_editors import buildinfo  # noqa: E402
from shx_editors.common import ANSI, UI, X, Color, xterm256, zip_bytes  # noqa: E402
from shx_editors.packaging import DOCS, package  # noqa: E402
from shx_editors.targets import MODULES, load  # noqa: E402
from shx_editors.targets import emacs, notepad_plus_plus, vim, zed  # noqa: E402

REQUIRE = os.environ.get("SHX_REQUIRE_EDITORS") == "1"


def info(version: str = "1.0.0-SNAPSHOT") -> buildinfo.BuildInfo:
    source = buildinfo.SourceInfo(channel="local", git_sha="0123456789abcdef0123456789abcdef01234567",
                                  git_sha_short="0123456", git_dirty=False, git_ref="main",
                                  commit_time="2026-12-10T12:00:00Z", source_hash="src-0123456789ab")
    return buildinfo.create("ShX Theme for editors", version, {"zed": "Zed"},
                            "https://github.com/shinuexx/shx-design-themes", source)


def editor(name: str) -> str | None:
    path = shutil.which(name)
    if path is None and REQUIRE:
        raise AssertionError(f"{name} is not installed, but SHX_REQUIRE_EDITORS=1")
    return path


class BuildInfoTest(unittest.TestCase):
    def test_versions(self) -> None:
        base = info().version
        self.assertEqual("1.0.0-SNAPSHOT+0123456", base)
        self.assertEqual("1.0.0", info("1.0.0").version)
        self.assertEqual("1.0.0-rc.2", info("1.0.0-rc.2").version)
        dirty = buildinfo.SourceInfo("local", "x" * 40, "xxxxxxx", True, "main", None, "src-0")
        self.assertEqual("2.0.0-SNAPSHOT+xxxxxxx.dirty", buildinfo.full_version("2.0.0-SNAPSHOT", dirty))
        no_git = buildinfo.SourceInfo("local", "unknown", "unknown", False, "unknown", None, "src-abc")
        self.assertEqual("2.0.0-SNAPSHOT+src-abc", buildinfo.full_version("2.0.0-SNAPSHOT", no_git))
        for bad in ("1.0", "1.0.0-beta", "v1.0.0", "1.0.0-rc.0"):
            with self.assertRaises(ValueError, msg=bad):
                buildinfo.full_version(bad, no_git)

    def test_summary_and_generated_module(self) -> None:
        i = info()
        self.assertEqual("ShX Theme for editors 1.0.0-SNAPSHOT+0123456 (local, 0123456, src-0123456789ab, "
                         "2026-12-10T12:00:00Z)", i.summary())
        namespace: dict = {}
        exec(buildinfo.render_module(i), namespace)
        self.assertEqual(i.summary(), namespace["summary"]())
        self.assertEqual({"zed": "Zed"}, namespace["TARGETS"])
        self.assertEqual(i.summary(), json.loads(i.to_json())["summary"])

    def test_lf_normalises_text_only(self) -> None:
        self.assertEqual(b"a\nb\n", buildinfo.lf(b"a\r\nb\r\n"))
        self.assertEqual(b"PK\x00\x01\r\n", buildinfo.lf(b"PK\x00\x01\r\n"))  # binary stays as it is

    def test_source_hash_ignores_line_endings_and_covers_content(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = root / "a.txt"
            a.write_bytes(b"one\ntwo\n")
            first = buildinfo.source_hash(root, [a])
            a.write_bytes(b"one\r\ntwo\r\n")
            self.assertEqual(first, buildinfo.source_hash(root, [a]))
            a.write_bytes(b"one\ntwo!\n")
            self.assertNotEqual(first, buildinfo.source_hash(root, [a]))


class PackagingTest(unittest.TestCase):
    def test_every_target_builds_and_passes_its_checks(self) -> None:
        targets = load()
        self.assertEqual(list(MODULES), [t.id for t in targets])
        for target in targets:
            with self.subTest(target.id):
                files = target.build(info())
                self.assertTrue(files)
                self.assertIn("contrast OK", target.check(files))
                for doc in ("README.md", "README.pl.md", "CHANGELOG.md"):
                    self.assertTrue((ROOT / target.id / doc).is_file(), f"{target.id}/{doc}")

    def test_builds_are_reproducible(self) -> None:
        for target in load():
            with self.subTest(target.id):
                self.assertEqual(target.build(info()), target.build(info()))
        stamp = (2026, 12, 10, 12, 0, 0)
        self.assertEqual(zip_bytes({"b": b"2", "a": b"1"}, stamp), zip_bytes({"a": b"1", "b": b"2"}, stamp))

    def test_packages_do_not_depend_on_line_endings(self) -> None:
        """Docs and licence checked out with CRLF (core.autocrlf) must give the same zip as with LF."""
        target = load(["vim"])[0]
        files = target.build(info())
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            texts = {name: f"# {name}\n\nline one\nline two\n".encode() for name in (*DOCS, "LICENSE")}
            zips = []
            for eol in (b"\n", b"\r\n"):
                for name, text in texts.items():
                    (root / name).write_bytes(text.replace(b"\n", eol))
                zips.append(package(target, files, info(), root, root / "LICENSE"))
            self.assertEqual(zips[0], zips[1])
            with tempfile.TemporaryDirectory() as out:
                path = Path(out) / "p.zip"
                path.write_bytes(zips[1])
                with zipfile.ZipFile(path) as zf:
                    self.assertEqual(texts["LICENSE"], zf.read("shx/LICENSE"))
                    self.assertEqual(texts["README.md"], zf.read("shx/README.md"))

    def test_zip_has_one_top_folder(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.zip"
            path.write_bytes(zip_bytes({"shx/colors/shx.vim": b"x", "shx/README.md": b"y"}, (2026, 1, 1, 0, 0, 0)))
            with zipfile.ZipFile(path) as zf:
                self.assertEqual({"shx"}, {n.split("/")[0] for n in zf.namelist()})
                self.assertEqual(0o100644, zf.getinfo("shx/README.md").external_attr >> 16)


class ColourTest(unittest.TestCase):
    def test_xterm256(self) -> None:
        self.assertEqual(16, xterm256(Color(0, 0, 0)))
        self.assertEqual(231, xterm256(Color(255, 255, 255)))
        self.assertEqual(196, xterm256(Color(255, 0, 0)))
        self.assertEqual(244, xterm256(Color(128, 128, 128)))

    def test_shared_colours(self) -> None:
        self.assertEqual(16, len(ANSI))
        self.assertEqual("#070D18", UI.code.hex_str)
        self.assertEqual(3, len(X["brace"]))


class ZedTest(unittest.TestCase):
    def test_capture_resolution_follows_zed(self) -> None:
        keys = ["function", "function.method", "type", "type.builtin", "string", "punctuation.bracket"]
        self.assertEqual("function.method", zed.best_key("function.method.call", keys))
        self.assertEqual("function", zed.best_key("function.call", keys))
        self.assertEqual("type.builtin", zed.best_key("type.class.builtin", keys))  # parts in order, gaps allowed
        self.assertEqual("punctuation.bracket", zed.best_key("punctuation.bracket.jsx", keys))
        self.assertIsNone(zed.best_key("builtin.type", ["type.builtin"]))  # order matters
        self.assertIsNone(zed.best_key("keyword", keys))


class NotepadPlusPlusTest(unittest.TestCase):
    def test_classification(self) -> None:
        cases = {
            ("cpp", "INSTRUCTION WORD"): "keyword", ("cpp", "TYPE WORD"): "type", ("cpp", "COMMENT DOC"): "comment",
            ("cpp", "COMMENT DOC KEYWORD"): "docTag", ("cpp", "PREPROCESSOR"): "preprocessor",
            ("cpp", "USER KEYWORDS 2"): "type", ("python", "DEF NAME"): "function", ("python", "CLASS NAME"): "type",
            ("python", "ATTRIBUTE"): "field", ("python", "DECORATOR"): "macro", ("html", "ATTRIBUTE"): "attribute",
            ("html", "TAG"): "tag", ("json", "PROPERTY NAME"): "field", ("json", "STRING EOL"): "error",
            ("ini", "SECTION"): "heading", ("rust", "LIFETIME"): "label", ("sql", "KEYWORD2"): "type",
            ("diff", "ADDED"): "added", ("bash", "PARAM"): "parameter",
        }
        for (lexer, name), role in cases.items():
            self.assertEqual(role, notepad_plus_plus.classify(lexer, name), f"{lexer}/{name}")

    def test_ansi_styles(self) -> None:
        fg, bg, font = notepad_plus_plus.style_colors("errorlist", "BOLD RED on BLACK")
        self.assertEqual((ANSI["red"], ANSI["black"], notepad_plus_plus.BOLD), (fg, bg, font))
        self.assertEqual(ANSI["brightBlack"], notepad_plus_plus.style_colors("errorlist", "ANSI COLOR DARK GRAY")[0])


class VimTest(unittest.TestCase):
    """Loads colors/shx.vim in Vim and Neovim and reads the colours back."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.rtp = Path(self.tmp.name)
        for name, data in vim.build(info()).items():
            path = self.rtp / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_vim(self) -> None:
        exe = editor("vim")
        if not exe:
            self.skipTest("vim is not installed")
        out = self.rtp / "out.txt"
        script = (
            "set termguicolors | colorscheme shx | redir => g:msgs | silent messages | redir END | "
            "call writefile([g:colors_name, synIDattr(hlID('Normal'), 'bg#', 'gui'), "
            "synIDattr(hlID('Comment'), 'fg#', 'gui'), synIDattr(hlID('Normal'), 'bg', 'cterm'), "
            f"string(len(g:terminal_ansi_colors)), g:msgs], '{out}')"
        )
        subprocess.run([exe, "-Nu", "NONE", "-i", "NONE", "-es", "--cmd", f"set rtp^={self.rtp}", "-c", script,
                        "-c", "qa!"], check=True, timeout=60, capture_output=True)
        name, normal_bg, comment, cterm_bg, ansi, msgs = out.read_text().split("\n", 5)
        self.assertEqual("shx", name)
        self.assertEqual(UI.code.hex_str.lower(), normal_bg)
        self.assertEqual(X["comment"].hex_str.lower(), comment)
        self.assertEqual(str(xterm256(UI.code)), cterm_bg)
        self.assertEqual("16", ansi)
        self.assertEqual("", msgs.strip(), "loading the scheme printed messages")

    def test_neovim(self) -> None:
        exe = editor("nvim")
        if not exe:
            self.skipTest("nvim is not installed")
        out = self.rtp / "out.json"
        groups = {name: hl for name, (hl, where) in vim.groups().items.items() if where != vim.VIM and not hl.link}
        lua = self.rtp / "check.lua"
        lua.write_text(
            "local ok, err = pcall(vim.cmd, 'colorscheme shx')\n"
            "local res = { ok = ok, err = tostring(err), name = vim.g.colors_name, groups = {},\n"
            "              term0 = vim.g.terminal_color_0, msgs = vim.fn.execute('messages') }\n"
            f"for _, g in ipairs(vim.fn.json_decode('{json.dumps(list(groups))}')) do\n"
            "  local h = vim.api.nvim_get_hl(0, { name = g, link = false })\n"
            "  res.groups[g] = { fg = h.fg and string.format('#%06X', h.fg) or vim.NIL,\n"
            "                    bg = h.bg and string.format('#%06X', h.bg) or vim.NIL }\n"
            "end\n"
            f"vim.fn.writefile({{ vim.fn.json_encode(res) }}, '{out}')\n"
            "vim.cmd('qa!')\n", encoding="utf-8")
        subprocess.run([exe, "--headless", "-u", "NONE", "-i", "NONE", "--cmd", f"set rtp^={self.rtp}",
                        "-c", f"luafile {lua}"], check=True, timeout=60, capture_output=True)
        res = json.loads(out.read_text())
        self.assertTrue(res["ok"], res["err"])
        self.assertEqual("shx", res["name"])
        self.assertEqual(ANSI["black"].hex_str, res["term0"])
        self.assertEqual("", res["msgs"].strip())
        for name, hl in groups.items():
            got = res["groups"][name]
            self.assertEqual(hl.fg.hex_str if hl.fg else None, got["fg"], f"{name} fg")
            self.assertEqual(hl.bg.hex_str if hl.bg else None, got["bg"], f"{name} bg")


class EmacsTest(unittest.TestCase):
    """Byte-compiles shx-theme.el with warnings as errors, loads it and reads every built-in face back."""

    def test_emacs(self) -> None:
        exe = editor("emacs")
        if not exe:
            self.skipTest("emacs is not installed")
        expected = emacs.expected()
        libraries = sorted({lib for lib, _, _ in expected.values() if lib and lib != "emacs-29"})
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / emacs.FILE).write_bytes(emacs.build(info())[emacs.FILE])
            checks = " ".join(
                f'("{name}" {"t" if lib == "emacs-29" else "nil"} {json.dumps(fg) if fg else "nil"} '
                f'{json.dumps(bg) if bg else "nil"})'
                for name, (lib, fg, bg) in expected.items())
            script = f"""
(progn
  (setq byte-compile-error-on-warn t)
  (unless (byte-compile-file "{folder / emacs.FILE}") (kill-emacs 2))
  (add-to-list 'custom-theme-load-path "{folder}")
  (load-theme 'shx t)
  (dolist (lib '({' '.join(libraries)})) (require lib))
  (let ((problems nil))
    (dolist (c '({checks}))
      (let ((face (intern (nth 0 c))) (optional (nth 1 c)) (fg (nth 2 c)) (bg (nth 3 c)))
        (cond
         ((not (facep face))
          (unless (and optional (< emacs-major-version 29)) (push (format "no face %s" face) problems)))
         (t
          (when (and fg (not (equal (upcase (or (face-attribute face :foreground nil t) "")) fg)))
            (push (format "%s fg %s" face (face-attribute face :foreground nil t)) problems))
          (when (and bg (not (equal (upcase (or (face-attribute face :background nil t) "")) bg)))
            (push (format "%s bg %s" face (face-attribute face :background nil t)) problems))))))
    (princ (format "PROBLEMS:%S\\n" problems))
    (kill-emacs (if problems 1 0))))
"""
            run = subprocess.run([exe, "-Q", "--batch", "--eval", script], capture_output=True, text=True,
                                 timeout=120)
            self.assertEqual(0, run.returncode, run.stdout[-3000:] + run.stderr[-3000:])


if __name__ == "__main__":
    unittest.main()
