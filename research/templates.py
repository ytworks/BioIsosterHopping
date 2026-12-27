"""Compile attachment-labelled fragment pairs into exact local Reaction SMARTS."""

import re
from functools import lru_cache

from rdkit import Chem

from biohop.chemistry import compile_reaction, parse, smiles, transformations

CAPS = ["[*:1]c1ccccc1", "[*:2]C", "[*:3]CC"]
ARYL = {"phenol", "halogen", "alkyl"}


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


@lru_cache(None)
def example(text):
    """Attach common caps independently of the transforms. Preserve local atom provenance."""
    mol, n = fragment(text)
    for i, cap in enumerate(CAPS[:n], 1):
        other = Chem.MolFromSmiles(cap)
        for atom in other.GetAtoms():
            atom.SetIntProp("cap", i)
        mol = Chem.CombineMols(mol, other)
    mol = Chem.molzip(mol)
    Chem.SanitizeMol(mol)
    Chem.AssignStereochemistry(mol, cleanIt=True, force=True)
    return mol


def encode(text, aryl=False, product=False):
    mol, _ = fragment(text)
    raw = Chem.MolToSmiles(mol, canonical=False, allBondsExplicit=True, allHsExplicit=True)
    if product:
        return raw
    # RDKit's output order also accounts for branches and ring closures.
    order = iter(Chem.MolFromSmiles(raw).GetAtoms())

    def constrain(match):
        atom = next(order)
        if not atom.GetAtomicNum():
            element = "c" if aryl else "#6"
            return f"[{element};+0;!$([#6]=[O,S,N]):{atom.GetAtomMapNum()}]"
        token = match[0][1:-1]
        charge = "" if atom.GetFormalCharge() else ";+0"
        h = "" if atom.GetTotalNumHs() else ";H0"
        return f"[{token};D{atom.GetDegree()}{h}{charge}]"

    return re.sub(r"\[[^]]+\]", constrain, raw)


def template(left, right, aryl=False):
    n = fragment(left)[1]
    if fragment(right)[1] != n:
        raise ValueError("attachment count changed")
    pattern = encode(left, aryl) + ">>" + encode(right, product=True)
    compile_reaction(pattern)
    parent, expected = smiles(example(left)), smiles(example(right))
    if expected not in {s for s, _ in transformations(parse(parent), pattern)}:
        raise ValueError(f"cannot reproduce {parent} -> {expected} with {pattern}")
    return pattern, parent, expected, n
