"""Command-line access to the packaged, offline rule database."""

import argparse
import csv
import json
import sys
from contextlib import ExitStack
from itertools import combinations
from pathlib import Path

from rdkit import rdBase

from .catalog import Catalog
from .generate import COLUMNS, generate, select


def selectors(parser):
    parser.add_argument("--extended", action="store_true", help="include matched-pair observations")
    parser.add_argument("--reverse", action="store_true", help="also apply inferred reverse rules")
    parser.add_argument("--category", help="restrict to one category, e.g. acid or amide")
    parser.add_argument("--evidence", choices=("activity", "property", "literature", "mmp"))


def arguments(argv):
    cli = argparse.ArgumentParser(
        prog="biohop", description="Enumerate literature-linked single-site replacements."
    )
    commands = cli.add_subparsers(dest="command", required=True)
    cmd = commands.add_parser("generate", help="write one CSV row per distinct product and input")
    source = cmd.add_mutually_exclusive_group(required=True)
    source.add_argument("--smiles", help="one single-component SMILES")
    source.add_argument("--input", type=Path, help="UTF-8 CSV with id,smiles columns")
    cmd.add_argument("-o", "--output", type=Path, help="product CSV (default stdout)")
    cmd.add_argument(
        "--report", type=Path, help="diagnostic CSV (default NAME.issues.csv, or stderr for stdout)"
    )
    selectors(cmd)
    sub = commands.add_parser("rules", help="inspect rules and evidence").add_subparsers(
        dest="action", required=True
    )
    selectors(sub.add_parser("list", help="list eligible rules in CSV format"))
    sub.add_parser("show", help="show all evidence and comparisons as JSON").add_argument("rule_id")
    commands.add_parser("validate", help="replay controls and check database consistency")
    return cli.parse_args(argv)


def read_batch(reader):
    for i, row in enumerate(reader, 2):
        if None in row or None in row.values() or not row["id"].strip():
            yield (str(i), "", "malformed row or missing id")
        else:
            yield (row["id"].strip(), row["smiles"].strip(), "")


def run_batch(args, db, rules):
    report = args.report or (args.output.with_suffix(".issues.csv") if args.output else None)
    paths = [p.resolve() for p in (args.input, args.output, report) if p]
    if len(paths) != len(set(paths)) or any(
        a.samefile(b) for a, b in combinations([p for p in paths if p.exists()], 2)
    ):
        raise ValueError("input, output and report must have different paths")
    with ExitStack() as stack:
        if args.input:
            reader = csv.DictReader(
                stack.enter_context(args.input.open(encoding="utf-8-sig", newline="")), strict=True
            )
            headers = reader.fieldnames or []
            if not {"id", "smiles"} <= set(headers) or len(set(headers)) != len(headers):
                raise ValueError("input requires unique columns including id and smiles")
            batch = read_batch(reader)
        else:
            batch = [("1", args.smiles.strip(), "")]

        def writer(path, default):
            return csv.writer(
                stack.enter_context(path.open("w", encoding="utf-8", newline=""))
                if path
                else default,
                lineterminator="\n",
            )

        out = writer(args.output, sys.stdout)
        diag = writer(report, sys.stderr)
        out.writerow(COLUMNS)
        if report:
            diag.writerow(["input_id", "input_smiles", "status", "rule_id", "detail"])
        failed = False
        for identifier, text, issue in batch:
            try:
                if issue:
                    raise ValueError(issue)
                with rdBase.BlockLogs():
                    rows, errors = generate(db, rules, identifier, text)
            except ValueError as exc:
                diag.writerow([identifier, text, "invalid_input", "", str(exc)])
                failed = True
                continue
            out.writerows(rows)
            for rid, reason in errors:
                diag.writerow([identifier, text, "rejected_edit", rid, reason])
                failed = True
            if not rows and not errors:
                diag.writerow([identifier, text, "no_match", "", ""])
        return int(failed)


def main(argv=None):
    args = arguments(argv)
    try:
        db = Catalog()
        if args.command == "validate":
            print(json.dumps(db.validate(), sort_keys=True))
        elif args.command == "rules" and args.action == "show":
            print(json.dumps(db.details(args.rule_id), ensure_ascii=False, indent=2))
        else:
            chosen = list(
                select(
                    db,
                    category=args.category,
                    extended=args.extended,
                    reverse=args.reverse,
                    evidence=args.evidence,
                )
            )
            if args.command == "generate":
                return run_batch(args, db, chosen)
            keys = (
                "rule_id",
                "category",
                "source_name",
                "target_name",
                "attachment_count",
                "context",
                "direction",
                "evidence_type",
                "validation_status",
                "categories",
                "evidence_types",
            )
            out = csv.DictWriter(
                sys.stdout, fieldnames=keys, extrasaction="ignore", lineterminator="\n"
            )
            out.writeheader()
            for rule in chosen:
                sources = db.evidence[rule["rule_id"]]
                out.writerow(
                    {
                        **rule,
                        "categories": json.dumps(
                            list(dict.fromkeys(e["category"] for e in sources))
                        ),
                        "evidence_types": json.dumps(
                            list(dict.fromkeys(e["evidence_type"] for e in sources))
                        ),
                    }
                )
    except (OSError, ValueError, RuntimeError, KeyError, csv.Error) as exc:
        print(f"biohop: {exc}", file=sys.stderr)
        return 2
    return 0
