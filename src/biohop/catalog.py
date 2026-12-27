"""Offline CSV resources and integrity checks."""

import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from importlib.resources import files
from itertools import combinations
from pathlib import Path

from rdkit import RDConfig, rdBase

from .chemistry import parse, transformations

DATA = files("biohop").joinpath("data")


def records(name, directory=DATA):
    with directory.joinpath(name + ".csv").open(encoding="utf-8", newline="") as file:
        yield from csv.DictReader(file)


def index(rows, field):
    result = {}
    for row in rows:
        key = row[field]
        if not key or key in result:
            raise ValueError(f"empty or duplicate {field} {key}")
        result[key] = row
    return result


class Catalog:
    def __init__(self, directory=DATA):
        self.directory = directory
        self.rules = index(
            [*records("rules", directory), *records("extended_rules", directory)], "rule_id"
        )
        self.refs = index(records("references", directory), "reference_id")
        self.evidence = defaultdict(list)
        for row in records("evidence", directory):
            self.evidence[row["rule_id"]].append(row)
        self.profiles = index(records("pharmacophores", directory), "rule_id")

    def details(self, rule_id):
        citations = [{**e, "paper": self.refs[e["reference_id"]]} for e in self.evidence[rule_id]]
        profile = self.profiles[rule_id]
        comparisons = [
            {**c, "comparison": json.loads(c["comparison"])}
            for c in records("comparisons", self.directory)
            if rule_id in (c["rule_a"], c["rule_b"])
        ]
        return {
            "rule": self.rules[rule_id],
            "evidence": citations,
            "interpretation": profile["interpretation"],
            "pharmacophore": {k: json.loads(profile[k]) for k in ("before", "after", "comparison")},
            "comparisons": comparisons,
        }

    def check_rule(self, rid, r):
        profile = self.profiles[rid]
        diff = json.loads(profile["comparison"])
        changed = any(diff[k] for k in ("lost", "gained", "charge_change", "aromatic_atom_change"))
        status = "verified_with_changes" if changed else "verified"
        if not profile["interpretation"].strip() or r["validation_status"] != status:
            raise ValueError(f"{rid}: unreviewed profile")
        for e in self.evidence[rid]:
            ref = self.refs.get(e["reference_id"])
            if (
                not ref
                or not ref["url"]
                or not e["locator"]
                or not e["observation"]
                or e["relation"] != r["direction"]
            ):
                raise ValueError(f"{rid}: incomplete citation")
        pattern = r["reaction_smarts"]
        products = {s for s, _ in transformations(parse(r["example_input"]), pattern)}
        if r["example_output"] not in products or list(
            transformations(parse(r["negative_smiles"]), pattern)
        ):
            raise ValueError(f"{rid}: failed structural control")
        before, after = (json.loads(profile[k]) for k in ("before", "after"))
        n = int(r["attachment_count"])
        for side in (before, after):
            features = side["features"]
            if (
                Counter(f["family"] for f in features) != side["counts"]
                or any(len(f["bonds_to_anchors"]) != n for f in features)
                or [p[:2] for p in side["feature_pairs"]]
                != [list(p) for p in combinations(range(len(features)), 2)]
            ):
                raise ValueError(f"{rid}: inconsistent 2D features")
        validate_comparison(diff, before, after, n, rid)
        return after

    def validate(self):
        (method,) = records("method", self.directory)
        data = (Path(RDConfig.RDDataDir) / "BaseFeatures.fdef").read_bytes()
        if (
            method["rdkit"] != rdBase.rdkitVersion
            or hashlib.sha256(data).hexdigest() != method["features_sha256"]
        ):
            raise ValueError("RDKit or feature definition differs from the reviewed version")
        if (
            not self.rules
            or self.rules.keys() != self.profiles.keys()
            or self.rules.keys() != self.evidence.keys()
        ):
            raise ValueError("missing or orphaned profile or evidence")
        groups = defaultdict(list)
        pairs = defaultdict(list)
        targets = {}
        for rid, r in self.rules.items():
            pairs[r["pair_id"]].append(r)
            groups[r["example_input"], r["attachment_count"]].append(rid)
            targets[rid] = self.check_rule(rid, r)
        for key, block in pairs.items():
            if (
                len(block) != 2
                or block[0]["example_input"] != block[1]["example_output"]
                or block[0]["example_output"] != block[1]["example_input"]
            ):
                raise ValueError(f"{key}: inconsistent pair")
        seen = set()
        for entry in records("comparisons", self.directory):
            a, b = entry["rule_a"], entry["rule_b"]
            pair = tuple(sorted((a, b)))
            if (
                pair in seen
                or self.rules[a]["example_input"] != entry["example_input"]
                or self.rules[b]["example_input"] != entry["example_input"]
            ):
                raise ValueError(f"invalid comparison {pair}")
            validate_comparison(
                json.loads(entry["comparison"]),
                targets[a],
                targets[b],
                int(self.rules[a]["attachment_count"]),
                pair,
            )
            seen.add(pair)
        expected = {c for group in groups.values() for c in combinations(sorted(group), 2)}
        if seen != expected:
            raise ValueError(f"incomplete alternative comparisons: {list(expected - seen)[:4]}")
        return {
            "pairs": len(pairs),
            "rules": len(self.rules),
            "comparisons": len(seen),
            "references": len({r["doi"].lower() or r["url"] for r in self.refs.values()}),
        }


def validate_comparison(diff, before, after, n, label):
    left, right = Counter(before["counts"]), Counter(after["counts"])
    if (
        diff["shared"] != left & right
        or diff["lost"] != left - right
        or diff["gained"] != right - left
        or diff["charge_change"] != after["charge"] - before["charge"]
        or diff["aromatic_atom_change"] != after["aromatic_atoms"] - before["aromatic_atoms"]
    ):
        raise ValueError(f"{label}: inconsistent feature comparison")
    if (
        diff["geometry"] != "aligned"
        or diff["conformer_pairs"] <= 0
        or diff["conformer_pairs"] != before["conformers"] * after["conformers"]
        or diff["alignment_count"] != diff["conformer_pairs"] * (2 if n == 1 else 1)
        or len(diff["exit_angles_deg"]) != n
        or diff["feature_rmsd_A"].keys() != diff["shared"].keys()
    ):
        raise ValueError(f"{label}: missing 3D comparison")
    for low, median in [
        diff["cap_rmsd_A"],
        *diff["exit_angles_deg"],
        *diff["feature_rmsd_A"].values(),
    ]:
        if not (0 <= low <= median and math.isfinite(median)):
            raise ValueError(f"{label}: invalid 3D statistics")
