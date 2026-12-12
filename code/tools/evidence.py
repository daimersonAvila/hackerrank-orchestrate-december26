"""Evidence for one case, cut at the request's as_of date (enforced here, not left to the model).

load_case_data(case_id) gathers the request, brief, scopes, deliveries and every report,
limit, comparison and video segment visible at the cutoff. Records published after as_of
are withheld; only their count is reported so the agent can say results are still arriving.
The deterministic evaluator uses the same loader, so agent and evaluator see the same facts.
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

from pydantic import BaseModel, Field

from .dataset import connect, dataset_dir


@lru_cache(maxsize=1)
def _requests() -> dict[str, dict[str, str]]:
    out: dict[str, dict[str, str]] = {}
    for name in ("marketing_requests.csv", "sample_marketing_requests.csv"):
        path = dataset_dir() / name
        if path.exists():
            with path.open(encoding="utf-8") as fh:
                for row in csv.DictReader(fh):
                    out[row["case_id"]] = {**row, "_source": name}
    return out


@lru_cache(maxsize=1)
def _briefs() -> dict[str, str]:
    out = {}
    for p in sorted((dataset_dir() / "campaign_briefs").glob("*.md")):
        text = p.read_text(encoding="utf-8")
        m = re.search(r"campaign_\d+", text)
        if m:
            out[m.group(0)] = text
    return out


def request_row(case_id: str) -> dict[str, str]:
    try:
        return _requests()[case_id]
    except KeyError:
        raise ValueError(f"Unknown case_id {case_id!r}") from None


def all_case_ids(source: str = "marketing_requests.csv") -> list[str]:
    return [c for c, r in _requests().items() if r["_source"] == source]


def _rows(db: str, sql: str, params: tuple) -> list[dict[str, Any]]:
    with connect(db) as conn:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]


def _in(ids: list[str]) -> str:
    return ",".join("?" * len(ids)) or "''"


@dataclass
class CaseData:
    request: dict[str, Any]
    brief: str
    scopes: list[dict[str, Any]]
    deliveries: list[dict[str, Any]]
    ads: dict[str, dict[str, Any]]
    outcome_reports: list[dict[str, Any]]
    secondary_reports: list[dict[str, Any]]
    ad_limits: list[dict[str, Any]]
    ab_tests: list[dict[str, Any]]
    video_segments: list[dict[str, Any]]
    peer_deliveries: list[dict[str, Any]]
    withheld_after_cutoff: dict[str, int] = field(default_factory=dict)

    @property
    def as_of(self) -> str:
        return self.request["as_of"]

    @property
    def budget(self) -> float:
        return float(self.request["budget_usd"])

    def known_ids(self) -> set[str]:
        """Every source id the agent could legitimately cite for this case."""
        ids = {self.request["case_id"], self.request["campaign_id"], *self.ads}
        for group in (self.scopes, self.deliveries, self.outcome_reports, self.secondary_reports, self.ad_limits,
                      self.video_segments, self.peer_deliveries):
            for r in group:
                for key in ("scope_id", "delivery_id", "report_id", "limit_id", "segment_report_id"):
                    if r.get(key):
                        ids.add(r[key])
        ids |= {t["comparison_id"] for t in self.ab_tests} | {t["arm_id"] for t in self.ab_tests}
        return ids


def load_case_data(case_id: str) -> CaseData:
    req = request_row(case_id)
    as_of = req["as_of"]
    scopes = _rows("case_scopes", "SELECT * FROM case_scopes WHERE case_id = ?", (case_id,))
    scope_ids = [s["scope_id"] for s in scopes]
    deliveries = _rows("delivery_report", f"SELECT * FROM delivery_report WHERE scope_id IN ({_in(scope_ids)}) "
                                          "ORDER BY delivery_date, delivery_id", tuple(scope_ids))
    ads_rows = _rows("ads", "SELECT * FROM ads WHERE campaign_id = ?", (req["campaign_id"],))
    ads = {a["ad_id"]: a for a in ads_rows}
    peer_ad_ids = [a for a, r in ads.items() if r["ad_source"] == "peer"]
    peers = _rows("delivery_report", f"SELECT * FROM delivery_report WHERE ad_id IN ({_in(peer_ad_ids)})",
                  tuple(peer_ad_ids)) if peer_ad_ids else []
    peer_scope_ids = sorted({d["scope_id"] for d in peers})
    peer_scopes = {s["scope_id"]: s for s in _rows(
        "case_scopes", f"SELECT * FROM case_scopes WHERE scope_id IN ({_in(peer_scope_ids)})", tuple(peer_scope_ids))}
    for d in peers:
        d["scope"] = peer_scopes.get(d["scope_id"])
    did = [d["delivery_id"] for d in deliveries] + [d["delivery_id"] for d in peers]

    def visible(db: str, table: str, date_col: str = "reported_on", where: str = "delivery_id",
                ids: list[str] = did) -> tuple[list[dict], int]:
        rows = _rows(db, f"SELECT * FROM {table} WHERE {where} IN ({_in(ids)})", tuple(ids)) if ids else []
        keep = [r for r in rows if r[date_col] <= as_of]
        return keep, len(rows) - len(keep)

    outcomes, h1 = visible("outcome_reports", "outcome_reports")
    secondary, h2 = visible("secondary_reports", "secondary_reports")
    limits, h3 = visible("ad_limits", "ad_limits", where="scope_id", ids=scope_ids)
    ab, h4 = visible("ab_tests", "ab_tests")
    segments, h5 = visible("video_segment_metrics", "video_segment_metrics")
    return CaseData(request={k: v for k, v in req.items() if not k.startswith("_")},
                    brief=_briefs().get(req["campaign_id"], ""), scopes=scopes, deliveries=deliveries, ads=ads,
                    outcome_reports=outcomes, secondary_reports=secondary, ad_limits=limits, ab_tests=ab,
                    video_segments=segments, peer_deliveries=peers,
                    withheld_after_cutoff={"outcome_reports": h1, "secondary_reports": h2, "ad_limits": h3,
                                           "ab_tests": h4, "video_segments": h5})


# ----------------------------------------------------------------------------- hard constraints (shared with the evaluator)
def ad_limit_in_force(d: CaseData, scope_id: str, ad_id: str) -> float | None:
    """Latest ad-specific spend limit effective at as_of (None: no ad limit)."""
    rows = [r for r in d.ad_limits if r["scope_id"] == scope_id and r["ad_id"] == ad_id
            and r["effective_on"] <= d.as_of and r["max_spend_usd"] is not None]
    if not rows:
        return None
    return max(rows, key=lambda r: (r["effective_on"], r["reported_on"]))["max_spend_usd"]


def settled_secondary_rate(d: CaseData, scope_id: str, ad_id: str) -> float | None:
    """Pooled settled rate (percent) of the request's secondary metric; latest report per delivery."""
    metric = d.request["secondary_metric"]
    dels = {x["delivery_id"] for x in d.deliveries if x["scope_id"] == scope_id and x["ad_id"] == ad_id}
    latest: dict[str, dict] = {}
    for r in d.secondary_reports:
        if r["delivery_id"] in dels and r["metric"] == metric and r["numerator"] is not None and r["denominator"]:
            if r["delivery_id"] not in latest or r["reported_on"] > latest[r["delivery_id"]]["reported_on"]:
                latest[r["delivery_id"]] = r
    if not latest:
        return None
    num = sum(r["numerator"] for r in latest.values())
    den = sum(r["denominator"] for r in latest.values())
    return 100.0 * num / den if den else None


