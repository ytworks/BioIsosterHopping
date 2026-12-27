# BioIsosterHopping

## Start here

Read [PROGRESS.md](PROGRESS.md) first, then the relevant [plan](docs/plans/).
Before a substantial change, write a [dated plan](docs/plans/README.md).
Follow the [progress log rules](.claude/rules/progress-log.md) when the plan,
results or open issues change.

## Tests

- Test observable behavior. Each test should guard against a concrete regression.
- Reproduce a bug with a failing test before fixing it.
- Keep tests deterministic. Use fixed seeds where needed and avoid pass criteria
  based on elapsed time or machine load.

## Before committing

Update the plan and progress log as needed. Run both commands from the repository
root and check each exit status directly. The harness uses only the Python 3.9+
standard library.

```sh
python3 scripts/check_progress_size.py
python3 -m unittest discover -s tests -v
```

Keep commits small. Describe the change in the pull request, including what you
verified, how you verified it and any checks you skipped. Check CI and review
comments after each push.
