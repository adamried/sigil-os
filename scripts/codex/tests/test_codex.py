"""Tests for the Codex package: the build, the linter, and the setup helpers.

    python3 -m unittest discover -s scripts/codex/tests -v

The helper tests run the packaged scripts against a throwaway Git repository.
They need Python 3.11 or newer.
"""

import hashlib
import importlib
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


class ProjectCase(unittest.TestCase):
    """A throwaway Git repository and a way to run the packaged helpers in it."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.root = Path(self.scratch.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def tearDown(self):
        self.scratch.cleanup()

    def run_helper(self, helper, *args, env=None):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", **(env or {}))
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


class HelperTests(ProjectCase):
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


DEEP = {f"{NAME}_architecture", f"{NAME}_task_planning", f"{NAME}_code_review", f"{NAME}_security"}


class ModelTierTests(ProjectCase):
    def agents(self, directory=None):
        directory = directory or self.root / ".codex" / "agents"
        return {path.stem: tomllib.loads(path.read_text(encoding="utf-8")) for path in directory.glob("*.toml")}

    def settings(self, text, base=None):
        target = (base or self.root) / f".{NAME}" / "config.yaml"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def test_default_tiers_raise_effort_on_planning_and_review_agents(self):
        self.run_helper("agent-generate", "generate", "--confirmed")
        agents = self.agents()
        self.assertEqual(len(agents), AGENT_COUNT)
        for name, agent in agents.items():
            self.assertNotIn("model", agent, name)
            if name in DEEP:
                self.assertEqual(agent["model_reasoning_effort"], "high", name)
            else:
                self.assertNotIn("model_reasoning_effort", agent, name)

    def test_project_settings_reach_the_agent_files(self):
        self.settings("agent_deep_effort: xhigh\nagent_standard_model: example-fast  # cheaper\nagent_standard_effort: low\n")
        result = self.run_helper("agent-generate", "generate", "--confirmed")
        report = json.loads(result.stdout)
        self.assertEqual(report["settings"]["agent_standard_model"], {"value": "example-fast", "source": "project"})
        self.assertEqual(report["settings"]["agent_deep_model"]["source"], "default")
        for name, agent in self.agents().items():
            if name in DEEP:
                self.assertEqual(agent["model_reasoning_effort"], "xhigh", name)
                self.assertNotIn("model", agent, name)
            else:
                self.assertEqual((agent["model"], agent["model_reasoning_effort"]), ("example-fast", "low"), name)

    def test_plan_reports_and_writes_nothing(self):
        plan = json.loads(self.run_helper("agent-generate", "plan").stdout)
        self.assertEqual(len(plan["create"]), AGENT_COUNT)
        self.assertEqual(plan["scope"], "project")
        self.assertEqual(self.tree(), {})

    def test_an_invalid_setting_stops_generation(self):
        self.settings('agent_deep_model: bad name with spaces\n')
        result = self.run_helper("agent-generate", "generate", "--confirmed")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / ".codex").exists())

    def test_existing_files_are_kept_until_refresh_and_then_backed_up(self):
        self.run_helper("agent-generate", "generate", "--confirmed")
        before = self.tree()
        self.settings("agent_deep_effort: medium\n")
        kept = json.loads(self.run_helper("agent-generate", "generate", "--confirmed").stdout)
        self.assertEqual(set(kept["kept_existing"]), DEEP)
        self.assertEqual({k: v for k, v in self.tree().items() if k.startswith(".codex")}, before)
        refreshed = json.loads(self.run_helper("agent-generate", "generate", "--confirmed", "--refresh").stdout)
        self.assertEqual(set(refreshed["refreshed"]), DEEP)
        agents = self.agents()
        for name in DEEP:
            self.assertEqual(agents[name]["model_reasoning_effort"], "medium")
        previous = self.agents(self.root / ".codex" / "agents" / f".{NAME}-previous")
        self.assertEqual(set(previous), DEEP)
        self.assertEqual(previous[f"{NAME}_security"]["model_reasoning_effort"], "high")

    def test_user_scope_needs_consent_and_uses_the_global_settings(self):
        with tempfile.TemporaryDirectory() as home:
            env = {"HOME": home, "CODEX_HOME": str(Path(home) / "codex-home")}
            self.settings("agent_deep_model: example-deep\n", base=Path(home))
            self.settings("agent_deep_model: project-only\n")
            refused = self.run_helper("agent-generate", "generate", "--confirmed", "--scope", "user", env=env)
            self.assertNotEqual(refused.returncode, 0)
            self.assertFalse((Path(home) / "codex-home").exists())
            done = self.run_helper(
                "agent-generate", "generate", "--confirmed", "--scope", "user", "--allow-outside-workspace", env=env
            )
            self.assertEqual(done.returncode, 0, done.stderr)
            agents = self.agents(Path(home) / "codex-home" / "agents")
            self.assertEqual(len(agents), AGENT_COUNT)
            self.assertEqual(agents[f"{NAME}_security"]["model"], "example-deep")
            self.assertFalse((self.root / ".codex").exists())

    def test_global_settings_apply_to_a_project_only_after_opt_in(self):
        with tempfile.TemporaryDirectory() as home:
            env = {"HOME": home}
            self.settings("agent_standard_effort: low\n", base=Path(home))
            self.settings("global_config_opt_in: false\n")
            self.run_helper("agent-generate", "generate", "--confirmed", env=env)
            self.assertNotIn("model_reasoning_effort", self.agents()[f"{NAME}_implementation"])
            self.settings("global_config_opt_in: true\n")
            report = json.loads(self.run_helper("agent-generate", "generate", "--confirmed", "--refresh", env=env).stdout)
            self.assertEqual(report["settings"]["agent_standard_effort"], {"value": "low", "source": "global"})
            self.assertEqual(self.agents()[f"{NAME}_implementation"]["model_reasoning_effort"], "low")

    def test_setting_values_are_validated(self):
        sys.path.insert(0, str(SCRIPTS))
        core = importlib.import_module(f"{NAME}_core")
        for key, value in (("agent_deep_model", "inherit"), ("agent_deep_model", "provider/model-1.5"), ("agent_standard_effort", "medium")):
            core.validate_config_value(key, value)
        for key, value in (("agent_deep_model", 'x"\ny = 1'), ("agent_deep_model", ""), ("agent_standard_effort", "very high"), ("agent_deep_effort", 3)):
            with self.assertRaises(Exception, msg=f"{key}={value!r}"):
                core.validate_config_value(key, value)


if __name__ == "__main__":
    unittest.main()
