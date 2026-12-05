#!/usr/bin/env python3
"""Assemble the Codex plugin package from its source layers.

    python3 scripts/codex/build_plugin.py                 write the package
    python3 scripts/codex/build_plugin.py --check         fail if the package is out of date
    python3 scripts/codex/build_plugin.py --cachebuster dev1

Source (authored by hand):
    codex-source/neutral/   platform-neutral workflow material
    codex-source/codex/     Codex packaging: manifest, skill entry points, hooks, helpers
    codex-source/VERSION    the package version

Output (generated, committed, never edited by hand):
    plugins/<name>/         <name> is the "name" in the manifest

Every file in the two layers is copied to the same relative path in the
package. A path may exist in only one layer. The manifest is the one file that
is generated: .codex-plugin/plugin.base.json plus the version.

--cachebuster adds build metadata to the version (0.34.0-beta.1+dev1) so a
local reinstall is seen as a new build. Rebuild without it before committing.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "codex-source"
LAYERS = ("neutral", "codex")
BASE_MANIFEST = Path(".codex-plugin/plugin.base.json")
MANIFEST = Path(".codex-plugin/plugin.json")
SKIP_NAMES = {".DS_Store"}
SKIP_PARTS = {"__pycache__"}


class BuildError(Exception):
    pass


def read_version() -> str:
    version = (SOURCE / "VERSION").read_text(encoding="utf-8").strip()
    if not version:
        raise BuildError("codex-source/VERSION is empty")
    return version


def read_base_manifest() -> dict:
    return json.loads((SOURCE / "codex" / BASE_MANIFEST).read_text(encoding="utf-8"))


def plugin_name() -> str:
    return read_base_manifest()["name"]


def package_dir() -> Path:
    return ROOT / "plugins" / plugin_name()


def layer_files() -> dict[Path, Path]:
    """Map each package-relative path to the source file that provides it."""
    mapping: dict[Path, Path] = {}
    for layer in LAYERS:
        base = SOURCE / layer
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.name in SKIP_NAMES or SKIP_PARTS & set(path.parts):
                continue
            rel = path.relative_to(base)
            if rel == BASE_MANIFEST:
                continue
            if rel == MANIFEST:
                raise BuildError(f"{path.relative_to(ROOT)} must not exist: the manifest is generated")
            if rel in mapping:
                raise BuildError(
                    f"{rel} exists in two layers: {mapping[rel].relative_to(ROOT)} and {path.relative_to(ROOT)}"
                )
            mapping[rel] = path
    return mapping


def manifest_text(cachebuster: str | None) -> str:
    manifest = read_base_manifest()
    if "version" in manifest:
        raise BuildError("plugin.base.json must not set a version: it comes from codex-source/VERSION")
    version = read_version()
    manifest["version"] = f"{version}+{cachebuster}" if cachebuster else version
    return json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"


def build_into(target: Path, cachebuster: str | None = None) -> None:
    for rel, source in layer_files().items():
        destination = target / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    manifest_path = target / MANIFEST
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(manifest_text(cachebuster), encoding="utf-8")


def snapshot(base: Path) -> dict[str, tuple[bytes, bool]]:
    files = {}
    if not base.exists():
        return files
    for path in sorted(base.rglob("*")):
        if path.is_file() and path.name not in SKIP_NAMES and not SKIP_PARTS & set(path.parts):
            files[path.relative_to(base).as_posix()] = (path.read_bytes(), bool(path.stat().st_mode & 0o111))
    return files


def differences(expected: dict, actual: dict) -> list[str]:
    problems = []
    for rel in sorted(set(expected) - set(actual)):
        problems.append(f"missing from the package: {rel}")
    for rel in sorted(set(actual) - set(expected)):
        problems.append(f"not produced by the source: {rel}")
    for rel in sorted(set(expected) & set(actual)):
        if expected[rel][0] != actual[rel][0]:
            problems.append(f"content differs: {rel}")
        elif expected[rel][1] != actual[rel][1]:
            problems.append(f"executable bit differs: {rel}")
    return problems


def check() -> list[str]:
    with tempfile.TemporaryDirectory() as scratch:
        build_into(Path(scratch))
        return differences(snapshot(Path(scratch)), snapshot(package_dir()))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Assemble the Codex plugin package.")
    parser.add_argument("--check", action="store_true", help="compare the committed package with a fresh build")
    parser.add_argument("--cachebuster", help="build metadata to append to the version, for local reinstalls")
    args = parser.parse_args(argv)
    try:
        if args.check:
            if args.cachebuster:
                raise BuildError("--check compares the clean package: do not combine it with --cachebuster")
            problems = check()
            target = package_dir().relative_to(ROOT)
            if problems:
                print(f"{target} is out of date ({len(problems)} problem(s)):")
                for problem in problems:
                    print(f"  {problem}")
                print("Edit codex-source/, then run: python3 scripts/codex/build_plugin.py")
                return 1
            print(f"{target} matches codex-source ({len(snapshot(package_dir()))} files)")
            return 0
        target = package_dir()
        if target.exists():
            shutil.rmtree(target)
        build_into(target, args.cachebuster)
        print(f"wrote {target.relative_to(ROOT)} ({len(snapshot(target))} files, version {json.loads((target / MANIFEST).read_text())['version']})")
        return 0
    except BuildError as error:
        print(f"build failed: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
