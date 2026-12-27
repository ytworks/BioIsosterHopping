# BioIsosterHopping progress

## Product

BioIsosterHopping enumerates single-site replacements from SMILES with RDKit.
Its primary dataset links directed rules to evidence and to 2D and 3D
pharmacophore comparisons. See the [plan](docs/plans/2026-12-27-biohop.md).

## Current Status

The discovery snapshot covers 26 Europe PMC topics plus PubMed, Crossref and
OpenAlex. An initial build reproduced 242 unique pairs and computed 2,077
comparisons on capped examples. Curation and review continue in Draft PR #2.

The progress check and five unit tests passed locally with Python 3.9.6.
The SessionStart command was tested in a shell outside Claude Code.
[CI](.github/workflows/ci.yml) runs the checker and tests on pull requests
and pushes to main.

## Change Log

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
