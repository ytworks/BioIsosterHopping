"""Compare local features in the same molecular environment, including common exits."""

import json
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from pathlib import Path

import numpy as np
from rdkit import Chem, RDConfig
from rdkit.Chem import ChemicalFeatures, rdDistGeom
from scipy.optimize import linear_sum_assignment

from biohop.catalog import CAP_TIE_TOLERANCE_A
from research.templates import example

DEFINITION = Path(RDConfig.RDDataDir) / "BaseFeatures.fdef"
FACTORY = ChemicalFeatures.BuildFeatureFactory(str(DEFINITION))
SEED = 271828
MAX_CONFS = 50


def packed(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True)


@dataclass
class Probe:
    profile: dict
    families: list[str]
    frame: np.ndarray
    exits: np.ndarray
    points: np.ndarray


@lru_cache(None)
def describe(text):
    mol = Chem.Mol(example(text))
    local = {a.GetIdx() for a in mol.GetAtoms() if not a.HasProp("cap")}
    frame = [i for i in range(mol.GetNumAtoms()) if i not in local]
    exits = [
        (i, a.GetIdx())
        for i in frame
        for a in mol.GetAtomWithIdx(i).GetNeighbors()
        if a.GetIdx() in local
    ]
    # Explicit H atoms for embedding only. Feature perception uses the original representation.
    embed = Chem.AddHs(mol)
    opts = rdDistGeom.ETKDGv3()
    opts.randomSeed = SEED
    opts.numThreads = 1
    opts.pruneRmsThresh = 0.35
    rdDistGeom.EmbedMultipleConfs(embed, numConfs=MAX_CONFS, params=opts)
    mol = Chem.RemoveHs(embed)
    if not mol.GetNumConformers():
        raise ValueError(f"no 3D conformers for {text}")
    raw_features = FACTORY.GetFeaturesForMol(mol)
    feats = [f for f in raw_features if local.intersection(f.GetAtomIds())]
    families = [f.GetFamily() for f in feats]
    parts = [f.GetAtomIds() for f in feats]
    matrix = Chem.GetDistanceMatrix(mol)

    def distance(a, b):
        return int(matrix[np.ix_(a, b)].min())

    profile = {
        "counts": dict(Counter(families)),
        "charge": sum(mol.GetAtomWithIdx(i).GetFormalCharge() for i in local),
        "aromatic_atoms": sum(mol.GetAtomWithIdx(i).GetIsAromatic() for i in local),
        "features": [
            {
                "family": f.GetFamily(),
                "type": f.GetType(),
                "boundary": not set(ids) <= local,
                "bonds_to_anchors": [distance(ids, [i]) for i, _ in exits],
            }
            for f, ids in zip(feats, parts, strict=True)
        ],
        "feature_pairs": [
            [i, j, distance(parts[i], parts[j])] for i, j in combinations(range(len(feats)), 2)
        ],
        "conformers": mol.GetNumConformers(),
    }
    coords = np.stack([conf.GetPositions() for conf in mol.GetConformers()])
    # Exit vectors point from the conserved anchor into the replaced substructure.
    vectors = np.stack([coords[:, j] - coords[:, i] for i, j in exits], axis=1)
    vectors /= np.linalg.norm(vectors, axis=-1, keepdims=True)
    points = np.asarray(
        [[list(f.GetPos(conf.GetId())) for f in feats] for conf in mol.GetConformers()]
    ).reshape(len(coords), len(feats), 3)
    return Probe(profile, families, coords[:, frame], vectors, points)


def statistics(values):
    if not np.isfinite(values).all():
        raise ValueError("non-finite geometry")
    return [round(float(f(values)), 4) for f in (np.min, np.median)]


def fit(x, y):
    """Proper least-squares rotations of row vectors for every conformer pair."""
    u, _, vt = np.linalg.svd(x[:, None].transpose(0, 1, 3, 2) @ y[None, :])
    u[:, :, :, -1] *= np.sign(np.linalg.det(u @ vt))[..., None]
    rot = u @ vt
    error = (x[:, None] @ rot) - y[None, :]
    return rot, np.sqrt(np.sum(error**2, axis=-1).mean(axis=-1))


def compare(a, b):
    """Per-conformer pair rigid alignment without reflection. No target-specific cutoffs."""
    original, product = Counter(a.families), Counter(b.families)
    result = {
        "shared": dict(original & product),
        "lost": dict(original - product),
        "gained": dict(product - original),
        "charge_change": b.profile["charge"] - a.profile["charge"],
        "aromatic_atom_change": b.profile["aromatic_atoms"] - a.profile["aromatic_atoms"],
    }
    if a.frame.shape[1:] != b.frame.shape[1:]:
        raise ValueError("incompatible anchors")
    ca, cb = a.frame.mean(axis=1, keepdims=True), b.frame.mean(axis=1, keepdims=True)
    x, y = a.frame - ca, b.frame - cb
    if (np.linalg.matrix_rank(x) < 2).any() or (np.linalg.matrix_rank(y) < 2).any():
        return result | {"geometry": "underdetermined", "conformer_pairs": 0}
    # The first cap is phenyl, with two equivalent paths from the ipso carbon.
    # A lone cap cannot distinguish them. Additional anchors constrain orientation.
    rot, rmsd = fit(x, y)
    flipped, other = fit(x, y[:, [0, 5, 4, 3, 2, 1, *range(6, y.shape[1])]])
    # Each conformer pair contributes one or two alignments. Select by the
    # unrounded cap error alone, retaining ties within one reporting unit.
    errors = np.stack((rmsd, other), axis=-1)
    if not np.isfinite(errors).all():
        raise ValueError("non-finite geometry")
    keep = np.ones_like(errors, dtype=bool)
    if y.shape[1] > 6:
        keep = errors - errors.min(axis=-1, keepdims=True) <= CAP_TIE_TOLERANCE_A
    i, j, orientation = np.nonzero(keep)
    rotations = np.stack((rot, flipped), axis=2)[i, j, orientation]
    angles = np.sum((a.exits[i] @ rotations) * b.exits[j], axis=-1)
    result.update(
        geometry="aligned",
        conformer_pairs=len(x) * len(y),
        alignment_count=len(i),
        tie_count=len(i) - rmsd.size if y.shape[1] > 6 else 0,
        cap_rmsd_A=statistics(errors[keep]),
        exit_angles_deg=[statistics(np.degrees(np.arccos(np.clip(v, -1, 1)))) for v in angles.T],
    )
    points = (a.points - ca)[i] @ rotations
    targets = (b.points - cb)[j]
    by_family = {}
    for family in result["shared"]:
        left = points[:, np.array(a.families) == family]
        right = targets[:, np.array(b.families) == family]
        costs = np.sum((left[..., None, :] - right[..., None, :, :]) ** 2, axis=-1)
        # Match the smaller set once. Missing or excess points remain in lost/gained.
        if min(costs.shape[-2:]) == 1:
            error = costs.min(axis=(-2, -1))
        else:
            error = np.array([c[linear_sum_assignment(c)].mean() for c in costs])
        by_family[family] = statistics(np.sqrt(error))
    result["feature_rmsd_A"] = by_family
    return result
