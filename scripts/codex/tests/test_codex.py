"""Tests for the Codex package: the build, the linter, and the setup helpers.

    python3 -m unittest discover -s scripts/codex/tests -v

The helper tests run the packaged scripts against a throwaway Git repository.
They need Python 3.11 or newer.
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import build_plugin  # noqa: E402
import lint_plugin  # noqa: E402

PACKAGE = build_plugin.package_dir()
SCRIPTS = PACKAGE / "scripts"
NAME = build_plugin.plugin_name()
AGENT_COUNT = 9


class BuildTests(unittest.TestCase):
    def test_committed_package_matches_source(self):
        self.assertEqual(build_plugin.check(), [])

    def test_manifest_takes_its_version_from_the_version_file(self):
        manifest = json.loads(build_plugin.manifest_text(None))
        self.assertEqual(manifest["version"], build_plugin.read_version())
        self.assertEqual(manifest["name"], NAME)

    def test_cachebuster_is_added_as_build_metadata(self):
        manifest = json.loads(build_plugin.manifest_text("dev1"))
        self.assertEqual(manifest["version"], build_plugin.read_version() + "+dev1")

    def test_every_source_file_lands_in_the_package_once(self):
        produced = {path.as_posix() for path in build_plugin.layer_files()}
        packaged = set(build_plugin.snapshot(PACKAGE)) - {build_plugin.MANIFEST.as_posix()}
        self.assertEqual(produced, packaged)

    def test_drift_is_reported_by_kind(self):
        expected = {"a": (b"1", False), "b": (b"2", True), "c": (b"3", False)}
        actual = {"a": (b"changed", False), "b": (b"2", False), "d": (b"4", False)}
        problems = build_plugin.differences(expected, actual)
        self.assertIn("content differs: a", problems)
        self.assertIn("executable bit differs: b", problems)
        self.assertIn("missing from the package: c", problems)
        self.assertIn("not produced by the source: d", problems)


class LintTests(unittest.TestCase):
    def test_package_passes_every_check(self):
        errors, passed = lint_plugin.lint()
        self.assertEqual(errors, [])
        self.assertGreaterEqual(len(passed), 8)

    def test_frontmatter_reads_top_level_keys_only(self):
        fields = lint_plugin.frontmatter("---\nname: build\ndescription: Does a thing\n  nested: no\n---\nbody")
        self.assertEqual(fields, {"name": "build", "description": "Does a thing"})
        self.assertEqual(lint_plugin.frontmatter("no frontmatter"), {})


class HelperTests(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.root = Path(self.scratch.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def tearDown(self):
        self.scratch.cleanup()

    def run_helper(self, helper, *args):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run(
            [str(SCRIPTS / f"{NAME}-{helper}"), *args, "--root", str(self.root)],
            capture_output=True, text=True, env=env,
        )

    def tree(self):
        files = {}
        for path in sorted(self.root.rglob("*")):
            if path.is_file() and ".git" not in path.relative_to(self.root).parts[:1]:
                files[path.relative_to(self.root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
        return files

    def test_plan_lists_actions_and_writes_nothing(self):
        result = self.run_helper("setup", "plan")
        plan = json.loads(result.stdout)
        self.assertEqual(plan["mode"], "fresh")
        self.assertTrue(plan["requires_confirmation"])
        self.assertTrue(any(f".{NAME}/config.yaml" in action["path"] for action in plan["actions"]))
        self.assertEqual(self.tree(), {})

    def test_apply_refuses_without_confirmation(self):
        self.run_helper("setup", "apply")
        self.assertEqual(self.tree(), {})

    def test_apply_creates_the_layout_and_keeps_existing_guidance(self):
        (self.root / "AGENTS.md").write_text("# My rules\n\nKeep this line.\n", encoding="utf-8")
        result = self.run_helper("setup", "apply", "--confirmed")
        self.assertEqual(result.returncode, 0, result.stderr)
        for expected in ("config.yaml", "constitution.md", "project-context.md", "waivers.md"):
            self.assertTrue((self.root / f".{NAME}" / expected).is_file(), expected)
        guidance = (self.root / "AGENTS.md").read_text(encoding="utf-8")
        self.assertTrue(guidance.startswith("# My rules\n\nKeep this line.\n"))
        self.assertEqual(guidance.count(f"{NAME.upper()}-CODEX-START"), 1)
        self.assertFalse((self.root / ".codex" / "agents").exists())

    def test_second_apply_changes_nothing(self):
        self.run_helper("setup", "apply", "--confirmed")
        before = self.tree()
        self.run_helper("setup", "apply", "--confirmed")
        self.assertEqual(self.tree(), before)

    def test_apply_creates_only_what_the_plan_declared(self):
        plan = json.loads(self.run_helper("setup", "plan").stdout)
        declared = [action["path"].split(" ")[0] for action in plan["actions"]]
        self.run_helper("setup", "apply", "--confirmed")
        for created in self.tree():
            self.assertIn(created, declared, f"{created} was not in the plan")

    def test_agents_are_generated_only_when_confirmed(self):
        self.run_helper("agent-generate", "generate")
        self.assertFalse((self.root / ".codex" / "agents").exists())
        self.run_helper("agent-generate", "generate", "--confirmed")
        files = sorted((self.root / ".codex" / "agents").glob("*.toml"))
        self.assertEqual(len(files), AGENT_COUNT)
        for path in files:
            agent = tomllib.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(agent["name"], path.stem)
            self.assertTrue(agent["name"].startswith(f"{NAME}_"))
            self.assertTrue(agent["description"])
            self.assertTrue(agent["developer_instructions"].strip())
            self.assertIn(agent["sandbox_mode"], {"read-only", "workspace-write"})

    def test_removed_agents_are_kept_in_a_recovery_folder(self):
        self.run_helper("agent-generate", "generate", "--confirmed")
        self.run_helper("agent-generate", "remove", "--confirmed")
        agents = self.root / ".codex" / "agents"
        self.assertEqual(list(agents.glob("*.toml")), [])
        self.assertEqual(len(list((agents / f".{NAME}-removed").glob("*.toml"))), AGENT_COUNT)

    def test_config_toml_merge_keeps_existing_settings(self):
        config = self.root / ".codex" / "config.toml"
        config.parent.mkdir(parents=True)
        config.write_text('model = "example-model"\n', encoding="utf-8")
        self.run_helper("config-toml")
        merged = tomllib.loads(config.read_text(encoding="utf-8"))
        self.assertEqual(merged["model"], "example-model")
        self.assertIs(merged["agents"]["enabled"], True)


if __name__ == "__main__":
    unittest.main()
