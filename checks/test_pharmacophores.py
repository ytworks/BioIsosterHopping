from dataclasses import replace

import numpy as np

from research.pharmacophores import compare, describe


def test_common_cap_does_not_create_aromatic_match():
    a = describe("[*:1]C(=O)O")
    b = describe("[*:1]c1nnn[nH]1")
    diff = compare(a, b)
    assert "Aromatic" not in diff["shared"]
    assert diff["gained"]["Aromatic"] == 1
    # BaseFeatures recognizes the drawn acid but misses the acidic azole.
    assert diff["lost"]["NegIonizable"] == 1
    assert compare(b, a)["gained"] == diff["lost"]


def test_empty_and_degenerate_are_not_perfect_matches():
    a = describe("[*:1]Cl")
    assert not compare(a, a)["feature_rmsd_A"]
    collapsed = replace(a, frame=np.zeros_like(a.frame))
    diff = compare(a, collapsed)
    assert diff["geometry"] == "underdetermined"
    assert "feature_rmsd_A" not in diff


def test_three_exit_conformer_alignment_is_rigid_and_local():
    a = describe("[*:1]c1c([*:2])cc([*:3])cc1")
    r = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])
    b = replace(a, frame=a.frame @ r + 3, points=a.points @ r + 3, exits=a.exits @ r)
    result = compare(a, b)
    assert result["conformer_pairs"] == a.profile["conformers"] ** 2
    assert result["feature_rmsd_A"]["Aromatic"][0] == 0
    assert [d[0] for d in result["exit_angles_deg"]] == [0, 0, 0]
    # Move only the local points. A shape fit to the whole molecule would hide this shift.
    moved = compare(a, replace(a, points=a.points + np.array([2, 0, 0])))
    assert moved["feature_rmsd_A"]["Aromatic"][0] > 1


def test_equivalent_phenyl_numbering_does_not_change_geometry():
    a = describe("[*:1]C(=O)O")
    b = describe("[*:1]C(=O)NO")
    flipped = replace(b, frame=b.frame[:, [0, 5, 4, 3, 2, 1]])
    assert compare(a, b) == compare(a, flipped)
