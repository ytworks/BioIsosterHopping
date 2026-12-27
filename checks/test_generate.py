import json

import pytest
from rdkit import Chem

from biohop import chemistry
from biohop.catalog import Catalog
from biohop.chemistry import parse, smiles
from biohop.generate import COLUMNS, generate, select


@pytest.fixture(scope="module")
def db():
    return Catalog()


def test_one_site_only_and_symmetric_history(db):
    rows, errors = generate(db, [db.rules["AC015-F"]], "acid", "OC(=O)CCC(=O)O")
    assert not errors and len(rows) == 1
    item = dict(zip(COLUMNS, rows[0], strict=True))
    assert item["product_smiles"] == smiles(parse("OC(=O)CCc1nnn[nH]1"))
    assert json.loads(item["atom_indices"]) == [[0, 1, 2], [5, 6, 7]]
    assert json.loads(item["rule_ids"]) == ["AC015-F", "AC015-F"]


def test_options_do_not_leak(db):
    def ids(**options):
        return {r["rule_id"] for r in select(db, **options)}

    assert "AC015-F" in ids(category="acid") and "AC015-R" not in ids()
    assert "AC015-R" in ids(reverse=True)
    assert "FG013-F" not in ids() and "FG013-F" in ids(extended=True)
    assert "FG013-R" not in ids(extended=True) and "FG013-R" not in ids(reverse=True)
    assert ids(reverse=True, extended=True) == db.rules.keys()


def test_multiple_routes_and_preserved_remote_chirality(db):
    text = "C[C@H](O)Cc1ccccc1"
    rules = list(select(db))
    rows, errors = generate(db, rules, "chiral", text)
    assert not errors
    assert smiles(parse("C[C@H](O)Cc1ccncc1")) in [r[2] for r in rows]
    assert rows == generate(db, rules[::-1], "chiral", text)[0]
    assert len({r[2] for r in rows}) == len(rows)
    assert all(r[2] != smiles(parse(text)) for r in rows)


def test_keep_neighbors_of_alkene_and_continue_other_sites(db):
    for text in ["O/C=C/CCO", "OCC/C=C/O"]:
        rows, errors = generate(db, [db.rules["FG001-F"]], "two", text)
        assert not errors
        assert {r[2] for r in rows} == {smiles(parse("N/C=C/CCO")), smiles(parse("O/C=C/CCN"))}
    rows, errors = generate(db, [db.rules["AC001-F"]], "acid", "C/C=C/C(=O)O")
    assert not errors
    assert rows[0][2] == smiles(parse("C/C=C/C(=O)NO"))


def test_one_rejected_site_does_not_discard_another(db):
    rows, errors = generate(db, [db.rules["FG003-F"]], "loss", "[18OH]CCCO")
    assert errors == [("FG003-F", "isotope-labelled replacement site")]
    assert [r[2] for r in rows] == [smiles(parse("[18OH]CCCF"))]


@pytest.mark.parametrize(
    "rule,parent,expected",
    [
        ("RG040-F", "O[C@H](c1ccccc1)c1ccncc1", "OC(c1ccncc1)c1ccncc1"),
        ("RG040-F", "C/C=C(/c1ccncc1)c1ccccc1", "CC=C(c1ccncc1)c1ccncc1"),
        ("AC015-F", "C[C@H](c1nnn[nH]1)C(=O)O", "CC(c1nnn[nH]1)c1nnn[nH]1"),
        ("RG040-F", "C[C@H](O)[C@H](c1ccccc1)c1ccncc1", "C[C@H](O)C(c1ccncc1)c1ccncc1"),
    ],
)
def test_symmetrization_removes_only_the_redundant_stereo_label(db, rule, parent, expected):
    rows, errors = generate(db, [db.rules[rule]], "symmetric", parent)
    assert not errors
    assert [r[2] for r in rows] == [smiles(parse(expected))]


def test_fluorination_can_remove_or_preserve_stereo_depending_on_site(db):
    rows, errors = generate(db, [db.rules["FG003-F"]], "both", "O[C@H](F)CCO")
    assert not errors
    assert {r[2] for r in rows} == {smiles(parse("FC(F)CCO")), smiles(parse("O[C@H](F)CCF"))}


@pytest.mark.parametrize(
    "parent,expected,error",
    [
        ("[2H][C@H](F)CCO", "[2H][C@H](F)CCF", "lost stereochemistry at a retained atom"),
        ("F/C=C(/Cl)CCO", "F/C=C(/Cl)CCF", "lost double bond stereochemistry"),
        ("[2H]/C=C/CCO", "[2H]/C=C/CCF", "lost double bond stereochemistry"),
    ],
)
def test_missing_retained_stereo_is_rejected(db, monkeypatch, parent, expected, error):
    rule = [db.rules["FG003-F"]]
    rows, errors = generate(db, rule, "intact", parent)
    assert not errors and [r[2] for r in rows] == [smiles(parse(expected))]

    # Simulate a stereo label dropped by the reaction or subsequent restoration.
    monkeypatch.setattr(
        chemistry, "restore_alkenes", lambda _, p, __: Chem.RemoveStereochemistry(p)
    )
    rows, errors = generate(db, rule, "loss", parent)
    assert not rows and errors == [("FG003-F", error)]


def test_no_silent_loss_of_isotope(db):
    rule = [db.rules["AC001-F"]]
    rows, errors = generate(db, rule, "lost", "C[13C](=O)O")
    assert errors and not rows
    rows, errors = generate(db, rule, "kept", "[13CH3]C(=O)O")
    assert not errors and rows[0][2] == smiles(parse("[13CH3]C(=O)NO"))


@pytest.mark.parametrize("text", ["[H:5]OC", "[OH:0]C"])
def test_maps_cannot_be_hidden_on_removed_hydrogen_or_zero(text):
    with pytest.raises(ValueError, match="atom maps"):
        parse(text)
    assert smiles(parse("[H]OC")) == "CO"
    assert smiles(parse("[2H]OC")) == "[2H]OC"


def test_repeated_sites_share_parent_and_profile_work(monkeypatch):
    from unittest.mock import Mock

    db = Catalog()
    rules = [db.rules["AC015-F"], db.rules["AC001-F"]]
    canonical = Mock(wraps=Chem.MolToSmiles)
    loads = Mock(wraps=json.loads)
    monkeypatch.setattr(Chem, "MolToSmiles", canonical)
    monkeypatch.setattr(json, "loads", loads)
    text = "OC(=O)CCC(=O)O"
    rows, errors = generate(db, rules, "1", text)
    assert not errors and len(rows) == 2
    assert rows == generate(db, rules, "1", text)[0]
    # Products of both edits have a different atom count from the parent.
    assert sum(c.args[0].GetNumAtoms() == 8 for c in canonical.call_args_list) == 2
    assert loads.call_count == 2
