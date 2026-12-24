"""Fail when a dependency line in the docs names a version other than the crate's.

Reads only `openai-oxide = ...` and `openai-types = ...` lines in tracked .md and
llms.txt files. Dated history (changelog, finished plans, blog posts) is left out.
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CRATES = {"openai-oxide": "Cargo.toml", "openai-types": "openai-types/Cargo.toml"}
HISTORY = ("CHANGELOG.md", "docs/plan-done/", "docs/retro/", "blog/")
# Not tomllib: `make check` has to run on the Python 3.9 macOS ships.
VERSION = re.compile(r'^\[package\]$.*?^version = "([\d.]+)"', re.MULTILINE | re.DOTALL)
DEPENDENCY = re.compile(
    r'^\s*(?://.*?)?(openai-oxide|openai-types)\s*=\s*(?:"|\{[^}]*?version\s*=\s*")([\d.]+)"'
)


def parts(version: str) -> list[int]:
    return [int(p) for p in version.split(".")]


def main() -> int:
    current = {
        name: parts(VERSION.search((ROOT / path).read_text()).group(1))
        for name, path in CRATES.items()
    }
    files = subprocess.run(
        ["git", "ls-files", "*.md", "*.txt"], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout.splitlines()
    checked, stale = 0, []
    for file in files:
        if file.startswith(HISTORY):
            continue
        for number, line in enumerate((ROOT / file).read_text().splitlines(), 1):
            if match := DEPENDENCY.match(line):
                checked += 1
                name, version = match.groups()
                asked, crate = parts(version), current[name]
                # An older patch still resolves to the current one; a newer one does not exist.
                if asked[:2] != crate[:2] or asked > crate:
                    now = ".".join(map(str, crate))
                    stale.append(f"{file}:{number}: {name} {version}, the crate is {now}")
    print("\n".join(stale) or f"{checked} dependency lines match")
    return 1 if stale or not checked else 0


if __name__ == "__main__":
    sys.exit(main())
