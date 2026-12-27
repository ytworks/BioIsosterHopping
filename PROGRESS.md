# BioIsosterHopping progress

## Product

Product requirements and the application stack are still open.

## Current Status

The [development harness](docs/plans/2026-12-27-development-harness.md) is in place.
Application development has yet to begin.

The progress check and five unit tests passed locally with Python 3.9.6.
The SessionStart command was tested in a shell outside Claude Code.
[CI](.github/workflows/ci.yml) runs the checker and tests on pull requests
and pushes to main.

## Change Log

### 2026-12-27 — Check the progress log at session start and in CI

The SessionStart hook warns about layout and size violations so work can
continue. CI runs the same checker in strict mode. This completes
`docs/plans/2026-12-27-development-harness.md`.

### 2026-12-27 — Start the development harness

Added shared instructions and a progress log so contributors, Claude Code and
Codex can resume work from the same plan in `docs/plans/2026-12-27-development-harness.md`.
