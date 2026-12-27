"""Enumerate independent one-site edits while preserving every route."""

import json
from collections import defaultdict

from .chemistry import parse, transformations

COLUMNS = (
    "input_id",
    "input_smiles",
    "product_smiles",
    "rule_ids",
    "replacements",
    "atom_indices",
    "evidence_types",
    "reference_ids",
    "pharmacophore_changes",
    "validation_status",
    "directions",
)


def select(db, *, extended=False, reverse=False, category=None, evidence=None):
    if category and category not in {
        e["category"] for sources in db.evidence.values() for e in sources
    }:
        raise ValueError(f"unknown category: {category}")
    for key in sorted(db.rules):
        rule = db.rules[key]
        if rule["direction"] == "inferred_reverse" and not reverse:
            continue
        # Both filters must refer to the same observation in a merged direction.
        if any(
            (extended or e["evidence_type"] != "mmp")
            and (not category or e["category"] == category)
            and (not evidence or e["evidence_type"] == evidence)
            for e in db.evidence[key]
        ):
            yield rule


def enumerate_products(mol, rules):
    """Return unique isomeric product SMILES and all (rule, site) keys, plus failures."""
    routes = defaultdict(set)
    errors = []
    for rule in rules:
        rid = rule["rule_id"]
        failures = []
        try:
            for result, site in transformations(mol, rule["reaction_smarts"], failures=failures):
                routes[result].add((rid, site))
        except (ValueError, RuntimeError) as exc:
            failures.append(str(exc))
        errors.extend((rid, msg) for msg in sorted(set(failures)))
    return routes, errors


def provenance(db, rid, site):
    rule = db.rules[rid]
    diff = json.loads(db.profiles[rid]["comparison"])
    return (
        rid,
        [rule["source_name"], rule["target_name"]],
        site,
        [e["evidence_type"] for e in db.evidence[rid]],
        [e["reference_id"] for e in db.evidence[rid]],
        {k: diff[k] for k in ("shared", "lost", "gained", "charge_change", "aromatic_atom_change")},
        rule["validation_status"],
        rule["direction"],
    )


def generate(db, rules, input_id, text):
    routes, errors = enumerate_products(parse(text), rules)
    rows = []
    for result in sorted(routes):
        paths = [provenance(db, *key) for key in sorted(routes[result])]
        columns = [
            json.dumps(x, ensure_ascii=False, separators=(",", ":"))
            for x in zip(*paths, strict=True)
        ]
        rows.append((input_id, text, result, *columns))
    return rows, errors
