"""Install the package with the real Codex CLI into a throwaway Codex home.

    python3 -m unittest discover -s scripts/codex/tests -p "test_install.py" -v

Skipped when no `codex` command is found. Set CODEX_BIN to use a specific one.
Nothing outside the temporary folders is touched, and no model is called.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import build_plugin  # noqa: E402

CODEX = os.environ.get("CODEX_BIN") or shutil.which("codex")
NAME = build_plugin.plugin_name()


@unittest.skipUnless(CODEX, "the codex command is not installed")
class InstallTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.home = tempfile.TemporaryDirectory()
        cls.env = dict(os.environ, CODEX_HOME=cls.home.name, PYTHONDONTWRITEBYTECODE="1")
        cls.added = cls.codex("plugin", "marketplace", "add", str(build_plugin.ROOT))
        cls.installed = cls.codex("plugin", "add", f"{NAME}@{NAME}")
        caches = sorted(Path(cls.home.name).glob(f"plugins/cache/*/{NAME}/*"))
        cls.cache = caches[0] if caches else None

    @classmethod
    def tearDownClass(cls):
        cls.home.cleanup()

    @classmethod
    def codex(cls, *args):
        return subprocess.run([CODEX, *args], capture_output=True, text=True, env=cls.env)

    def test_marketplace_and_plugin_install(self):
        self.assertEqual(self.added.returncode, 0, self.added.stdout + self.added.stderr)
        self.assertEqual(self.installed.returncode, 0, self.installed.stdout + self.installed.stderr)
        listing = self.codex("plugin", "list").stdout
        row = [line for line in listing.splitlines() if line.startswith(f"{NAME}@{NAME}")]
        self.assertEqual(len(row), 1, listing)
        self.assertIn("installed, enabled", row[0])
        self.assertIn(build_plugin.read_version(), row[0])

    def test_installed_copy_is_the_committed_package(self):
        self.assertIsNotNone(self.cache, "no installed copy found in the Codex home")
        problems = build_plugin.differences(
            build_plugin.snapshot(build_plugin.package_dir()), build_plugin.snapshot(self.cache)
        )
        self.assertEqual(problems, [])

    def test_installed_copy_exposes_every_skill(self):
        packaged = sorted(path.name for path in (build_plugin.package_dir() / "skills").iterdir() if path.is_dir())
        installed = sorted(path.parent.name for path in self.cache.glob("skills/*/SKILL.md"))
        self.assertEqual(installed, packaged)

    def test_setup_from_the_installed_copy_keeps_existing_guidance(self):
        with tempfile.TemporaryDirectory() as project:
            subprocess.run(["git", "init", "-q", project], check=True)
            guidance = Path(project) / "AGENTS.md"
            guidance.write_text("# My rules\n\nKeep this line.\n", encoding="utf-8")
            result = subprocess.run(
                [str(self.cache / "scripts" / f"{NAME}-setup"), "apply", "--root", project, "--confirmed"],
                capture_output=True, text=True, env=self.env,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(guidance.read_text(encoding="utf-8").startswith("# My rules\n\nKeep this line.\n"))
            self.assertTrue((Path(project) / f".{NAME}" / "config.yaml").is_file())


if __name__ == "__main__":
    unittest.main()
