"""Generate output.csv: one campaign plan per request.

    python main.py                                   # all 500 scored requests, profile agent_main
    python main.py --profile <name> --limit 20       # quick partial run
    python main.py --cases case_36,case_37 --out ../output_partial.csv

Each case gets a JSONL trace under traces/runs/<run_id>/. A case that fails is retried on the
next run (finished rows are reused from --out unless --fresh), so long runs can be resumed.
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from agent import AGENT_PROFILE  # noqa: E402
from agent.planner import OUTPUT_COLUMNS, plan_case  # noqa: E402
from llm import LEDGER, get_client, load_pricing  # noqa: E402
from tools.evidence import all_case_ids, request_row  # noqa: E402
from traces import Tracer  # noqa: E402

REPO = Path(__file__).resolve().parent.parent


def run_cases(case_ids: list[str], profile: str, run_id: str, workers: int = 1,
              trace_dir: Path | None = None, no_fallback: bool = False) -> tuple[dict[str, dict[str, str]], dict[str, str]]:
    """Plan each case under a tracer. Returns (rows by case_id, errors by case_id).
    no_fallback=True pins the run to the profile's own model (used when comparing models)."""
    rows, errors = {}, {}
    agent = get_client(profile, no_fallback=True) if no_fallback else profile

    def one(case_id: str):
        req = request_row(case_id)
        kw = {"base_dir": trace_dir} if trace_dir else {}
        with Tracer.for_case(run_id, case_id, {"profile": profile, "question": req["question"], "as_of": req["as_of"],
                                                "budget_usd": req["budget_usd"]}, **kw):
            return plan_case(case_id, agent)

    with ThreadPoolExecutor(max_workers=max(workers, 1)) as pool:
        futures = {pool.submit(one, c): c for c in case_ids}
        for fut in as_completed(futures):
            c = futures[fut]
            try:
                rows[c] = fut.result()
            except Exception as e:  # noqa: BLE001 - recorded, run continues
                errors[c] = f"{type(e).__name__}: {e}"
    return rows, errors


def write_csv(path: Path, rows: dict[str, dict[str, str]], order: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=OUTPUT_COLUMNS, lineterminator="\n")
        w.writeheader()
        for c in order:
            if c in rows:
                w.writerow(rows[c])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", default=AGENT_PROFILE)
    ap.add_argument("--cases", help="comma-separated case ids (default: all scored requests)")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--out", type=Path, default=REPO / "output.csv")
    ap.add_argument("--fresh", action="store_true", help="ignore rows already in --out")
    args = ap.parse_args()

    order = args.cases.split(",") if args.cases else all_case_ids()
    order = order[: args.limit] if args.limit else order
    done: dict[str, dict[str, str]] = {}
    if args.out.exists() and not args.fresh:
        with args.out.open(encoding="utf-8") as fh:
            done = {r["case_id"]: r for r in csv.DictReader(fh)}
    todo = [c for c in order if c not in done]
    run_id = f"main-{args.profile}-{time.strftime('%Y%m%d-%H%M%S')}"
    print(f"{len(order)} requests, {len(done)} reused, {len(todo)} to plan with profile {args.profile} ({run_id})")
    rows, errors = run_cases(todo, args.profile, run_id, args.workers)
    write_csv(args.out, {**done, **rows}, order)
    print(f"wrote {args.out} ({len(done) + len(rows)}/{len(order)} rows); failed: {len(errors)}")
    for c, e in sorted(errors.items()):
        print(f"  {c}: {e[:200]}")
    print(LEDGER.to_markdown(n_requests=max(len(todo), 1), pricing=load_pricing()))
    if not args.cases and not args.limit:  # full run: check the file against the published contract
        from evals.validate_output import main as validate_main

        print("\nValidating against the output contract:")
        if validate_main([str(args.out)]) != 0:
            return 1
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
