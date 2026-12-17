#!/usr/bin/env python3
"""Check that every file/folder config.yml points at exists in this repo.

config.yml uses the paths Kometa sees inside its container, where this repo is
cloned to /config/kometa_files. Entries under that prefix are mapped back to the
repo root and checked. Other entries (Kometa defaults, URLs, git/repo sources,
paths outside this repo) are skipped. Commented-out lines are ignored because
the YAML parser never sees them.

A folder counts as existing only if git tracks at least one file inside it,
since git does not store empty folders and a fresh clone won't have them.

Output lines are `config.yml:line: message`. Exits non-zero if anything is
missing, unless --warn-only is given. Under GitHub Actions each miss is also
reported as a warning annotation on config.yml.
"""
import os
import re
import subprocess
import sys

try:
    import yaml
except ImportError as e:
    sys.exit(f"Missing dependency: {e.name}. Install with: pip install pyyaml")

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONFIG = os.path.join(ROOT, "config.yml")
PREFIX = "/config/kometa_files/"
FILE_LISTS = ("collection_files", "metadata_files", "overlay_files", "playlist_files")


def tracked_files():
    try:
        out = subprocess.run(["git", "-C", ROOT, "ls-files"], capture_output=True,
                             text=True, check=True).stdout
        return set(out.splitlines())
    except (OSError, subprocess.CalledProcessError):
        return None  # not a git checkout: fall back to the filesystem


def entries(config):
    for lib_name, lib in (config.get("libraries") or {}).items():
        for key in FILE_LISTS:
            for item in (lib or {}).get(key) or []:
                yield f"libraries.{lib_name}.{key}", item
    for item in config.get("playlist_files") or []:
        yield "playlist_files", item


def line_of(lines, value):
    pat = re.compile(r"^\s*-?\s*(file|folder)\s*:\s*" + re.escape(value) + r"\s*$")
    for i, line in enumerate(lines, 1):
        if pat.match(line):
            return i
    return 1


def main():
    with open(CONFIG, encoding="utf-8") as fh:
        text = fh.read()
    lines = text.splitlines()
    config = yaml.safe_load(text) or {}
    tracked = tracked_files()

    checked = missing = 0
    for where, item in entries(config):
        if not isinstance(item, dict):
            continue
        for kind in ("file", "folder"):
            value = item.get(kind)
            if not isinstance(value, str) or not value.startswith(PREFIX):
                continue
            checked += 1
            rel = value[len(PREFIX):].strip("/")
            if tracked is None:
                path = os.path.join(ROOT, rel)
                ok = os.path.isfile(path) if kind == "file" else os.path.isdir(path)
            elif kind == "file":
                ok = rel in tracked
            else:
                ok = any(f.startswith(rel + "/") for f in tracked)
            if not ok:
                missing += 1
                line = line_of(lines, value)
                msg = f"{kind} not found in repo: {rel} ({where})"
                print(f"config.yml:{line}: {msg}")
                if os.environ.get("GITHUB_ACTIONS") == "true":
                    print(f"::warning file=config.yml,line={line}::{msg}")

    print(f"Checked {checked} paths in config.yml, {missing} missing.")
    return 1 if missing and "--warn-only" not in sys.argv[1:] else 0


if __name__ == "__main__":
    sys.exit(main())
