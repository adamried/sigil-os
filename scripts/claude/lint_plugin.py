#!/usr/bin/env python3
"""Check the Claude Code plugin in hollin/ for structural mistakes.

    python3 scripts/claude/lint_plugin.py [--verbose]

Needs PyYAML. Exits 1 when a check fails. Checks:
  - the plugin manifest and the marketplace entry agree
  - every skill's frontmatter follows hollin/schemas/skill-frontmatter.json
  - every skill's name matches its folder, and no two skills share a name
  - everything a skill says it invokes, or is invoked by, exists
  - when skill A invokes skill B, B lists A under invoked_by
  - every agent has a name that matches its file, a description, and a known model
  - every specialist agent extends an agent that exists
  - every command and chain has frontmatter
  - every hook command exists and is executable
  - relative links inside the plugin resolve
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PLUGIN = ROOT / "hollin"
SCHEMA = PLUGIN / "schemas" / "skill-frontmatter.json"
MODELS = {"opus", "sonnet", "haiku"}
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK = re.compile(r"\]\(([^)\s]+)\)")
JSON_TYPES = {"string": str, "boolean": bool, "array": list, "object": dict}


def frontmatter_block(text: str) -> str | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    return text[4:end] if end != -1 else None


def read_frontmatter(path: Path) -> dict | None:
    """Frontmatter as YAML. Used for skills and agents."""
    block = frontmatter_block(path.read_text(encoding="utf-8"))
    if block is None:
        return None
    data = yaml.safe_load(block)
    return data if isinstance(data, dict) else None


def read_loose_frontmatter(path: Path) -> dict | None:
    """Top-level `key: value` lines, values kept as text.

    Command files use argument hints such as `[name | status]`, which Claude
    Code accepts but which are not valid YAML.
    """
    block = frontmatter_block(path.read_text(encoding="utf-8"))
    if block is None:
        return None
    fields = {}
    for line in block.split("\n"):
        match = re.match(r"^([A-Za-z][A-Za-z0-9_-]*):\s*(.*)$", line)
        if match:
            fields[match.group(1)] = match.group(2).strip()
    return fields


def schema_problems(data: dict, schema: dict) -> list[str]:
    """The parts of JSON Schema this schema uses: required, type, pattern, enum, minLength, items."""
    problems = [f"missing {key}" for key in schema.get("required", []) if key not in data]
    properties = schema.get("properties", {})
    for key, value in data.items():
        if key not in properties:
            if schema.get("additionalProperties") is False:
                problems.append(f"unknown key {key}")
            continue
        rule = properties[key]
        allowed = rule.get("type")
        allowed = [allowed] if isinstance(allowed, str) else allowed or []
        if allowed and not any(isinstance(value, JSON_TYPES[name]) for name in allowed):
            problems.append(f"{key}: expected {' or '.join(allowed)}")
            continue
        if isinstance(value, str):
            if "pattern" in rule and not re.search(rule["pattern"], value):
                problems.append(f"{key}: {value!r} has the wrong format")
            if "enum" in rule and value not in rule["enum"]:
                problems.append(f"{key}: {value!r} is not one of the allowed values")
            if len(value) < rule.get("minLength", 0):
                problems.append(f"{key}: shorter than {rule['minLength']} characters")
        if isinstance(value, list) and any(not isinstance(item, str) for item in value):
            problems.append(f"{key}: every item must be text")
    return problems


def reference_name(reference: str) -> str:
    """`constitution-writer (conditional)` refers to `constitution-writer`."""
    return re.sub(r"\s*\(.*\)\s*$", "", reference).strip()


def link_problems(base: Path, root: Path) -> list[str]:
    problems = []
    for doc in sorted(base.rglob("*.md")):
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
                if not path:
                    continue
                resolved = root / path.lstrip("/") if path.startswith("/") else doc.parent / path
                if not resolved.exists():
                    problems.append(f"{doc.relative_to(root)}:{number}: missing {target}")
    return problems


def lint() -> tuple[list[str], list[str]]:
    errors: list[str] = []
    passed: list[str] = []

    def check(label: str, problems: list[str]) -> None:
        if problems:
            errors.extend(f"{label}: {problem}" for problem in problems)
        else:
            passed.append(label)

    manifest = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    problems = []
    if not KEBAB.match(manifest.get("name", "")):
        problems.append("plugin name must be kebab-case")
    entries = [entry for entry in marketplace.get("plugins", []) if entry.get("name") == manifest.get("name")]
    if len(entries) != 1:
        problems.append(f"expected one marketplace entry named {manifest.get('name')}, found {len(entries)}")
    else:
        if entries[0].get("version") != manifest.get("version"):
            problems.append(f"marketplace version {entries[0].get('version')} is not plugin version {manifest.get('version')}")
        source = entries[0].get("source")
        if isinstance(source, str) and (ROOT / source).resolve() != PLUGIN.resolve():
            problems.append(f"marketplace source {source} is not the plugin folder")
    check("manifest and marketplace", problems)

    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    skills: dict[str, dict] = {}
    problems, name_problems = [], []
    for path in sorted((PLUGIN / "skills").rglob("SKILL.md")):
        where = path.parent.relative_to(PLUGIN).as_posix()
        data = read_frontmatter(path)
        if data is None:
            problems.append(f"{where}: no frontmatter")
            continue
        problems.extend(f"{where}: {problem}" for problem in schema_problems(data, schema))
        name = data.get("name")
        if name != path.parent.name:
            name_problems.append(f"{where}: name is {name!r}, folder is {path.parent.name!r}")
        if name in skills:
            name_problems.append(f"{where}: the name {name!r} is used by more than one skill")
        skills[name] = data
    check(f"skill frontmatter ({len(skills)} skills)", problems)
    check("skill names", name_problems)

    agents: dict[str, dict] = {}
    problems = []
    for path in sorted((PLUGIN / "agents").rglob("*.md")):
        if path.name == "README.md":
            continue
        where = path.relative_to(PLUGIN).as_posix()
        data = read_frontmatter(path)
        if data is None:
            problems.append(f"{where}: no frontmatter")
            continue
        if data.get("name") != path.stem:
            problems.append(f"{where}: name is {data.get('name')!r}, file is {path.stem!r}")
        if not data.get("description"):
            problems.append(f"{where}: no description")
        if "model" in data and data["model"] not in MODELS:
            problems.append(f"{where}: model {data['model']!r} is not one of {', '.join(sorted(MODELS))}")
        agents[path.stem] = data
    for name, data in agents.items():
        if "extends" in data and data["extends"] not in agents:
            problems.append(f"{name}: extends {data['extends']!r}, which is not an agent")
    check(f"agents ({len(agents)})", problems)

    commands = sorted((PLUGIN / "commands").glob("*.md"))
    problems = []
    for path in commands:
        data = read_loose_frontmatter(path)
        if data is None:
            problems.append(f"{path.name}: no frontmatter")
        elif not data.get("description"):
            problems.append(f"{path.name}: no description")
    check(f"commands ({len(commands)})", problems)

    chains = [path for path in sorted((PLUGIN / "chains").glob("*.md")) if path.name != "README.md"]
    check(
        f"chains ({len(chains)})",
        [f"{path.name}: no frontmatter" for path in chains if read_loose_frontmatter(path) is None],
    )

    hooks = json.loads((PLUGIN / "hooks/hooks.json").read_text(encoding="utf-8"))
    hook_commands = [
        hook["command"]
        for groups in hooks.get("hooks", {}).values()
        for group in groups
        for hook in group.get("hooks", [])
        if hook.get("type") == "command"
    ]
    problems = []
    for command in hook_commands:
        target = PLUGIN / command.replace("${CLAUDE_PLUGIN_ROOT}/", "").replace('"', "").split()[0]
        if not target.is_file():
            problems.append(f"not found: {command}")
        elif not target.stat().st_mode & 0o111:
            problems.append(f"not executable: {command}")
    check(f"hook commands ({len(hook_commands)})", problems)

    known = set(skills) | set(agents) | {path.stem for path in commands} | {path.stem for path in chains}
    known |= {f"hook:{event}" for event in hooks.get("hooks", {})}
    problems, one_way = [], []
    for name, data in skills.items():
        for field in ("invokes", "invoked_by"):
            for reference in data.get(field) or []:
                if reference_name(str(reference)) not in known:
                    problems.append(f"{name}: {field} names {reference!r}, which does not exist")
        for reference in data.get("invokes") or []:
            target = reference_name(str(reference))
            if target in skills:
                callers = [reference_name(str(item)) for item in skills[target].get("invoked_by") or []]
                if name not in callers:
                    one_way.append(f"{name} invokes {target}, but {target} does not list it under invoked_by")
    check("skill references", problems)
    check("invokes and invoked_by agree", one_way)

    check("relative links", link_problems(PLUGIN, ROOT))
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
