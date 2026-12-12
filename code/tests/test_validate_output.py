"""output.csv validator: the worked samples pass; each contract violation is caught."""
from __future__ import annotations

import csv
import io
import json
from pathlib import Path

import pytest

from evals.validate_output import validate

DATA = Path(__file__).resolve().parents[2] / "dataset"
pytestmark = pytest.mark.skipif(not (DATA / "sample_output.csv").exists(), reason="dataset not present")
REQ = DATA / "sample_marketing_requests.csv"


def sample_text() -> str:
    return (DATA / "sample_output.csv").read_text(encoding="utf-8")


def rows():
    return list(csv.DictReader(io.StringIO(sample_text())))


def write(tmp_path, rs, header=None, newline="\n"):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=header or list(rs[0].keys()), lineterminator=newline, extrasaction="ignore")
    w.writeheader()
    w.writerows(rs)
    p = tmp_path / "output.csv"
    p.write_bytes(buf.getvalue().encode("utf-8"))
    return p


def test_worked_samples_are_valid(tmp_path):
    rep = validate(write(tmp_path, rows()), REQ)
    assert rep.ok and rep.rows == 37 and not rep.warnings, rep.errors


def _mutate(rs, case_id, col, fn):
    for r in rs:
        if r["case_id"] == case_id:
            r[col] = fn(r[col])
    return rs


@pytest.mark.parametrize("mutation, expected", [
    (lambda rs: rs[:-1], "missing"),
    (lambda rs: rs + [rs[0]], "duplicate case_id"),
    (lambda rs: _mutate(rs, "case_01", "allocations_json", lambda v: "{}"), "array of objects"),
    (lambda rs: _mutate(rs, "case_01", "comparisons_json", lambda v: "[1, 2]"), "array of objects"),
    (lambda rs: _mutate(rs, "case_01", "evidence_refs_json", lambda v: v[:-1]), "invalid JSON"),
    (lambda rs: _mutate(rs, "case_01", "unallocated_budget_usd", lambda v: "16"), "!= budget"),
    (lambda rs: _mutate(rs, "case_01", "unallocated_budget_usd", lambda v: "n/a"), "not a number"),
    (lambda rs: _mutate(rs, "case_01", "rationale", lambda v: " "), "empty rationale"),
    (lambda rs: _mutate(rs, "case_01", "decision_metrics_json",                      # pending must be null, not 0
                        lambda v: v.replace('"value":null,"unit":"percent","status":"pending"',
                                            '"value":0,"unit":"percent","status":"pending"')), "pending value must be null"),
    (lambda rs: _mutate(rs, "case_01", "comparisons_json",
                        lambda v: v.replace('"status":"proposed","comparison_id":null',
                                            '"status":"proposed","comparison_id":"ab-test_99"')), "comparison_id null"),
    (lambda rs: _mutate(rs, "case_01", "allocations_json",
                        lambda v: v.replace('"allocation_usd":55', '"allocation_usd":"55"')), "allocation_usd"),
    (lambda rs: _mutate(rs, "case_01", "allocations_json", lambda v: v.replace(',', ',\n', 1)), "single line"),
])
def test_contract_violations_are_errors(tmp_path, mutation, expected):
    rep = validate(write(tmp_path, mutation(rows())), REQ)
    assert not rep.ok and any(expected in e for e in rep.errors), rep.errors


def test_header_order_crlf_bom_and_encoding(tmp_path):
    rs = rows()
    hdr = list(rs[0].keys())
    swapped = [hdr[1], hdr[0], *hdr[2:]]
    assert any("header must be exactly" in e for e in validate(write(tmp_path, rs, header=swapped), REQ).errors)
    assert any("CR/CRLF" in e for e in validate(write(tmp_path, rs, newline="\r\n"), REQ).errors)
    p = tmp_path / "bom.csv"
    p.write_bytes(b"\xef\xbb\xbf" + sample_text().encode())
    assert any("BOM" in e for e in validate(p, REQ).errors)
    p.write_bytes(sample_text().encode("utf-16"))
    assert any("not UTF-8" in e for e in validate(p, REQ).errors)


def test_non_compact_json_is_only_a_warning(tmp_path):
    rs = _mutate(rows(), "case_01", "evidence_refs_json", lambda v: json.dumps(json.loads(v), indent=None))
    rep = validate(write(tmp_path, rs), REQ)
    assert rep.ok and any("not compact" in w for w in rep.warnings)
