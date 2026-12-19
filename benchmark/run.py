#!/usr/bin/env python3
"""Token benchmark: baseline system prompt vs. Jezgra / Obsidian Sharp.

Calls the Claude Code CLI in headless mode (`claude -p`) with tools, MCP,
settings and slash commands disabled, replacing the system prompt with the
one under test. Each call's usage (input incl. cache, output, thinking) is
appended as one JSON line to the output file.

Usage: python3 benchmark/run.py --models claude-haiku-5-5 --reps 2 --jobs 6
"""
import argparse
import json
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = json.loads((ROOT / "benchmark" / "prompts.json").read_text())

CONDITIONS = {
    "baseline": SPEC["baseline_system_prompt"],
    "jezgra": (ROOT / "jezgra.md").read_text(),
    "sharp-en": (ROOT / "profiles" / "obsidian-sharp-en.md").read_text(),
}


def call(model, system_prompt, prompt, workdir, resume=None, persist=False):
    cmd = [
        "claude", "-p",
        "--setting-sources", "",
        "--tools", "",
        "--strict-mcp-config",
        "--disable-slash-commands",
        "--model", model,
        "--system-prompt", system_prompt,
        "--output-format", "json",
    ]
    cmd += ["--resume", resume] if resume else []
    cmd += [] if persist else ["--no-session-persistence"]
    cmd.append(prompt)
    for attempt in range(3):
        p = subprocess.run(cmd, cwd=workdir,
                           capture_output=True, text=True, timeout=600)
        try:
            d = json.loads(p.stdout)
        except json.JSONDecodeError:
            d = {"is_error": True, "result": p.stdout[-500:] + p.stderr[-500:]}
        if not d.get("is_error"):
            return d
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"claude failed: {d.get('result')!r}")


def usage_row(d):
    u = d["usage"]
    inp = u["input_tokens"] + u["cache_creation_input_tokens"] + u["cache_read_input_tokens"]
    return {
        "input_tokens": inp,
        "output_tokens": u["output_tokens"],
        "thinking_tokens": u.get("output_tokens_details", {}).get("thinking_tokens", 0),
        "cost_usd": d.get("total_cost_usd"),
        "result": d.get("result", ""),
    }


def single(model, cond, item, rep, base):
    d = call(model, CONDITIONS[cond], item["prompt"], base)
    return [{"kind": "single", "model": model, "condition": cond, "id": item["id"],
             "rep": rep, "turn": 1, **usage_row(d)}]


def multi(model, cond, item, rep, base):
    workdir = tempfile.mkdtemp(prefix="bench-", dir=base)
    rows, session = [], None
    for i, turn in enumerate(item["turns"], 1):
        d = call(model, CONDITIONS[cond], turn, workdir, resume=session, persist=True)
        session = d["session_id"]
        rows.append({"kind": "multi", "model": model, "condition": cond, "id": item["id"],
                     "rep": rep, "turn": i, **usage_row(d)})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["claude-haiku-5-5", "claude-sonnet-5-5"])
    ap.add_argument("--conditions", nargs="+", default=list(CONDITIONS))
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--skip-multi", action="store_true")
    ap.add_argument("--out", default=str(ROOT / "benchmark" / "results" / "raw.jsonl"))
    a = ap.parse_args()

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    base = tempfile.mkdtemp(prefix="terminator-dry-bench-")
    jobs = []
    with ThreadPoolExecutor(a.jobs) as ex:
        for m in a.models:
            for c in a.conditions:
                for r in range(1, a.reps + 1):
                    jobs += [ex.submit(single, m, c, it, r, base) for it in SPEC["single_turn"]]
                    if not a.skip_multi:
                        jobs += [ex.submit(multi, m, c, it, r, base) for it in SPEC["multi_turn"]]
        done = 0
        with out.open("a") as f:
            for fut in as_completed(jobs):
                for row in fut.result():
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                done += 1
                print(f"{done}/{len(jobs)}", file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
