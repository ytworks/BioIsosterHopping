### 2026-12-27 — Account for phenyl symmetry during alignment

Changing the cap atom order affected the apparent movement of donors. The fit
now considers both equivalent orientations. See `checks/test_pharmacophores.py`.

### 2026-12-27 — Add CLI and keep edit failures local

An edit beside an alkene could erase E/Z geometry and prevent further matches.
Mapped stereo references and separate diagnostics now protect other sites.
See `checks/test_generate.py` and `checks/test_cli.py`.

### 2026-12-27 — Test mapped substitutions and compare local features

The build checks both directions against independently assembled structures.
The 3D fit uses the common caps to measure movement of the local features.
See `research/templates.py` and `research/pharmacophores.py`.

### 2026-12-27 — Start the literature and database work

Record evidence and pharmacophore differences before building the offline CLI.
See `docs/plans/2026-12-27-biohop.md`.

### 2026-12-27 — Check the progress log at session start and in CI

The SessionStart hook warns about layout and size violations so work can
continue. CI runs the same checker in strict mode. This completes
`docs/plans/2026-12-27-development-harness.md`.

### 2026-12-27 — Start the development harness

Added shared instructions and a progress log so contributors, Claude Code and
Codex can resume work from the same plan in `docs/plans/2026-12-27-development-harness.md`.
