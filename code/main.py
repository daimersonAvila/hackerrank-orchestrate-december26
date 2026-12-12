"""Generate output.csv: one campaign plan per request.

    python main.py                                       # all 500 scored requests, profile agent_main
    python main.py --profile agent_alt,agent_main        # pool: split the work across several profiles
    python main.py --profile <name> --limit 20           # quick partial run
    python main.py --cases case_36,case_37 --out ../output_partial.csv

Throughput on rate-limited tiers comes from the pool, not from --workers: each profile/model has its
own requests-per-minute and per-day quota. The run
  1. replays every case whose responses are already in the response cache (instant, no quota);
  2. plans the rest from a shared queue, one worker set per profile; a profile whose daily quota is
     exhausted stops and the others keep going; if every profile is exhausted the run stops cleanly;
  3. saves output.csv after every finished case (atomic write), so Ctrl+C or a crash loses nothing:
     rerun the same command to continue. Finished rows in --out are reused unless --fresh.
Each case gets a JSONL trace under traces/runs/<run_id>/; full runs are validated at the end.
"""
from __future__ import annotations

import argparse
import csv
import os
import queue
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from agent import AGENT_PROFILE  # noqa: E402
from agent.planner import OUTPUT_COLUMNS, plan_case  # noqa: E402
from llm import LEDGER, FallbackExhaustedError, QuotaExhaustedError, get_client, load_pricing  # noqa: E402
from llm.cache import CacheMiss, cache_only  # noqa: E402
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
    """Atomic write (tmp file + replace): an interrupted run never leaves a half-written output.csv."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=OUTPUT_COLUMNS, lineterminator="\n")
        w.writeheader()
        for c in order:
            if c in rows:
                w.writerow(rows[c])
    os.replace(tmp, path)


def _is_quota(e: BaseException) -> bool:
    if isinstance(e, QuotaExhaustedError):
        return True
    if isinstance(e, FallbackExhaustedError):
        return bool(e.errors) and all(isinstance(x, QuotaExhaustedError) for _, x in e.errors)
    return False


class Progress:
    def __init__(self, total: int, done: int):
        self.total, self.done, self.failed, self.start, self.new = total, done, 0, time.monotonic(), 0
        self.lock = threading.Lock()

    def tick(self, case_id: str, profile: str, ok: bool, secs: float, note: str = "") -> None:
        with self.lock:
            self.done += ok
            self.failed += not ok
            self.new += ok
            rate = self.new / max(time.monotonic() - self.start, 1e-6) * 60
            left = self.total - self.done
            eta = f"{left / rate:.0f} min" if rate > 0 and left else "-"
            print(f"[{self.done}/{self.total}] {case_id:<9} {'ok ' if ok else 'ERR'} {profile:<12} {secs:5.1f}s | "
                  f"{rate:4.1f} cases/min | ETA {eta} | failed {self.failed}{(' | ' + note) if note else ''}",
                  flush=True)


TRACE_DIR: Path | None = None  # set from --trace-dir


def plan_with_trace(case_id: str, agent, profile_name: str, run_id: str) -> dict[str, str]:
    req = request_row(case_id)
    kw = {"base_dir": TRACE_DIR} if TRACE_DIR else {}
    with Tracer.for_case(run_id, case_id, {"profile": profile_name, "question": req["question"],
                                           "as_of": req["as_of"], "budget_usd": req["budget_usd"]}, **kw):
        return plan_case(case_id, agent)


def run_pool(todo: list[str], profiles: list[str], run_id: str, workers: int, save, progress: Progress,
             stop: threading.Event) -> tuple[dict[str, str], list[str], set[str]]:
    """Plan `todo` from a shared queue with `workers` threads per profile.
    Returns (errors by case, cases left pending, profiles whose quota ran out)."""
    q: queue.Queue[str] = queue.Queue()
    for c in todo:
        q.put(c)
    errors: dict[str, str] = {}
    exhausted: set[str] = set()
    lock = threading.Lock()

    def worker(profile_name: str):
        while not stop.is_set() and profile_name not in exhausted:
            try:
                case_id = q.get_nowait()
            except queue.Empty:
                return
            t0 = time.monotonic()
            try:
                row = plan_with_trace(case_id, profile_name, profile_name, run_id)
            except Exception as e:  # noqa: BLE001
                if _is_quota(e):
                    with lock:
                        exhausted.add(profile_name)
                    q.put(case_id)  # someone else (or a later run) takes it
                    print(f"  quota exhausted for {profile_name}: {str(e)[:140]}", flush=True)
                    return
                with lock:
                    errors[case_id] = f"{type(e).__name__}: {e}"
                progress.tick(case_id, profile_name, False, time.monotonic() - t0, str(e)[:100])
                continue
            save(case_id, row)
            with lock:
                errors.pop(case_id, None)
            progress.tick(case_id, profile_name, True, time.monotonic() - t0)

    while not q.empty() and not stop.is_set():
        alive = [p for p in profiles if p not in exhausted]
        if not alive:
            break
        threads = [threading.Thread(target=worker, args=(p,), daemon=True) for p in alive for _ in range(max(workers, 1))]
        for t in threads:
            t.start()
        while any(t.is_alive() for t in threads):
            for t in threads:
                t.join(timeout=0.5)  # short joins keep Ctrl+C responsive
    pending = []
    while not q.empty():
        pending.append(q.get_nowait())
    return errors, pending, exhausted


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", default=AGENT_PROFILE, help="profile, or comma-separated profiles to pool")
    ap.add_argument("--cases", help="comma-separated case ids (default: all scored requests)")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--workers", type=int, default=1, help="threads per profile (rate limits are per model)")
    ap.add_argument("--out", type=Path, default=REPO / "output.csv")
    ap.add_argument("--fresh", action="store_true", help="ignore rows already in --out")
    ap.add_argument("--no-replay", action="store_true", help="skip the cache replay phase")
    ap.add_argument("--trace-dir", type=Path, help="where to write traces (default traces/runs)")
    args = ap.parse_args(argv)
    global TRACE_DIR
    TRACE_DIR = args.trace_dir

    profiles = [p.strip() for p in args.profile.split(",") if p.strip()]
    order = args.cases.split(",") if args.cases else all_case_ids()
    order = order[: args.limit] if args.limit else order
    rows: dict[str, dict[str, str]] = {}
    if args.out.exists() and not args.fresh:
        with args.out.open(encoding="utf-8") as fh:
            rows = {r["case_id"]: r for r in csv.DictReader(fh) if r["case_id"] in set(order)}
    todo = [c for c in order if c not in rows]
    run_id = f"main-{'+'.join(profiles)}-{time.strftime('%Y%m%d-%H%M%S')}"
    print(f"{len(order)} requests, {len(rows)} already in {args.out.name}, {len(todo)} to plan "
          f"with {', '.join(profiles)} ({run_id})", flush=True)

    lock = threading.Lock()

    def save(case_id: str, row: dict[str, str]) -> None:
        with lock:
            rows[case_id] = row
            write_csv(args.out, rows, order)

    progress = Progress(len(order), len(rows))
    stop = threading.Event()
    errors: dict[str, str] = {}
    pending: list[str] = []
    exhausted: set[str] = set()
    try:
        # 1. replay finished work from the response cache (no API calls)
        if todo and not args.no_replay:
            replayed = 0
            for c in list(todo):
                for p in profiles:
                    t0 = time.monotonic()
                    try:
                        with cache_only():
                            row = plan_with_trace(c, p, p, run_id)
                    except CacheMiss:
                        continue
                    except Exception:  # noqa: BLE001 - replanned live below
                        continue
                    save(c, row)
                    progress.tick(c, p, True, time.monotonic() - t0, "from cache")
                    replayed += 1
                    break
            todo = [c for c in todo if c not in rows]
            print(f"replayed {replayed} case(s) from the cache; {len(todo)} to plan live", flush=True)
        # 2. live planning across the pool
        if todo:
            errors, pending, exhausted = run_pool(todo, profiles, run_id, args.workers, save, progress, stop)
    except KeyboardInterrupt:
        stop.set()
        print("\ninterrupted: finished rows are saved; rerun the same command to continue", flush=True)
        return 130

    left = [c for c in order if c not in rows]
    print(f"\nwrote {args.out} ({len(rows)}/{len(order)} rows); failed: {len(errors)}; "
          f"pending (quota): {len(pending)}", flush=True)
    for c, e in sorted(errors.items()):
        print(f"  {c}: {e[:200]}")
    if exhausted:
        print(f"daily quota exhausted for: {', '.join(sorted(exhausted))}. Rerun the same command when it resets "
              "(or add another profile) to finish the remaining cases.")
    print(LEDGER.to_markdown(n_requests=max(progress.new, 1), pricing=load_pricing()))
    if not left and not args.cases and not args.limit:  # complete full run: check the published contract
        from evals.validate_output import main as validate_main

        print("\nValidating against the output contract:")
        if validate_main([str(args.out)]) != 0:
            return 1
    return 0 if not left else 1


if __name__ == "__main__":
    sys.exit(main())
