"""Structural contracts shared by database verification and enumeration."""

from collections.abc import Iterator
from functools import lru_cache

from rdkit import Chem
from rdkit.Chem import rdChemReactions as reactions


def smiles(mol):
    return Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)


def parse(text):
    params = Chem.SmilesParserParams()
    params.parseName = False
    params.allowCXSMILES = False
    mol = Chem.MolFromSmiles(text, params) if text.strip() else None
    if not mol or not mol.GetNumAtoms():
        raise ValueError("invalid SMILES")
    if len(Chem.GetMolFrags(mol)) != 1:
        raise ValueError("expected a single component")
    if any(
        a.GetAtomicNum() == 0 or a.GetAtomMapNum() or a.GetNumRadicalElectrons()
        for a in mol.GetAtoms()
    ):
        raise ValueError("dummy atoms, radical atoms and atom maps are unsupported")
    return mol


@lru_cache(maxsize=2048)
def compile_reaction(pattern):
    rxn = reactions.ReactionFromSmarts(pattern)
    if not rxn or rxn.GetNumReactantTemplates() != 1 or rxn.GetNumProductTemplates() != 1:
        raise ValueError("expected one reactant and one product")
    if rxn.Validate(silent=True) != (0, 0):
        raise ValueError("invalid reaction mapping")
    rxn.GetSubstructParams().useChirality = True
    rxn.Initialize()
    return rxn


def transformations(mol, pattern) -> Iterator[tuple[str, tuple[int, ...]]]:
    """Yield one connected product and the original zero-based replacement site."""
    rxn = compile_reaction(pattern)
    query = rxn.GetReactantTemplate(0)
    mapped = {a.GetAtomMapNum(): a.GetIdx() for a in query.GetAtoms() if a.GetAtomMapNum()}
    parent = smiles(mol)
    for (product,) in rxn.RunReactants((mol,), maxProducts=0):
        retained = {}
        anchors = {}
        for atom in product.GetAtoms():
            if atom.HasProp("react_atom_idx"):
                idx = atom.GetIntProp("react_atom_idx")
                retained[idx] = atom.GetIdx()
                if atom.HasProp("old_mapno"):
                    anchors[atom.GetIntProp("old_mapno")] = idx
            atom.SetAtomMapNum(0)
        site = tuple(i for i in range(mol.GetNumAtoms()) if i not in retained)
        if len(site) != query.GetNumAtoms() - len(mapped) or anchors.keys() != mapped.keys():
            raise ValueError("unintended loss of atoms or attachment points")
        # A linker inside a ring can match the atom pattern but is not a detachable branch.
        if any(
            b.IsInRing()
            for i in site
            for b in mol.GetAtomWithIdx(i).GetBonds()
            if b.GetOtherAtomIdx(i) in retained
        ):
            continue
        Chem.SanitizeMol(product)
        Chem.AssignStereochemistry(product, cleanIt=True, force=True)
        if len(Chem.GetMolFrags(product)) != 1:
            raise ValueError("disconnected product")
        for i, j in retained.items():
            a, b = mol.GetAtomWithIdx(i), product.GetAtomWithIdx(j)
            if (a.GetAtomicNum(), a.GetFormalCharge(), a.GetIsotope()) != (
                b.GetAtomicNum(),
                b.GetFormalCharge(),
                b.GetIsotope(),
            ):
                raise ValueError("changed retained atom")
            if a.GetChiralTag() and not b.GetChiralTag():
                raise ValueError("lost stereochemistry at a retained atom")
        for bond in mol.GetBonds():
            i, j = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
            if i in retained and j in retained:
                other = product.GetBondBetweenAtoms(retained[i], retained[j])
                if not other or bond.GetBondType() != other.GetBondType():
                    raise ValueError("changed bond outside replacement")
                if bond.GetStereo() and not other.GetStereo():
                    raise ValueError("lost double bond stereochemistry")
        result = smiles(product)
        if result != parent:
            yield result, site
