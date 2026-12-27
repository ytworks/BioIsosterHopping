import csv
import json

import pytest

from biohop.catalog import Catalog
from biohop.chemistry import parse, smiles
from biohop.cli import main


@pytest.mark.parametrize(
    "parent, product, rid",
    [
        ("CC(=O)NCC", "CCC(=O)NC", "LK009"),
        ("CS(=O)(=O)NC(=O)CC", "CCS(=O)(=O)NC(C)=O", "LK075"),
    ],
)
def test_self_inverse_edits_are_reported_once_in_both_orientations(capsys, parent, product, rid):
    for start, end in [(parent, product), (product, parent)]:
        assert main(["generate", "--smiles", start, "--reverse"]) == 0
        rows = csv.DictReader(capsys.readouterr().out.splitlines())
        row = next(r for r in rows if r["product_smiles"] == smiles(parse(end)))
        assert json.loads(row["rule_ids"]) == [rid + "-F"]
        assert json.loads(row["directions"]) == ["reported"]
    assert main(["rules", "show", rid + "-R"]) == 0
    details = json.loads(capsys.readouterr().out)
    assert details["requested_rule_id"] == rid + "-R"
    assert details["rule"]["rule_id"] == rid + "-F"
    assert rid + "-R" not in Catalog().rules


def test_missing_inverse_for_an_asymmetric_rule_fails_validation():
    db = Catalog()
    for table in (db.rules, db.profiles, db.evidence):
        del table["AC015-R"]
    with pytest.raises(ValueError, match="inconsistent pair"):
        db.validate()


def test_direction_uses_the_same_attachment_permutation_on_both_sides():
    from biohop.fragments import direction_key

    def key(left, right, context="neutral carbon"):
        return direction_key(left, right, context)

    amide, ester = "[*:1]C(=O)N[*:2]", "[*:1]C(=O)O[*:2]"
    reversed_amide, reversed_ester = "[*:2]C(=O)N[*:1]", "[*:2]C(=O)O[*:1]"
    assert key(amide, ester) == key(reversed_amide, reversed_ester)
    assert key(amide, ester) != key(amide, reversed_ester)
    assert key(amide, ester) != key(amide, ester, "aromatic carbon")
    left, right = "[*:1]C([*:2])O[*:3]", "[*:1]N([*:2])C[*:3]"
    assert key(left, right) == key("[*:3]C([*:1])O[*:2]", "[*:3]N([*:1])C[*:2]")
    assert key(left, right) != key(left, "[*:3]N([*:1])C[*:2]")
