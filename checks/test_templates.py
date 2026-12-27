import pytest

from biohop.chemistry import parse, transformations
from research.templates import example, smiles, template

AMIDE = "[*:1]C(=O)N[*:2]"


def test_non_matching_chemistry_and_stereo():
    pat, _, _, _ = template(AMIDE, "[*:1]C(=O)O[*:2]")
    for negative in ("CC(=O)N(C)C", "CC(=O)N", "O=C1NCCC1"):
        assert not list(transformations(parse(negative), pat))
    original = "CC(=O)N[C@H](F)CC"
    assert list(transformations(parse(original), pat)) == [
        (smiles(parse("CC(=O)O[C@H](F)CC")), (1, 2, 3))
    ]


def test_geometric_isomers_and_orientation():
    trans = "[*:1]/C=C/[*:2]"
    cis = "[*:1]/C=C\\[*:2]"
    pat, _, _, _ = template(trans, AMIDE)
    assert not list(transformations(example(cis), pat))
    assert not list(transformations(parse("CC=CC"), pat))
    assert {s for s, _ in transformations(parse("C/C=C/CC"), pat)} == {
        smiles(parse("CC(=O)NCC")),
        smiles(parse("CCC(=O)NC")),
    }


def test_context_and_three_anchors():
    p, _, _, _ = template("[*:1]O", "[*:1]CO", aryl=True)
    assert not list(transformations(parse("CCO"), p))
    pattern, _, _, n = template("[*:1]c1c([*:2])cc([*:3])cc1", "[*:1]C1C([*:2])CC([*:3])CC1")
    assert n == 3
    assert not list(transformations(parse("Cc1cccc(C)c1N(C)C(=O)O"), pattern))
    with pytest.raises(ValueError):
        template(AMIDE, "[*:1]N")


def test_each_literature_pair():
    import csv
    from pathlib import Path

    from research.templates import ARYL

    for path in sorted(Path("research").glob("*/pairs.csv")):
        with path.open(encoding="utf-8") as file:
            for row in csv.DictReader(file):
                aryl = row["category"] in ARYL
                pattern, _, _, _ = template(row["left"], row["right"], aryl)
                negative = parse(row["negative_smiles"])
                assert not list(transformations(negative, pattern)), row["pair_id"]
                template(row["right"], row["left"], aryl)


def test_rupatadine_comparison_retains_the_published_n_methyl_group():
    from biohop.catalog import Catalog

    # Scheme 7, compound 52 in RGR12. The product contains a tertiary amine.
    rg067 = Catalog().rules["RG067-F"]
    expected = smiles(parse("CC12CN(C)CC(c3ccccc3)(C1)C2"))
    assert rg067["example_output"] == expected