def meets(rate: float, op: str, limit: float) -> bool:
    return rate <= limit + 1e-9 if op == "<=" else rate >= limit - 1e-9


def allocation_constraints(d: CaseData) -> list[dict[str, Any]]:
    """Per campaign ad x eligible scope where the ad ran: the most that may be allocated and whether the
    settled secondary metric allows funding it. Computed in code from the records."""
    op, limit = d.request["secondary_operator"], float(d.request["secondary_limit_pct"])
    scopes = {s["scope_id"]: s for s in d.scopes}
    out = []
    for scope_id, ad_id in sorted({(x["scope_id"], x["ad_id"]) for x in d.deliveries}):
        s, ad = scopes.get(scope_id), d.ads.get(ad_id)
        if not s or s["eligible"] != 1 or not ad or ad["ad_source"] != "campaign":
            continue
        caps = [c for c in (s["max_spend_usd"], ad_limit_in_force(d, scope_id, ad_id)) if c is not None]
        rate = settled_secondary_rate(d, scope_id, ad_id)
        out.append({"ad_id": ad_id, "scope_id": scope_id,
                    "max_allocation_usd": min(caps) if caps else None,
                    "scope_cap_usd": s["max_spend_usd"], "ad_limit_usd": ad_limit_in_force(d, scope_id, ad_id),
                    "settled_secondary_pct": None if rate is None else round(rate, 2),
                    "secondary_rule": f"{op} {limit:g}",
                    "fundable": rate is not None and meets(rate, op, limit)})
    return out


# ----------------------------------------------------------------------------- the tool
class CaseEvidenceArgs(BaseModel):
    case_id: str = Field(description="Request id, e.g. case_01")


def get_case_evidence(case_id: str) -> dict[str, Any]:
    """Everything the agent may use for this case, as of its cutoff."""
    d = load_case_data(case_id)
    used_ads = {x["ad_id"] for x in d.deliveries + d.peer_deliveries}
    ads = {a: {"ad_source": r["ad_source"], "brand": r["brand"], "cta": r["cta"],
               "ad_copy": (r["ad_copy"] or "")[:400], "media": _media_kind(r["media_path"])}
           for a, r in d.ads.items() if a in used_ads}
    return {
        "request": d.request, "brief": d.brief, "scopes": d.scopes, "ads": ads,
        "deliveries": d.deliveries, "peer_deliveries": d.peer_deliveries,
        "outcome_reports": d.outcome_reports, "secondary_reports": d.secondary_reports,
        "ad_limits": d.ad_limits, "ab_tests": d.ab_tests, "video_segments": d.video_segments,
        "withheld_after_cutoff": d.withheld_after_cutoff,
        "allocation_constraints": allocation_constraints(d),
        "notes": ["allocation_constraints is computed in code: fund only pairs with fundable=true, never above "
                  "max_allocation_usd, and keep each scope's total within scope_cap_usd. Anything else is removed "
                  "from the plan.","Only records reported on or before as_of are listed.",
                  "A report with null count/numerator and a settles_on date is still pending.",
                  "Several reports for the same delivery and metric can exist; read measurement_definition "
                  "to pick the one that matches the success event."],
    }


def _media_kind(path: str | None) -> str:
    paths = [p for p in (path or "").splitlines() if p.strip()]
    if not paths:
        return "text_only"
    if len(paths) > 1:
        return f"carousel ({len(paths)} images)"
    return "video" if paths[0].lower().endswith((".mp4", ".mov", ".webm")) else "image"
