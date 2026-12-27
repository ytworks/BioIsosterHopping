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
