#!/usr/bin/env python3
"""Check the generated Codex plugin package for structural mistakes.

    python3 scripts/codex/lint_plugin.py [--verbose]

Exits 1 when a check fails. Checks:
  - the package matches a fresh build of codex-source/
  - the manifest and the marketplace entry agree and point at real files
  - every skill has a SKILL.md whose name matches its folder
  - every hook command exists and is executable
  - helper scripts are executable, have a shebang, and the Python compiles
  - relative Markdown links inside the package resolve
  - the old project name does not appear
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_plugin  # noqa: E402

ROOT = build_plugin.ROOT
OLD_NAME = re.compile("s" + "igil", re.IGNORECASE)
LINK = re.compile(r"\]\(([^)\s]+)\)")
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end == -1:
        return {}
    fields = {}
    for line in text[4:end].split("\n"):
        key, sep, value = line.partition(":")
        if sep and key.strip() and not key.startswith((" ", "\t")):
            fields[key.strip()] = value.strip()
    return fields


def lint() -> tuple[list[str], list[str]]:
    errors: list[str] = []
    passed: list[str] = []
    package = build_plugin.package_dir()
    rel = package.relative_to(ROOT).as_posix()

    def check(label: str, problems: list[str]) -> None:
        if problems:
            errors.extend(f"{label}: {problem}" for problem in problems)
        else:
            passed.append(label)

    check("package matches source", build_plugin.check())

    manifest = json.loads((package / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
    problems = []
    if not KEBAB.match(manifest.get("name", "")):
        problems.append("name must be kebab-case")
    if manifest.get("version") != build_plugin.read_version():
        problems.append("version does not equal codex-source/VERSION")
    for key in ("description", "skills", "interface"):
        if not manifest.get(key):
            problems.append(f"missing {key}")
    pointers = [manifest.get("skills"), manifest.get("apps")]
    interface = manifest.get("interface", {})
    pointers += [interface.get("composerIcon"), interface.get("logo")]
    for pointer in filter(None, pointers):
        if not (package / pointer).exists():
            problems.append(f"points at a missing path: {pointer}")
    if manifest.get("apps") and (package / manifest["apps"]).is_file():
        json.loads((package / manifest["apps"]).read_text(encoding="utf-8"))
    check("manifest", problems)

    problems = []
    marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
    entries = [entry for entry in marketplace.get("plugins", []) if entry.get("name") == manifest.get("name")]
    if len(entries) != 1:
        problems.append(f"expected one entry named {manifest.get('name')}, found {len(entries)}")
    else:
        source = entries[0].get("source", {})
        if (ROOT / source.get("path", "missing")).resolve() != package.resolve():
            problems.append(f"source path does not resolve to {rel}")
    check("marketplace entry", problems)

    problems = []
    skills = sorted(path for path in (package / "skills").iterdir() if path.is_dir())
    if not skills:
        problems.append("no skills found")
    for skill in skills:
        entry = skill / "SKILL.md"
        if not entry.is_file():
            problems.append(f"{skill.name}: no SKILL.md")
            continue
        fields = frontmatter(entry.read_text(encoding="utf-8"))
        if fields.get("name") != skill.name:
            problems.append(f"{skill.name}: frontmatter name is {fields.get('name')!r}")
        if not fields.get("description"):
            problems.append(f"{skill.name}: no description")
    check(f"skills ({len(skills)})", problems)

    problems = []
    hooks = json.loads((package / "hooks/hooks.json").read_text(encoding="utf-8"))
    commands = [
        hook["command"]
        for groups in hooks.get("hooks", {}).values()
        for group in groups
        for hook in group.get("hooks", [])
        if hook.get("type") == "command"
    ]
    for command in commands:
        target = package / command.replace("${PLUGIN_ROOT}/", "").split()[0]
        if not target.is_file():
            problems.append(f"hook command not found: {command}")
        elif not target.stat().st_mode & 0o111:
            problems.append(f"hook command not executable: {command}")
    check(f"hook commands ({len(commands)})", problems)

    problems = []
    for script in sorted((package / "scripts").iterdir()):
        if not script.is_file() or script.suffix == ".txt":
            continue
        text = script.read_text(encoding="utf-8")
        if script.suffix == ".py":
            try:
                compile(text, str(script), "exec")
            except SyntaxError as error:
                problems.append(f"{script.name}: {error}")
            continue
        if not text.startswith("#!"):
            problems.append(f"{script.name}: no shebang")
        if not script.stat().st_mode & 0o111:
            problems.append(f"{script.name}: not executable")
    check("helper scripts", problems)

    problems = []
    for doc in sorted(package.rglob("*.md")):
        in_code = False
        for number, line in enumerate(doc.read_text(encoding="utf-8").split("\n"), 1):
            if line.strip().startswith("```"):
                in_code = not in_code
            if in_code:
                continue
            for target in LINK.findall(line):
                if re.match(r"^(https?:|mailto:|#|<)", target):
                    continue
                path = target.split("#")[0]
                if path and not (doc.parent / path).exists():
                    problems.append(f"{doc.relative_to(package)}:{number}: missing {target}")
    check("relative links", problems)

    problems = []
    for base in (package, build_plugin.SOURCE):
        for path in sorted(base.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            where = path.relative_to(ROOT).as_posix()
            if OLD_NAME.search(where):
                problems.append(f"old name in path: {where}")
            try:
                if OLD_NAME.search(path.read_text(encoding="utf-8")):
                    problems.append(f"old name in file: {where}")
            except UnicodeDecodeError:
                pass
    check("no old project name", problems)
    return errors, passed


def main() -> int:
    verbose = "--verbose" in sys.argv[1:]
    errors, passed = lint()
    if verbose:
        for label in passed:
            print(f"ok    {label}")
    for error in errors:
        print(f"FAIL  {error}")
    print(f"{len(passed)} checks passed, {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
