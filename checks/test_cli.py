import csv
import json

from biohop.cli import main


def test_batch_errors_and_zero_matches(tmp_path):
    source = tmp_path / "molecules.csv"
    dest = tmp_path / "products.csv"
    source.write_text("id,smiles\na,garbage\nb,C\nc,CC(=O)O\nd,CC.Cl\n")
    assert main(["generate", "--input", str(source), "-o", str(dest), "--category", "acid"]) == 1
    with dest.open() as f:
        rows = list(csv.DictReader(f))
        assert {r["input_id"] for r in rows} == {"c"}
        assert any("AC015-F" in json.loads(r["rule_ids"]) for r in rows)
    with (tmp_path / "products.issues.csv").open() as f:
        assert {r["input_id"]: r["status"] for r in csv.DictReader(f)} == {
            "a": "invalid_input",
            "b": "no_match",
            "d": "invalid_input",
        }
    original = source.read_bytes()
    assert main(["generate", "--input", str(source), "-o", str(source)]) == 2
    assert source.read_bytes() == original


def test_lookup_and_single_molecule(capsys):
    assert main(["rules", "list", "--category", "amide"]) == 0
    assert "LK009-F" in capsys.readouterr().out
    assert main(["rules", "show", "AC015-F"]) == 0
    info = json.loads(capsys.readouterr().out)
    assert info["evidence"][0]["paper"]["doi"] == "10.1021/acs.jmedchem.5b01963"
    assert info["comparisons"]
    assert main(["generate", "--smiles", "CC(=O)O"]) == 0
    rows = list(csv.DictReader(capsys.readouterr().out.splitlines()))
    assert any("AC015-F" in json.loads(r["rule_ids"]) for r in rows)
    assert main(["rules", "show", "MISSING"]) == 2
    assert main(["validate"]) == 0


def test_hard_link_to_input_cannot_truncate_it(tmp_path):
    source = tmp_path / "in.csv"
    source.write_text("id,smiles\na,CC(=O)O\n")
    dest = tmp_path / "other.csv"
    dest.hardlink_to(source)
    assert main(["generate", "--input", str(source), "-o", str(dest)]) == 2
    assert source.read_text() == "id,smiles\na,CC(=O)O\n"


def test_batch_id_is_trimmed_in_products_and_diagnostics(tmp_path):
    source = tmp_path / "in.csv"
    source.write_text("id,smiles\n good , CC(=O)O \n empty , C \n   , CCO\n")
    dest = tmp_path / "out.csv"
    assert main(["generate", "--input", str(source), "-o", str(dest)]) == 1
    with dest.open() as f:
        assert {r["input_id"] for r in csv.DictReader(f)} == {"good"}
    with (tmp_path / "out.issues.csv").open() as f:
        assert [(r["input_id"], r["status"]) for r in csv.DictReader(f)] == [
            ("empty", "no_match"),
            ("4", "invalid_input"),
        ]
