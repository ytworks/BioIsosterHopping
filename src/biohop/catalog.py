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
from .fragments import direction_key

DATA = files("biohop").joinpath("data")
LEGACY_IDS = {"LK009-R": "LK009-F", "LK075-R": "LK075-F"}
EVIDENCE_PRIORITY = ("activity", "property", "literature", "mmp")
CAP_TIE_TOLERANCE_A = 0.0001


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
        self._changes = {}

    def changes(self, rule_id):
        """Parse each rule's exported feature summary once per batch catalog."""
        if rule_id not in self._changes:
            diff = json.loads(self.profiles[rule_id]["comparison"])
            keys = ("shared", "lost", "gained", "charge_change", "aromatic_atom_change")
            self._changes[rule_id] = {key: diff[key] for key in keys}
        return self._changes[rule_id]

    def details(self, rule_id):
        requested = rule_id
        rule_id = LEGACY_IDS.get(requested, requested)
        profile = self.profiles[rule_id]
        citations = [{**e, "paper": self.refs[e["reference_id"]]} for e in self.evidence[rule_id]]
        comparisons = [
            {**c, "comparison": json.loads(c["comparison"])}
            for c in records("comparisons", self.directory)
            if rule_id in (c["rule_a"], c["rule_b"])
        ]
        return {
            **({"requested_rule_id": requested} if requested != rule_id else {}),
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
        sources = self.evidence[rid]
        primary = min(
            sources, key=lambda e: (EVIDENCE_PRIORITY.index(e["evidence_type"]), e["record_id"])
        )
        if any(r[field] != primary[field] for field in ("category", "evidence_type")):
            raise ValueError(f"{rid}: inconsistent primary source")
        for e in sources:
            ref = self.refs.get(e["reference_id"])
            if (
                not ref
                or not ref["url"]
                or not e["locator"]
                or not e["observation"]
                or not e["category"]
                or not e["rationale"]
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
        if float(method["cap_tie_tolerance_A"]) != CAP_TIE_TOLERANCE_A:
            raise ValueError("incorrect cap alignment tolerance")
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
        directions = {}
        targets = {}
        for rid, r in self.rules.items():
            key = direction_key(r["source_fragment"], r["target_fragment"], r["context"])
            if key in directions:
                raise ValueError(f"{rid}: duplicate direction of {directions[key]}")
            directions[key] = rid
            pairs[r["pair_id"]].append(r)
            groups[r["example_input"], r["attachment_count"]].append(rid)
            targets[rid] = self.check_rule(rid, r)
        for key, block in pairs.items():
            first = block[0]
            inverse = direction_key(
                first["target_fragment"], first["source_fragment"], first["context"]
            )
            other_id = directions.get(inverse)
            if other_id == first["rule_id"]:
                # Only a self-inverse reported template may form a singleton.
                back = transformations(parse(first["example_output"]), first["reaction_smarts"])
                if (
                    len(block) != 1
                    or first["direction"] != "reported"
                    or first["example_input"] not in {s for s, _ in back}
                ):
                    raise ValueError(f"{key}: invalid self-inverse rule")
            elif (
                len(block) != 2
                or other_id != block[1]["rule_id"]
                or first["example_input"] != block[1]["example_output"]
                or first["example_output"] != block[1]["example_input"]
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
    pairs = diff["conformer_pairs"]
    ties = diff["tie_count"]
    if (
        diff["geometry"] != "aligned"
        or pairs <= 0
        or pairs != before["conformers"] * after["conformers"]
        or type(ties) is not int
        or not 0 <= ties <= (0 if n == 1 else pairs)
        or diff["alignment_count"] != (2 * pairs if n == 1 else pairs + ties)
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
