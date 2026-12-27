import pytest

from biohop.catalog import Catalog, records


def test_release_integrity_and_reference_relations():
    db = Catalog()
    stats = db.validate()
    assert stats["pairs"] and stats["comparisons"]
    assert {r["reference_id"] for r in records("candidates")} <= db.refs.keys()
    assert {r["candidate"] for r in records("candidates") if r["decision"] == "accepted"} == {
        e["record_id"] for entries in db.evidence.values() for e in entries
    }
    assert {e["reference_id"] for e in db.details("FG022-F")["evidence"]} == {"FG07", "LKR07"}
    assert "FG020-R" not in db.rules
    assert db.rules["LK036-F"]["pair_id"] == db.rules["FG020-F"]["pair_id"]


def test_invalid_evidence_and_missing_profiles_fail_closed():
    db = Catalog()
    del db.profiles["AC015-F"]
    with pytest.raises(ValueError, match="profile"):
        db.validate()
    db = Catalog()
    db.evidence["AC001-F"][0]["reference_id"] = "missing"
    with pytest.raises(ValueError, match="citation"):
        db.validate()


def test_changed_alternatives_must_reconcile_with_their_feature_profiles(tmp_path):
    import csv
    import json
    from shutil import copytree

    from biohop.catalog import DATA

    copytree(DATA, tmp_path, dirs_exist_ok=True)
    rows = list(records("comparisons", tmp_path))
    diff = json.loads(rows[0]["comparison"])
    diff["lost"]["Donor"] = 999
    rows[0]["comparison"] = json.dumps(diff)
    with (tmp_path / "comparisons.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with pytest.raises(ValueError, match="feature"):
        Catalog(tmp_path).validate()


@pytest.mark.parametrize("rule_id", ["AC015-F", "LK075-F"])
def test_tie_count_must_agree_with_number_of_alignments(rule_id):
    import json

    db = Catalog()
    profile = db.profiles[rule_id]
    diff = json.loads(profile["comparison"])
    diff["tie_count"] = 1
    profile["comparison"] = json.dumps(diff)
    with pytest.raises(ValueError, match="3D"):
        db.check_rule(rule_id, db.rules[rule_id])
