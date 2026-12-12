"""Validate output.csv against the published contract (README, SUBMISSION.md, dataset/output_json.md).

    python -m evals.validate_output                      # ../output.csv vs dataset/marketing_requests.csv
    python -m evals.validate_output path/to/output.csv --requests path/to/requests.csv

File   : UTF-8, LF line endings, exact header and column order.
Rows   : one record per request, every case_id present exactly once, no extras.
Cells  : each *_json cell is compact single-line JSON holding an array of objects ([] when empty);
         each object matches its column's schema; pending values are null (not 0);
         unallocated_budget_usd is a number and allocations + unallocated = budget_usd.
Exit code 0 = valid, 1 = errors (warnings never fail).
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pydantic import ValidationError  # noqa: E402

from agent.planner import (OUTPUT_COLUMNS, Allocation, Comparison, CreativeRecommendation,  # noqa: E402
                           DecisionMetric, EvidenceRef)

CODE = Path(__file__).resolve().parents[1]
REPO = CODE.parent
ITEM_MODELS = {"allocations_json": Allocation, "decision_metrics_json": DecisionMetric,
               "creative_recommendations_json": CreativeRecommendation, "comparisons_json": Comparison,
               "evidence_refs_json": EvidenceRef}
EPS = 0.011


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    rows: int = 0

    @property
    def ok(self) -> bool:
        return not self.errors

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def _check_item(col: str, i: int, item: dict, where: str, rep: Report) -> None:
    try:
        ITEM_MODELS[col].model_validate(item, strict=True)  # "55" is not a number
    except ValidationError as e:
        first = e.errors(include_url=False)[0]
        rep.err(f"{where} {col}[{i}]: {'.'.join(map(str, first['loc']))}: {first['msg']}")
        return
    if col == "decision_metrics_json":
        for part in ("primary", "secondary"):
            m = item[part]
            if m["status"] == "pending" and m["value"] is not None:
                rep.err(f"{where} {col}[{i}].{part}: pending value must be null, got {m['value']!r}")
            if m["status"] == "confirmed" and m["value"] is None:
                rep.warn(f"{where} {col}[{i}].{part}: confirmed with a null value")
    if col == "comparisons_json":
        if item["status"] == "proposed":
            if item["comparison_id"] is not None:
                rep.err(f"{where} {col}[{i}]: proposed test must have comparison_id null")
            if not item.get("decision_rule"):
                rep.err(f"{where} {col}[{i}]: proposed test needs a decision_rule")
        else:
            if not item["comparison_id"]:
                rep.err(f"{where} {col}[{i}]: analyzed comparison needs its recorded comparison_id")
            if not item.get("finding"):
                rep.err(f"{where} {col}[{i}]: analyzed comparison needs a finding")


def validate(output: Path, requests: Path) -> Report:
    rep = Report()
    raw = output.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        rep.err(f"file is not UTF-8: {e}")
        return rep
    if text.startswith("﻿"):
        rep.err("file starts with a UTF-8 BOM")
        text = text[1:]
    if "\r" in text:
        rep.err("file uses CR/CRLF line endings; LF only")

    with requests.open(encoding="utf-8") as fh:
        req = {r["case_id"]: r for r in csv.DictReader(fh)}

    reader = csv.reader(io.StringIO(text))
    header = next(reader, None)
    if header != OUTPUT_COLUMNS:
        rep.err(f"header must be exactly {','.join(OUTPUT_COLUMNS)}; got {header}")
        return rep
    seen: dict[str, int] = {}
    for n, cells in enumerate(reader, start=2):
        rep.rows += 1
        where = f"record {rep.rows} (line {n})"
        if len(cells) != len(OUTPUT_COLUMNS):
            rep.err(f"{where}: {len(cells)} fields, expected {len(OUTPUT_COLUMNS)}")
            continue
        row = dict(zip(OUTPUT_COLUMNS, cells))
        cid = row["case_id"]
        where = f"{cid or where}"
        if cid in seen:
            rep.err(f"{where}: duplicate case_id (also record {seen[cid]})")
        seen[cid] = rep.rows
        if cid not in req:
            rep.err(f"{where}: case_id not in {requests.name}")
        spent = 0.0
        for col in ITEM_MODELS:
            cell = row[col]
            if "\n" in cell:
                rep.err(f"{where} {col}: JSON must be on a single line")
            try:
                val = json.loads(cell)
            except json.JSONDecodeError as e:
                rep.err(f"{where} {col}: invalid JSON ({e.msg})")
                continue
            if not isinstance(val, list) or any(not isinstance(x, dict) for x in val):
                rep.err(f"{where} {col}: must be a JSON array of objects ([] when empty)")
                continue
            if cell != json.dumps(val, ensure_ascii=False, separators=(",", ":")):
                rep.warn(f"{where} {col}: JSON is valid but not compact")
            for i, item in enumerate(val):
                _check_item(col, i, item, where, rep)
            if col == "allocations_json":
                spent = sum(float(a.get("allocation_usd") or 0) for a in val if isinstance(a, dict))
        try:
            unalloc = float(row["unallocated_budget_usd"])
        except ValueError:
            rep.err(f"{where}: unallocated_budget_usd is not a number: {row['unallocated_budget_usd']!r}")
            continue
        if not row["rationale"].strip():
            rep.err(f"{where}: empty rationale")
        if cid in req:
            budget = float(req[cid]["budget_usd"])
            if abs(spent + unalloc - budget) > EPS or spent > budget + EPS or unalloc < -EPS:
                rep.err(f"{where}: allocations {spent:g} + unallocated {unalloc:g} != budget {budget:g}")
    missing = sorted(set(req) - set(seen), key=lambda c: int(c.split("_")[1]) if c.split("_")[-1].isdigit() else 0)
    if missing:
        rep.err(f"{len(missing)} case_id(s) missing, e.g. {missing[:5]}")
    if rep.rows != len(req):
        rep.err(f"{rep.rows} data records; expected exactly {len(req)} (one per request)")
    return rep


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("output", nargs="?", type=Path, default=REPO / "output.csv")
    ap.add_argument("--requests", type=Path, default=REPO / "dataset" / "marketing_requests.csv")
    ap.add_argument("--max-show", type=int, default=25)
    args = ap.parse_args(argv)
    rep = validate(args.output, args.requests)
    for kind, items in (("ERROR", rep.errors), ("warning", rep.warnings)):
        for m in items[: args.max_show]:
            print(f"{kind}: {m}")
        if len(items) > args.max_show:
            print(f"... {len(items) - args.max_show} more {kind.lower()}s")
    status = "VALID" if rep.ok else "INVALID"
    print(f"{status}: {args.output} - {rep.rows} records, {len(rep.errors)} errors, {len(rep.warnings)} warnings")
    return 0 if rep.ok else 1


if __name__ == "__main__":
    sys.exit(main())
