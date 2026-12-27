"""Attachment-labelled fragments used for catalog construction and validation."""

from functools import lru_cache
from itertools import permutations

from rdkit import Chem

from .chemistry import smiles


def fragment(text):
    mol = Chem.MolFromSmiles(text)
    if not mol or len(Chem.GetMolFrags(mol)) != 1:
        raise ValueError(text)
    labels = []
    for atom in mol.GetAtoms():
        if not atom.GetAtomicNum():
            if atom.GetDegree() != 1 or atom.GetBonds()[0].GetBondType() != Chem.BondType.SINGLE:
                raise ValueError(text)
            labels.append(atom.GetAtomMapNum())
        elif atom.GetAtomMapNum():
            raise ValueError(text)
    if not 1 <= len(labels) <= 3 or sorted(labels) != list(range(1, len(labels) + 1)):
        raise ValueError(text)
    return mol, len(labels)


@lru_cache(maxsize=2048)
def _relabellings(text):
    mol, n = fragment(text)
    labels = [(a, a.GetAtomMapNum()) for a in mol.GetAtoms() if not a.GetAtomicNum()]
    result = []
    for order in permutations(range(1, n + 1)):
        for atom, original in labels:
            atom.SetAtomMapNum(order[original - 1])
        result.append(smiles(mol))
    return result


def direction_key(left, right, context):
    """Keep the anchor correspondence intact under a simultaneous renumbering."""
    # Every anchor currently has the same context within a template.
    pairs = zip(_relabellings(left), _relabellings(right), strict=True)
    return context, min(pairs)
