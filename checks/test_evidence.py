import csv
import json

import pytest

from biohop.catalog import Catalog, records
from biohop.cli import main
from biohop.generate import select
from research import build


def test_select_matches_category_and_evidence_on_a_single_source(capsys):
    db = Catalog()
    assert len(list(select(db, evidence="literature"))) == 92
    assert len(list(select(db, category="thiourea"))) == 4
    for category, evidence in [("basic", "activity"), ("thiourea", "literature")]:
        assert "FG022-F" in {r["rule_id"] for r in select(db, category=category, evidence=evidence)}
    assert not list(select(db, category="thiourea", evidence="activity"))
    assert main(["rules", "list", "--category", "thiourea", "--evidence", "literature"]) == 0
    rows = csv.DictReader(capsys.readouterr().out.splitlines())
    (entry,) = (r for r in rows if r["rule_id"] == "FG022-F")
    assert entry["category"] == "basic" and entry["evidence_type"] == "activity"
    assert json.loads(entry["categories"]) == ["basic", "thiourea"]
    assert json.loads(entry["evidence_types"]) == ["activity", "literature"]
    sources = db.details("FG022-F")["evidence"]
    assert [(e["record_id"], e["category"]) for e in sources] == [
        ("FG022", "basic"),
        ("LK043", "thiourea"),
    ]
    assert len({e["rationale"] for e in sources}) == 2


def test_merging_mixed_evidence_is_stable_under_source_reordering(tmp_path, monkeypatch):
    original = build.read
    rows = [r for r in original("pairs") if r["pair_id"] in ("FG021", "FG022", "LK043")]
    # A matched-pair observation sorts before the primary source by record ID.
    rows.append(dict(rows[1], pair_id="AA001", evidence_type="mmp"))
    rows.append(next(r for r in original("pairs") if r["pair_id"] == "FG013"))
    monkeypatch.setattr(build, "read", lambda name: rows if name == "pairs" else original(name))
    build.build(tmp_path / "a")
    rows.reverse()
    build.build(tmp_path / "b")
    for file in (tmp_path / "a").glob("*.csv"):
        assert file.read_bytes() == (tmp_path / "b" / file.name).read_bytes()
    db = Catalog(tmp_path / "a")
    db.validate()
    assert {r["pair_id"] for r in records("extended_rules", tmp_path / "a")} == {"FG013"}
    assert [r["rule_id"] for r in select(db, evidence="activity")] == ["AA001-F", "FG021-F"]
    assert [r["rule_id"] for r in select(db, extended=True, category="basic", evidence="mmp")] == [
        "AA001-F"
    ]
    assert not list(select(db, evidence="mmp"))
    assert db.rules["AA001-F"]["evidence_type"] == "activity"


def test_wrong_primary_source_is_not_a_valid_release():
    db = Catalog()
    db.rules["FG022-F"]["evidence_type"] = "literature"
    with pytest.raises(ValueError, match="primary"):
        db.validate()
