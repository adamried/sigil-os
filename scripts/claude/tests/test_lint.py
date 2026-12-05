"""Tests for the Claude plugin linter.

    python3 -m unittest discover -s scripts/claude/tests -v
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lint_plugin  # noqa: E402

SCHEMA = {
    "required": ["name", "description", "tools"],
    "additionalProperties": False,
    "properties": {
        "name": {"type": "string", "pattern": "^[a-z-]+$"},
        "description": {"type": "string", "minLength": 20},
        "category": {"type": "string", "enum": ["qa", "design"]},
        "chainable": {"type": "boolean"},
        "tools": {"type": ["string", "array"], "items": {"type": "string"}},
    },
}
GOOD = {"name": "qa-check", "description": "Checks the work against the criteria.", "tools": "Read, Grep"}


class PluginTests(unittest.TestCase):
    def test_the_plugin_passes_every_check(self):
        errors, passed = lint_plugin.lint()
        self.assertEqual(errors, [])
        self.assertEqual(len(passed), 10)


class SchemaTests(unittest.TestCase):
    def problems(self, **changes):
        data = dict(GOOD, **changes)
        return lint_plugin.schema_problems({k: v for k, v in data.items() if v is not None}, SCHEMA)

    def test_a_valid_skill_has_no_problems(self):
        self.assertEqual(self.problems(), [])
        self.assertEqual(self.problems(tools=[]), [])

    def test_a_missing_required_key_is_reported(self):
        self.assertEqual(self.problems(tools=None), ["missing tools"])

    def test_an_unknown_key_is_reported(self):
        self.assertEqual(self.problems(colour="red"), ["unknown key colour"])

    def test_wrong_types_formats_and_values_are_reported(self):
        self.assertEqual(self.problems(tools=3), ["tools: expected string or array"])
        self.assertEqual(self.problems(chainable="yes"), ["chainable: expected boolean"])
        self.assertIn("wrong format", self.problems(name="QA Check")[0])
        self.assertIn("not one of the allowed values", self.problems(category="cooking")[0])
        self.assertIn("shorter than 20", self.problems(description="Too short")[0])
        self.assertEqual(self.problems(tools=["Read", 3]), ["tools: every item must be text"])


class ReaderTests(unittest.TestCase):
    def write(self, text):
        handle = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8")
        handle.write(text)
        handle.close()
        self.addCleanup(Path(handle.name).unlink)
        return Path(handle.name)

    def test_loose_reader_accepts_argument_hints_that_are_not_yaml(self):
        path = self.write('---\ndescription: Start a build\nargument-hint: ["description" | continue | status]\n---\nBody\n')
        fields = lint_plugin.read_loose_frontmatter(path)
        self.assertEqual(fields["description"], "Start a build")
        self.assertEqual(fields["argument-hint"], '["description" | continue | status]')

    def test_files_without_frontmatter_return_nothing(self):
        path = self.write("# Just a heading\n")
        self.assertIsNone(lint_plugin.read_loose_frontmatter(path))
        self.assertIsNone(lint_plugin.read_frontmatter(path))

    def test_a_reference_note_in_brackets_is_ignored(self):
        self.assertEqual(lint_plugin.reference_name("constitution-writer (conditional)"), "constitution-writer")
        self.assertEqual(lint_plugin.reference_name("qa-fixer"), "qa-fixer")


class LinkTests(unittest.TestCase):
    def test_links_are_checked_outside_code_blocks(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            (root / "plugin" / "skills").mkdir(parents=True)
            (root / "docs").mkdir()
            (root / "docs" / "guide.md").write_text("# Guide\n", encoding="utf-8")
            (root / "plugin" / "skills" / "other.md").write_text("# Other\n", encoding="utf-8")
            (root / "plugin" / "skills" / "page.md").write_text(
                "[same folder](other.md) [from the root](/docs/guide.md) [web](https://example.com) [anchor](#top)\n"
                "[gone](missing.md)\n"
                "```\n[in code](also-missing.md)\n```\n",
                encoding="utf-8",
            )
            problems = lint_plugin.link_problems(root / "plugin", root)
            self.assertEqual(problems, ["plugin/skills/page.md:2: missing missing.md"])


if __name__ == "__main__":
    unittest.main()
