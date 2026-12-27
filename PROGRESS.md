# BioIsosterHopping progress

## Product

BioIsosterHopping enumerates single-site replacements from SMILES with RDKit.
Its primary dataset links directed rules to evidence and to 2D and 3D
pharmacophore comparisons. See the [plan](docs/plans/2026-12-27-biohop.md).

## Current Status

The discovery snapshot covers 26 Europe PMC topics plus PubMed, Crossref and
OpenAlex. Draft PR #2 has an offline catalog, single-site enumeration and
a CLI. The 264-pair build passed the structural controls and 2,232 comparisons.
External examples matched in 8/12 cases by default and 10/12 with optional
observations. Distribution checks are in progress.

The progress check and five unit tests passed locally with Python 3.9.6.
The SessionStart command was tested in a shell outside Claude Code.
[CI](.github/workflows/ci.yml) runs the checker and tests on pull requests
and pushes to main.

## Change Log

### 2026-12-27 — Record and reproduce literature examples

All six known controls matched. In the extended evaluation, the imine anchor
and 2H tautomer stayed unmatched. Two examples informed the E/Z fix.
See `benchmarks/README.md` and `benchmarks/results.csv`.

### 2026-12-27 — Follow up on primary comparisons

Added four tert-butyl substitutions and four optional acid comparisons.
Corrected the N-methyl group in RG067 against Scheme 7 in RGR12. See
`research/rings/survey.md` and `research/acid/survey.md`.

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
