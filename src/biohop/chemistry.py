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
    # Inspect atom maps before RDKit can discard a mapped explicit hydrogen.
    params.removeHs = False
    mol = Chem.MolFromSmiles(text, params) if text.strip() else None
    if not mol or not mol.GetNumAtoms():
        raise ValueError("invalid SMILES")
    if len(Chem.GetMolFrags(mol)) != 1:
        raise ValueError("expected a single component")
    if any(
        a.GetAtomicNum() == 0 or a.HasProp("molAtomMapNumber") or a.GetNumRadicalElectrons()
        for a in mol.GetAtoms()
    ):
        raise ValueError("dummy atoms, radical atoms and atom maps are unsupported")
    return Chem.RemoveHs(mol)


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


def restore_alkenes(mol, product, retained):
    """Map stereo references through a replaced single-bond substituent."""
    for bond in mol.GetBonds():
        refs = bond.GetStereoAtoms()
        ends = (bond.GetBeginAtomIdx(), bond.GetEndAtomIdx())
        if len(refs) != 2 or not all(i in retained for i in ends):
            continue
        a, b = map(retained.get, ends)
        other = product.GetBondBetweenAtoms(a, b)
        if not other or other.GetBondType() != Chem.BondType.DOUBLE:
            raise ValueError("changed stereogenic bond")
        neighbors = []
        for end, sub in zip((a, b), refs, strict=True):
            if sub in retained:
                neighbors.append(retained[sub])
            else:
                new = [
                    n.GetIdx()
                    for n in product.GetAtomWithIdx(end).GetNeighbors()
                    if n.GetIdx() not in retained.values()
                ]
                if len(new) != 1:
                    raise ValueError("ambiguous alkene substituent")
                neighbors.extend(new)
        if other.GetBeginAtomIdx() != a:
            neighbors.reverse()
        other.SetStereoAtoms(*neighbors)
        other.SetStereo(bond.GetStereo())
    Chem.SetDoubleBondNeighborDirections(product)


def symmetrized(before, after):
    """Permit a dropped stereo label only when substituents have become equivalent."""
    atom = isinstance(before, Chem.Atom)
    kind = Chem.StereoType.Atom_Tetrahedral if atom else Chem.StereoType.Bond_Double
    # Absence alone is inconclusive, e.g. for an alkene distinguished only by H/D.
    if not any(
        info.type == kind
        and info.centeredOn == before.GetIdx()
        and info.specified == Chem.StereoSpecified.Specified
        for info in Chem.FindPotentialStereo(before.GetOwningMol())
    ):
        return False
    product = after.GetOwningMol()
    if any(
        info.type == kind and info.centeredOn == after.GetIdx()
        for info in Chem.FindPotentialStereo(product)
    ):
        return False
    ranks = Chem.CanonicalRankAtoms(
        product, breakTies=False, includeChirality=True, includeIsotopes=True
    )
    centers = [after] if atom else [after.GetBeginAtom(), after.GetEndAtom()]
    for center in centers:
        ligands = [
            ranks[b.GetOtherAtomIdx(center.GetIdx())]
            for b in center.GetBonds()
            if atom or b.GetIdx() != after.GetIdx()
        ]
        if len(ligands) > len(set(ligands)):
            return True
    return False


def checked_product(mol, product, query, mapped):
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
        return None
    if any(mol.GetAtomWithIdx(i).GetIsotope() for i in site):
        raise ValueError("isotope-labelled replacement site")
    Chem.SanitizeMol(product)
    restore_alkenes(mol, product, retained)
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
        if a.GetChiralTag() and not b.GetChiralTag() and not symmetrized(a, b):
            raise ValueError("lost stereochemistry at a retained atom")
    for bond in mol.GetBonds():
        i, j = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        if i in retained and j in retained:
            other = product.GetBondBetweenAtoms(retained[i], retained[j])
            if not other or bond.GetBondType() != other.GetBondType():
                raise ValueError("changed bond outside replacement")
            if bond.GetStereo() and not other.GetStereo() and not symmetrized(bond, other):
                raise ValueError("lost double bond stereochemistry")
    return smiles(product), site


def transformations(
    mol, pattern, *, failures=None, parent_smiles=None
) -> Iterator[tuple[str, tuple[int, ...]]]:
    """Yield one connected product and the original zero-based replacement site."""
    rxn = compile_reaction(pattern)
    if parent_smiles is None:
        parent_smiles = smiles(mol)
    query = rxn.GetReactantTemplate(0)
    mapped = {a.GetAtomMapNum(): a.GetIdx() for a in query.GetAtoms() if a.GetAtomMapNum()}
    for (product,) in rxn.RunReactants((mol,), maxProducts=0):
        try:
            result = checked_product(mol, product, query, mapped)
        except (ValueError, RuntimeError) as exc:
            if failures is None:
                raise
            failures.append(str(exc))
            continue
        if result and result[0] != parent_smiles:
            yield result
