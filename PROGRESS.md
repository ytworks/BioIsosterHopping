# BioIsosterHopping progress

## Product

BioIsosterHopping enumerates single-site replacements from SMILES with RDKit.
Its primary dataset links directed rules to evidence and to 2D and 3D
pharmacophore comparisons. See the [plan](docs/plans/2026-12-27-biohop.md).

## Current Status

The [review fixes](docs/plans/2026-12-27-review.md) are in progress. Two self-inverse
templates now each have one ID for enumeration. Edits that make substituents
equivalent can remove redundant tetrahedral and E/Z labels. Searches now
match each source's own category and evidence type. Counting both cap fits
within 0.0001 Å changed 11 alternative comparisons and no rule profiles' statistics.

The first release is implemented in [draft PR #2](https://github.com/ytworks/BioIsosterHopping/pull/2).
The [survey](research/README.md) covers 26 Europe PMC topics plus PubMed,
Crossref, OpenAlex and targeted citation follow-up. The catalog draws on
78 publications for 265 distinct pairs. It includes 239 default directions,
27 optional MMP directions and 262 inferred reverses. The review is bounded.
There are 26 pending candidates and 14 explicit exclusions.

Structural controls, 528 before/after profiles and 2,232 comparisons passed.
External examples matched in 8/12 cases by default and 10/12 with optional
observations. See the [benchmark limitations](benchmarks/README.md).
The harness, lint, pytest, a scratch rebuild, a wheel in a clean Python 3.12
environment and offline Docker runs passed locally. [CI](.github/workflows/ci.yml)
also checks a Linux rebuild and an installed wheel. Activity and synthetic
feasibility have not been assessed.

## Change Log

### 2026-12-27 — Reproduce eight review findings

Confirmed duplicate reverse routes, rejected symmetric products and lost
source categories in PR #2. See `docs/plans/2026-12-27-review.md`.

### 2026-12-27 — Complete the CLI and catalog release checks

Rebuilt all CSVs, validated the packaged CLI outside the checkout and tested
Docker with networking disabled. Documented usage and the limits of the
comparisons in `README.ja.md` and `docs/pharmacophores.md`.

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
