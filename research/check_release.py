"""Rebuild in a scratch directory and compare the portable parts of the release."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from biohop.catalog import DATA, Catalog, records
from research.build import build


def verify(directory):
    expected, actual = Catalog(), Catalog(directory)
    expected.validate()
    actual.validate()
    for name in ("rules", "extended_rules", "references", "evidence", "candidates", "method"):
        if list(records(name)) != list(records(name, directory)):
            raise ValueError(f"{name}.csv is out of date. Run python -m research.build")
    # ETKDG pruning and SVD can differ across CPU builds. Catalog.validate checks
    # every pair, count and geometry summary against its own conformer ensemble.
    for rid, saved in expected.profiles.items():
        rebuilt = actual.profiles[rid]
        if saved["interpretation"] != rebuilt["interpretation"]:
            raise ValueError(f"{rid}: interpretation differs")
        for side in ("before", "after"):
            a, b = json.loads(saved[side]), json.loads(rebuilt[side])
            del a["conformers"], b["conformers"]
            if a != b:
                raise ValueError(f"{rid}: {side} features differ")
    for file in sorted(directory.glob("*.csv")):
        if file.read_bytes() != DATA.joinpath(file.name).read_bytes():
            print(f"{file.name}: numerical or serialization differences, portable checks passed")


if __name__ == "__main__":
    with TemporaryDirectory() as scratch:
        directory = Path(scratch)
        build(directory)
        verify(directory)
