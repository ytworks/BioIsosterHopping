import json

import pytest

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
    rows, errors = generate(db, [db.rules["FG003-F"]], "loss", "O[C@H](F)CCO")
    assert errors
    assert [r[2] for r in rows] == [smiles(parse("O[C@H](F)CCF"))]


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
