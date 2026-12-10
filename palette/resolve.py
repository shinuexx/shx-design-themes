#!/usr/bin/env python3
"""Evaluates palette/shx.json and writes palette/shx.resolved.json (or checks it with --check).

Run it after changing the palette. Every theme build (Python for Visual Studio, Node for VS Code,
Kotlin for JetBrains) evaluates shx.json with its own code and fails if its result differs from
shx.resolved.json, so the three implementations cannot drift apart. This script uses the Visual
Studio implementation (stdlib only, Python 3.10+).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "visual-studio" / "src"))

from shx_theme.palette import GOLDEN_FILE, PALETTE_FILE, load  # noqa: E402


def render() -> str:
    return json.dumps(load(PALETTE_FILE).as_json(), indent=2) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="fail if shx.resolved.json is out of date")
    args = parser.parse_args()
    text = render()
    current = GOLDEN_FILE.read_text(encoding="utf-8") if GOLDEN_FILE.exists() else ""
    if args.check:
        if current.replace("\r\n", "\n") != text:
            print(f"{GOLDEN_FILE.name} is out of date: run python3 palette/resolve.py", file=sys.stderr)
            return 1
        print(f"{GOLDEN_FILE.name} is up to date")
        return 0
    GOLDEN_FILE.write_text(text, encoding="utf-8", newline="\n")
    print(f"Wrote {GOLDEN_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
