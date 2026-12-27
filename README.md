# BioIsosterHopping

[日本語](README.ja.md) · [Rule CSVs](src/biohop/data/) · [Literature survey](research/README.md) · [Structural benchmarks](benchmarks/README.md)

`biohop` takes a SMILES string or a CSV of molecules and enumerates one replacement
at a time with RDKit. Each unique product carries the affected atoms, rule IDs,
references and local pharmacophore differences. The installed CLI works offline.

## Try it

Use Python 3.12 and uv from the repository root. The lockfile pins RDKit 2026.09.3.

```sh
uv sync --locked
uv run --locked biohop validate
uv run --locked biohop generate --smiles 'O=C(O)c1ccccc1' --category acid -o products.csv
uv run --locked biohop rules show AC015-F
```

The example produces 26 candidates for benzoic acid in the default acid category.
One is `c1ccc(-c2nnn[nH]2)cc1`. Rule `AC015-F` replaces atoms 0, 1 and 2 with a
1H-tetrazol-5-yl group. Its source compares a [phenylpropionic acid series](https://doi.org/10.1021/acs.jmedchem.5b01963).
The CLI generalizes that comparison to other structures. It makes no prediction
of activity, permeability or synthetic feasibility.

For an existing Python 3.12 environment, install with `python -m pip install .`.
RDKit brings in NumPy. Only the development environment pins NumPy and
installs SciPy to rebuild the pharmacophore data.
The remaining examples use `biohop` on PATH. With uv, prefix it with `uv run --locked`.

```sh
biohop generate --input examples/molecules.csv -o products.csv --report issues.csv
biohop rules list --category amide
biohop rules list --extended --evidence mmp
biohop generate --smiles 'Cc1nnn[nH]1' --category acid --reverse
```

The Docker image needs network access during the initial build. The following
run writes the CSV to the host through stdout.

```sh
docker build -t biohop:dev .
docker run --rm --network none biohop:dev generate --smiles 'CC(=O)O' > products.csv
```

## Choose a rule set

There are **265 distinct pairs**. Grouped by primary evidence, the 239 default
directions comprise 61 activity comparisons, 87 property comparisons and
91 literature proposals or precedents. Reported comparisons include losses of
activity and indirect evidence. One pair was reported in both directions.

| Selection for `generate` or `rules list` | Directed rules | Scope |
| --- | ---: | --- |
| Default | 239 | Reported directions in the main table |
| `--extended` | 266 | Includes 27 matched molecular pair observations |
| `--reverse` | 474 | Adds inferred reverses of the main table |
| `--extended --reverse` | 528 | All distinct directions |

Use `--category` for one category, such as `acid`, `amide`, `arene` or
`saturated_ring`. Use `--evidence` for `activity`, `property`, `literature` or
`mmp`. Filters narrow the selected set, so use `--extended` with `--evidence mmp`.
Reverse rules retain the original evidence and mark the inferred direction.

`rules list` keeps the primary `category` and `evidence_type` alongside JSON
arrays of all `categories` and `evidence_types`. Primary evidence is chosen in
the order activity, property, literature, MMP, then by source record ID.
Filters match individual sources, so both criteria must hold in one record.
`FG022-F` has both a basic/activity source and a thiourea/literature source.
Thus `--evidence literature` returns 92 rules, including one whose primary
evidence is activity. `rules show` preserves both sources and their rationales.

Two transformations are their own inverse. `LK009-F` and `LK075-F` each work
in both directions by swapping the two attachment labels. For older results,
`rules show LK009-R` and `rules show LK075-R` return the corresponding `-F`
record and preserve the requested ID in `requested_rule_id`.

## Read the output

- Pass either `--smiles` or `--input`. A [UTF-8 batch file](examples/molecules.csv)
  needs `id,smiles` columns. Both values are trimmed. Use a distinct ID for each molecule.
- Each input row is processed separately. Every edit starts from the parent.
  Products are canonical isomeric SMILES, deduplicated and sorted within each input.
  After `input_id,input_smiles,product_smiles`, all CSV fields contain JSON arrays.
  The same index in each array describes one rule and site. Equivalent sites are
  preserved. `atom_indices` are zero-based RDKit indices after ordinary H removal.
- Use a single connected molecule without atom maps, radicals, dummy atoms, CXSMILES
  or trailing names. The CLI keeps the supplied charge state and tautomer. A local
  rule may change charge. A tetrahedral or E/Z label can disappear when the edit
  makes two substituents equivalent. Other or uncertain losses of stereochemistry
  and isotopes on removed atoms cause a rejected edit. Unspecified stereo stays unspecified.
- Rules have one to three single-bond attachments to neutral carbon. Some require
  aromatic carbon. A cut through a ring, an extra branch in the replaced part or
  an anchor double-bonded to O, S or N is outside the supported context.
- By default products go to stdout and diagnostics to stderr. With `-o products.csv`,
  diagnostics go to `products.issues.csv`. Use `--report PATH` to override it.
  Output files are overwritten. Exit 0 includes `no_match`. Exit 1 means
  `invalid_input` or `rejected_edit`, with successful results retained.
  Exit 2 indicates an argument, file or catalog error.

## Evidence and checks

[Main rules](src/biohop/data/rules.csv) and [extended rules](src/biohop/data/extended_rules.csv)
join to [evidence](src/biohop/data/evidence.csv) by `rule_id` and to
[references](src/biohop/data/references.csv) by `reference_id`.
The search sampled four bibliographic services and followed citations by topic.
The release uses 78 distinct publications as rule evidence. The bibliography
also includes background and deferred work. See the [candidate decisions](src/biohop/data/candidates.csv).

`biohop rules show AC015-F` returns evidence, feature profiles and all comparisons
with other replacements of the same source, including optional directions.
[Before/after profiles](src/biohop/data/pharmacophores.csv) and
[2,232 alternative comparisons](src/biohop/data/comparisons.csv) use capped probes.
These are precomputed examples. They do not describe the input molecule's bound pose.
See the [calculation details and limitations](docs/pharmacophores.md).

In [12 examples from separate sources](benchmarks/heldout.csv), the expected
structure and rule matched in 8 cases by default and 10 with `--extended`.
Two cases informed a stereo fix. The results are a regression benchmark.
The imine anchor and a 2H tautomer remain unmatched. All six known controls
matched. See [individual outcomes](benchmarks/results.csv).

## Build and test

```sh
uv sync --locked
uv run --locked python -m research.check_release
uv run --locked python -m benchmarks.evaluate
uv run --locked python -m pytest -q
```

Edit the source tables under [research](research/), then run
`uv run --locked python -m research.build` to replace the packaged CSVs.
`research.check_release` uses a temporary directory. Only the optional
`research.discover` search script queries external services.
Read the [development guide](CLAUDE.md) before contributing.

The code is distributed under [Apache 2.0](LICENSE).
The [survey](research/README.md) documents source material and reuse conditions.
