# Testing the Codex edition

Everything here runs from the repository root. None of it calls a model.

## Package checks

```bash
python3 scripts/codex/build_plugin.py --check
python3 scripts/codex/lint_plugin.py --verbose
python3 -m unittest discover -s scripts/codex/tests -p "test_codex.py" -v
```

- **Build check.** Rebuilds the package from `codex-source/` in a scratch
  folder and compares it with `plugins/hollin/`, byte for byte and including
  the executable bit. It fails when the package was edited by hand or the
  source changed without a rebuild.
- **Linter.** Eight structural checks: the build check, the manifest, the
  marketplace entry, the skills, the hook commands, the helper scripts,
  relative links, and the old project name.
- **Tests.** The build and linter logic, plus the setup helpers run against a
  throwaway Git repository: the plan writes nothing, apply needs confirmation,
  apply creates only what the plan declared, existing `AGENTS.md` text is kept,
  a second apply changes nothing, agent files are valid TOML and are only
  written when confirmed, removed agents go to a recovery folder, and the
  `config.toml` merge keeps existing settings.

The helper tests need Python 3.11 or newer.

## Install test

With the Codex CLI on your `PATH` (CI pins 0.174.0):

```bash
python3 -m unittest discover -s scripts/codex/tests -p "test_install.py" -v
```

This uses a temporary `CODEX_HOME`. It does not change your installed plugins.
It adds this repository as a marketplace, installs the plugin, and checks that
it is listed as installed and enabled, that the installed copy equals the
committed package, that every skill is present, and that setup run from the
installed copy keeps existing `AGENTS.md` text. The tests are skipped when no
`codex` command is found. Set `CODEX_BIN` to use a specific one.

## Iterating on a local install

Codex caches an installed plugin by version. To make a rebuilt package count as
new, stamp build metadata onto the version:

```bash
python3 scripts/codex/build_plugin.py --cachebuster dev1
codex plugin remove hollin@hollin
codex plugin add hollin@hollin
```

Increase only the cachebuster (`dev2`, `dev3`, and so on), and start a new
session after every reinstall. Never edit the installed cache. Before
committing, rebuild without the cachebuster:

```bash
python3 scripts/codex/build_plugin.py
```

## What is not covered

- **Model behavior.** No test runs a workflow through a model. The preview's
  model contracts and release scenarios were exercised with tooling that is not
  in this repository. See the [release checklist](../releases/codex-preview-checklist.md).
- **Hooks.** The linter checks that every hook command exists and is
  executable. It does not run the hooks.
- **Configuration commands.** `hollin-config` needs `ruamel.yaml` 0.18.x and is
  not exercised by these tests.
