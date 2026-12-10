#!/usr/bin/env python3
"""Builds the ShX themes for Windows Terminal, Zed, Sublime Text, Vim/Neovim, Emacs, Notepad++, Eclipse
and Qt Creator.

    python build.py                          # snapshot: dist/ShX-Theme-<Editor>-<version>.zip
    python build.py --release-version 1.0.0  # release build
    python build.py --only zed,vim           # some targets only

Only the Python 3.10+ standard library is needed.

Steps: palette check -> BuildInfo -> for each editor: theme files (build/<id>/) -> self-check (known keys,
coverage, contrast) -> zip with the files, the editor's README and CHANGELOG, LICENSE and buildinfo.json.
"""

from __future__ import annotations

import argparse
import importlib.util
import logging
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from shx_editors import buildinfo  # noqa: E402
from shx_editors.common import PALETTE_FILE, PALETTE_MODULE, REPO, check_golden, zip_bytes, zip_stamp  # noqa: E402
from shx_editors.targets import MODULES, Target, load  # noqa: E402

log = logging.getLogger("shx-editors")

BUILD = ROOT / "build"
DIST = ROOT / "dist"
LICENSE = REPO / "LICENSE"
DOCS = ("README.md", "README.pl.md", "CHANGELOG.md")


def read_properties(path: Path) -> dict[str, str]:
    props: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            key, _, value = line.partition("=")
            props[key.strip()] = value.strip()
    return props


def source_files() -> list[Path]:
    """Files hashed into SOURCE_HASH: every input of the packages, i.e. the build script and project
    properties, the shared palette and its evaluator, the generator sources and data, the per-editor docs
    that are packaged, and the licence."""
    files = [ROOT / "build.py", ROOT / "project.properties", PALETTE_FILE, PALETTE_MODULE, LICENSE]
    for folder in ["src", "data", *MODULES]:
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


def package(target: Target, files: dict[str, bytes], info: buildinfo.BuildInfo, prefix: str) -> Path:
    """dist/<prefix>-<artifact>-<version>.zip: the generated files, docs, LICENSE and buildinfo.json in one folder."""
    entries = dict(files)
    for doc in DOCS:
        path = ROOT / target.id / doc
        if not path.is_file():
            raise SystemExit(f"{target.id}/{doc} is missing")
        entries[doc] = path.read_bytes()
    entries["LICENSE"] = LICENSE.read_bytes()
    entries["buildinfo.json"] = info.to_json().encode("utf-8")
    out = DIST / f"{prefix}-{target.artifact}-{info.base_version}.zip"
    out.write_bytes(zip_bytes({f"{target.folder}/{name}": data for name, data in entries.items()}, zip_stamp(info)))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--release-version", help="build a release with this X.Y.Z instead of the snapshot version")
    parser.add_argument("--only", help=f"comma-separated targets: {', '.join(MODULES)}")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    check_golden()
    targets = load([t.strip() for t in args.only.split(",") if t.strip()] if args.only else None)
    props = read_properties(ROOT / "project.properties")
    base_version = args.release_version or props["version"]
    repo_url = props.get("repoUrl") or "https://github.com/shinuexx/shx-design-themes"
    info = buildinfo.create(props["name"], base_version, {t.id: t.supports for t in targets}, repo_url,
                            buildinfo.collect(ROOT, source_files()))
    build_info = write_build_info(info)
    log.info(build_info.summary())

    DIST.mkdir(parents=True, exist_ok=True)
    for target in targets:
        files = target.build(info)
        out_dir = BUILD / target.id
        shutil.rmtree(out_dir, ignore_errors=True)
        for name, data in files.items():
            path = out_dir / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        summary = target.check(files)
        artifact = package(target, files, info, props.get("artifactPrefix", "ShX-Theme"))
        log.info("%-17s %s", target.title, summary)
        log.info("%-17s %s", "", artifact.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
