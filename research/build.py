"""Build the versioned, offline CSV distribution from reviewed fragment pairs."""

import argparse
import csv
import hashlib
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from rdkit import Chem, rdBase

from biohop.catalog import CAP_TIE_TOLERANCE_A, EVIDENCE_PRIORITY
from biohop.chemistry import parse, smiles, transformations
from biohop.fragments import direction_key, fragment
from research.pharmacophores import DEFINITION, MAX_CONFS, SEED, compare, describe, packed
from research.templates import ARYL, template

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT.parent / "src/biohop/data"


def read(name):
    for path in sorted(ROOT.glob("*/" + name + ".csv")):
        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                if None in row or None in row.values():
                    raise ValueError(f"malformed row in {path}: {row}")
                yield row


def write(directory, name, rows, fields=None):
    with (directory / (name + ".csv")).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields or list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def negative(text):
    """Use the same motif on non-carbon caps to challenge reverse context checks."""
    mol, _ = fragment(text)
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum() == 0:
            atom.SetAtomMapNum(0)
            atom.SetAtomicNum(7)
            atom.SetNumExplicitHs(2)
    Chem.SanitizeMol(mol)
    return smiles(mol)


def context(row):
    return "aromatic carbon" if row["category"] in ARYL else "neutral carbon"


def direction(row, reverse, pair_id, record_id):
    left, right = row["left"], row["right"]
    source, target = row["source_name"], row["target_name"]
    if reverse:
        left, right = right, left
        source, target = target, source
    aryl = row["category"] in ARYL
    pattern, parent, expected, n = template(left, right, aryl)
    negative_smiles = negative(left) if reverse else row["negative_smiles"]
    if list(transformations(parse(negative_smiles), pattern)):
        raise ValueError(f"{pair_id}: negative control matched: {negative_smiles}")
    a, b = describe(left), describe(right)
    diff = compare(a, b)
    if not row["rationale"].strip() or diff["geometry"] != "aligned":
        raise ValueError(f"Unreviewed change in {pair_id}")
    rule_id = record_id + ("-R" if reverse else "-F")
    profile = {
        "rule_id": rule_id,
        "before": packed(a.profile),
        "after": packed(b.profile),
        "comparison": packed(diff),
        "interpretation": ("Read the forward interpretation in reverse. " if reverse else "")
        + row["rationale"],
    }
    changed = any(diff[k] for k in ("lost", "gained", "charge_change", "aromatic_atom_change"))
    rule = {
        "rule_id": rule_id,
        "pair_id": pair_id,
        "category": row["category"],
        "source_name": source,
        "target_name": target,
        "source_fragment": left,
        "target_fragment": right,
        "source_smarts": pattern.split(">>")[0],
        "reaction_smarts": pattern,
        "attachment_count": n,
        "context": context(row),
        "exclusions": "ring cuts, acyl/imine anchors, extra branches on replaced atoms",
        "direction": "inferred_reverse" if reverse else "reported",
        "evidence_type": row["evidence_type"],
        "example_input": parent,
        "example_output": expected,
        "negative_smiles": negative_smiles,
        "validation_status": "verified_with_changes" if changed else "verified",
    }
    return rule, profile


def key(text):
    return smiles(fragment(text)[0])


def build(directory):
    rows = sorted(read("pairs"), key=lambda r: r["pair_id"])
    if not rows:
        raise ValueError("at least one source pair is required")
    references = sorted(read("references"), key=lambda r: r["reference_id"])
    ref_ids = {row["reference_id"] for row in references}
    if len(ref_ids) != len(references) or len(rows) != len({r["pair_id"] for r in rows}):
        raise ValueError("duplicate source ID")
    groups = defaultdict(list)
    candidates = []
    for row in rows:
        if row["reference_id"] not in ref_ids or not all(row.values()):
            raise ValueError(row)
        groups[direction_key(row["left"], row["right"], context(row))].append(row)
        candidates.append(
            {
                "candidate": row["pair_id"],
                "reference_id": row["reference_id"],
                "reason": row["source_name"] + " to " + row["target_name"],
                "decision": "accepted",
            }
        )
    candidates.extend(read("pending"))
    rules, profiles, evidence = [], [], []
    by_source = defaultdict(list)
    for sources in groups.values():
        # The smallest source ID names the direction independently of evidence rank.
        record_id = min(r["pair_id"] for r in sources)
        sources.sort(key=lambda r: (EVIDENCE_PRIORITY.index(r["evidence_type"]), r["pair_id"]))
        row = sources[0]
        inverse = direction_key(row["right"], row["left"], context(row))
        # Different citations and directions of the same pair retain a shared ID.
        pair = min(x["pair_id"] for x in sources + groups.get(inverse, []))
        for reverse in (False, True):
            if reverse and inverse in groups:
                continue
            rule, profile = direction(row, reverse, pair, record_id)
            rules.append(rule)
            profiles.append(profile)
            by_source[rule["example_input"]].append(rule)
            for source in sources:
                evidence.append(
                    {
                        "rule_id": rule["rule_id"],
                        "record_id": source["pair_id"],
                        "relation": "inferred_reverse" if reverse else "reported",
                        **{
                            k: source[k]
                            for k in (
                                "reference_id",
                                "evidence_type",
                                "locator",
                                "observation",
                                "category",
                                "rationale",
                            )
                        },
                    }
                )
    comparisons = []
    for parent, options in by_source.items():
        for u, v in combinations(options, 2):
            if u["attachment_count"] != v["attachment_count"] or key(u["source_fragment"]) != key(
                v["source_fragment"]
            ):
                continue
            diff = compare(describe(u["target_fragment"]), describe(v["target_fragment"]))
            comparisons.append(
                {
                    "example_input": parent,
                    "rule_a": u["rule_id"],
                    "rule_b": v["rule_id"],
                    "comparison": packed(diff),
                }
            )
    directory.mkdir(parents=True, exist_ok=True)
    write(directory, "references", references)
    write(directory, "candidates", candidates)
    write(directory, "evidence", evidence)
    fields = list(rules[0])
    write(directory, "rules", [r for r in rules if r["evidence_type"] != "mmp"], fields)
    write(directory, "extended_rules", [r for r in rules if r["evidence_type"] == "mmp"], fields)
    write(directory, "pharmacophores", profiles)
    write(
        directory, "comparisons", comparisons, ["example_input", "rule_a", "rule_b", "comparison"]
    )
    write(
        directory,
        "method",
        [
            {
                "rdkit": rdBase.rdkitVersion,
                "features": DEFINITION.name,
                "features_sha256": hashlib.sha256(DEFINITION.read_bytes()).hexdigest(),
                "seed": SEED,
                "max_conformers": MAX_CONFS,
                "fit": "proper rotations, both phenyl mappings for one cap or ties, best fit otherwise",
                "cap_tie_tolerance_A": CAP_TIE_TOLERANCE_A,
                "distance_summary": "minimum,median",
            }
        ],
    )
    print(
        f"{len(references)} references, {len(rows)} records, {len({r['pair_id'] for r in rules})} pairs, "
        f"{len(rules)} rules, {len(comparisons)} comparisons"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    build(parser.parse_args().output)
