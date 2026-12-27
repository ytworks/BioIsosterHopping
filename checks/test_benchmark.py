import json

from benchmarks.evaluate import HERE, assess, main
from biohop.catalog import Catalog, records
from biohop.generate import select


def test_holdout_dois_are_disjoint_and_controls_have_evidence():
    db = Catalog()
    catalog_dois = {ref["doi"].casefold() for ref in db.refs.values()}
    for case in records("heldout", HERE):
        assert case["doi"] and case["doi"].casefold() not in catalog_dois
    for case in records("acid", HERE):
        assert case["doi"] in {
            db.refs[e["reference_id"]]["doi"] for e in db.evidence[case["rule_id"]]
        }


def test_matching_a_product_under_another_rule_does_not_count():
    db = Catalog()
    rules = list(select(db))
    case = next(records("acid", HERE))
    assert assess(db, rules, case)["matched"]
    assert not assess(db, rules, {**case, "rule_id": "AC015-F"})["matched"]


def test_reproduce_benchmark_in_both_modes(tmp_path):
    output = tmp_path / "results.csv"
    main(output)
    assert output.read_bytes() == (HERE / "results.csv").read_bytes()
    results = list(records("results", tmp_path))
    assert all(not json.loads(row["errors"]) for row in results)
    assert all(row["matched"] == "1" for row in results if row["dataset"] == "acid")
    misses = {
        (row["mode"], row["case_id"]): row["miss_reason"]
        for row in results
        if row["matched"] == "0"
    }
    assert misses == {
        ("default", "H005"): "no_product",
        ("default", "H006"): "rule_disabled",
        ("default", "H008"): "rule_disabled",
        ("default", "H012"): "different_structure",
        ("extended", "H005"): "no_product",
        ("extended", "H012"): "different_structure",
    }
