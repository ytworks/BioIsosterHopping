"""Re-run the published structural comparisons with the normal generation API."""

import csv
import json
from pathlib import Path

from biohop.catalog import Catalog, records
from biohop.chemistry import parse, smiles
from biohop.generate import COLUMNS, generate, select

HERE = Path(__file__).resolve().parent
DATASETS = ("heldout", "acid")
MODES = ("default", "extended")


def assess(db, rules, case):
    """Require both the canonical isomeric structure and its generating rule."""
    rid = case["rule_id"]
    expected = smiles(parse(case["expected"]))
    rows, errors = generate(db, rules, case["case_id"], case["parent"])
    products = []
    for row in rows:
        item = dict(zip(COLUMNS, row, strict=True))
        if rid in json.loads(item["rule_ids"]):
            products.append(item["product_smiles"])

    reason = ""
    if expected not in products:
        if not any(r["rule_id"] == rid for r in rules):
            reason = "rule_disabled"
        elif any(key == rid for key, _ in errors):
            reason = "generation_error"
        elif products:
            reason = "different_structure"
        else:
            reason = "no_product"
    return {
        "case_id": case["case_id"],
        "rule_id": rid,
        "expected": expected,
        "matched": int(expected in products),
        "miss_reason": reason,
        "rule_products": json.dumps(products, separators=(",", ":")),
        "errors": json.dumps(errors, separators=(",", ":")),
    }


def evaluate(db):
    for mode in MODES:
        rules = list(select(db, extended=mode == "extended", reverse=False))
        for dataset in DATASETS:
            for case in records(dataset, HERE):
                if case["rule_id"] not in db.rules:
                    raise ValueError(f"Unknown benchmark rule {case['rule_id']}")
                yield {"dataset": dataset, "mode": mode, **assess(db, rules, case)}


def main(output=HERE / "results.csv"):
    rows = list(evaluate(Catalog()))
    with output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for dataset in DATASETS:
        for mode in MODES:
            block = [r for r in rows if r["dataset"] == dataset and r["mode"] == mode]
            print(f"{dataset} {mode} {sum(r['matched'] for r in block)}/{len(block)}")


if __name__ == "__main__":
    main()
