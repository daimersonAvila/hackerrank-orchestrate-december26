"""Three real requests through the configured profiles (needs the API keys in env or code/.env).

    python scripts/smoke_live.py            # from code/
    python scripts/smoke_live.py --fresh    # bypass the response cache (forces real calls)

1. inspect_creative on an image ad          -> profile "vision"
2. inspect_creative on a video at 3 s / 4 s -> profile "vision"
3. agent loop that must call inspect_creative and answer in a schema -> profile "agent_main"
Writes smoke_live_output.json and prints the usage table. Exit code 1 if a check fails.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pydantic import BaseModel  # noqa: E402

from agent import AGENT_PROFILE, run_agent_loop  # noqa: E402
from llm import LEDGER, Message, load_pricing, profile, registry  # noqa: E402
from tools import inspect_creative  # noqa: E402
from tools import registry as tool_registry  # noqa: E402
from tools.inspect_creative import VISION_PROFILE  # noqa: E402
from traces import DEFAULT_DIR, Tracer, load_run  # noqa: E402


_KEY_ENV = {"anthropic": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY", "openai-responses": "OPENAI_API_KEY"}


class OpeningAnswer(BaseModel):
    ad_id: str
    reference: str  # timestamp or image label the agent relied on
    summary: str


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fresh", action="store_true", help="do not read or write the response cache")
    args = ap.parse_args()
    if args.fresh:
        cfg = registry.get_config()
        cfg.defaults.cache = False
        for p in cfg.profiles.values():
            p.cache = False

    missing = set()
    for name in (VISION_PROFILE, AGENT_PROFILE):
        p = profile(name)
        key_env = p.api_key_env or _KEY_ENV.get(p.provider)
        ok_key = p.provider == "mock" or bool(key_env and os.environ.get(key_env))
        print(f"profile {name}: {p.provider} / {p.model}  key {key_env}: {'set' if ok_key else 'MISSING'}")
        if not ok_key:
            missing.add(key_env)
    if missing:
        names = ", ".join(sorted(missing))
        print(f"\nMissing {names}. Either create code/.env (copy .env.example) with e.g.\n"
              f"    {sorted(missing)[0]}=<your key>\n"
              f"or set it for this terminal:\n"
              f"    PowerShell:  $env:{sorted(missing)[0]} = \"<your key>\"\n"
              f"    bash/zsh:    export {sorted(missing)[0]}=<your key>")
        return 2

    results, ok = {}, True
    run_id = "smoke-" + time.strftime("%Y%m%d-%H%M%S")
    trace_dir = Path(getattr(main, "trace_dir", DEFAULT_DIR))

    def check(label: str, cond: bool, detail: str = "") -> None:
        nonlocal ok
        ok &= cond
        print(f"  [{'OK' if cond else 'FAIL'}] {label} {detail}")

    t = time.monotonic()
    with Tracer.for_case(run_id, "smoke_1_image", {"step": "inspect_creative image"}, trace_dir):
        r1 = inspect_creative("ad_28", question="What offer and call to action does the image show?")
    results["1_image"] = r1.model_dump()
    print(f"\n1) image ad_28 ({time.monotonic() - t:.1f}s): {r1.answer}")
    check("image inspected", r1.inspected == ["image"] and bool(r1.observations))

    t = time.monotonic()
    with Tracer.for_case(run_id, "smoke_2_video", {"step": "inspect_creative video"}, trace_dir):
        r2 = inspect_creative("ad_13", question="What is on screen at each frame? Is a phone visible?",
                              timestamps_s=[3, 4])
    results["2_video"] = r2.model_dump()
    print(f"\n2) video ad_13 ({time.monotonic() - t:.1f}s): {r2.answer}")
    check("two frames inspected", r2.inspected == ["00:03.0", "00:04.0"])
    check("observations cite frame labels", any(o.reference in r2.inspected for o in r2.observations),
          str([o.reference for o in r2.observations]))

    t = time.monotonic()
    with Tracer.for_case(run_id, "smoke_3_agent", {"step": "agent loop"}, trace_dir):
        res = run_agent_loop(AGENT_PROFILE, [
            Message.system("You review ad creatives. Use the inspect_creative tool before answering; "
                           "cite the reference it returns."),
            Message.user("In Starbucks video ad_13, around which second does the order-ahead phone shot appear? "
                         "Inspect seconds 2 to 5.")], tool_registry(), OpeningAnswer, max_turns=5)
    results["3_agent"] = {"answer": res.parsed.model_dump() if res.parsed else None,
                          "trace": [s.__dict__ for s in res.trace], "turns": res.turns}
    print(f"\n3) agent ({time.monotonic() - t:.1f}s, {res.turns} turns): {res.parsed}")
    check("agent called inspect_creative", "inspect_creative" in res.tools_used, str(res.tools_used))
    check("structured answer about ad_13", bool(res.parsed) and res.parsed.ad_id == "ad_13")

    run = load_run(trace_dir / run_id)  # re-reads every line through the trace schema
    check("traces valid", len(run) == 3 and all(ct.end and ct.end.status == "ok" for ct in run.values()),
          f"{trace_dir / run_id}")
    out = Path(__file__).resolve().parents[1] / "smoke_live_output.json"
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    print(f"\n{LEDGER.to_markdown(n_requests=3, pricing=load_pricing())}\n\nwrote {out}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
