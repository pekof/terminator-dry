#!/usr/bin/env python3
"""Token benchmark for Gemini models via Antigravity CLI (`agy`).

Runs the same `benchmark/prompts.json` test set used by `benchmark/run.py`
(baseline system prompt vs. `jezgra.md` vs. `profiles/obsidian-sharp-en.md`).

Each run executes inside a fresh temporary git repository containing only a
`GEMINI.md` file for the condition under test (`--disable-slash-commands`),
so workspace rules are isolated while Antigravity's fixed CLI harness cancels
out across conditions. Multi-turn conversations resume with `-r <id>` and
convert `agy`'s cumulative usage counters into per-turn deltas so rows match
the schema of `benchmark/results/raw.jsonl`.

Usage:
    python3 benchmark/run_gemini.py --models gemini-4-carbon-medium gemini-4-neon-medium --reps 2 --jobs 4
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

def load_conditions(git_ref=None):
    def read_file(rel):
        if git_ref:
            return subprocess.check_output(["git", "-C", str(ROOT), "show", f"{git_ref}:{rel}"], text=True)
        return (ROOT / rel).read_text()

    return {
        "baseline": SPEC["baseline_system_prompt"] + "\n",
        "jezgra": read_file("jezgra.md"),
        "sharp-en": read_file("profiles/obsidian-sharp-en.md"),
    }


def make_workdir(base, cond, conditions):
    td = Path(tempfile.mkdtemp(prefix=f"agy-{cond}-", dir=base))
    subprocess.run(["git", "init", "-q"], cwd=td, check=True)
    (td / "GEMINI.md").write_text(conditions[cond])
    return td


def call(model, prompt, workdir, conversation_id=None):
    cmd = [
        "agy",
        "--output-format", "json",
        "--disable-slash-commands",
        "--model", model,
    ]
    if conversation_id:
        cmd += ["-r", conversation_id]
    cmd.append(f"-p={prompt}")
    last_err = None
    for attempt in range(4):
        p = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=600)
        try:
            d = json.loads(p.stdout)
        except json.JSONDecodeError:
            d = {"status": "ERROR", "error": (p.stdout[-500:] + p.stderr[-500:]).strip()}
        if d.get("status") == "SUCCESS" and "usage" in d:
            return d
        last_err = d
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"agy failed for {model}: {last_err!r}")


def usage_delta(cur_u, prev_u=None):
    prev_u = prev_u or {}
    raw_in = cur_u.get("input_tokens", 0) - prev_u.get("input_tokens", 0)
    cache_read = cur_u.get("cache_read_tokens", 0) - prev_u.get("cache_read_tokens", 0)
    return {
        # Match benchmark/run.py schema: input_tokens = full prompt including cache reads
        "input_tokens": raw_in + cache_read,
        "output_tokens": cur_u.get("output_tokens", 0) - prev_u.get("output_tokens", 0),
        "thinking_tokens": cur_u.get("thinking_tokens", 0) - prev_u.get("thinking_tokens", 0),
        "cache_read_tokens": cache_read,
    }


def single(model, cond, item, rep, base, conditions):
    wd = make_workdir(base, cond, conditions)
    d = call(model, item["prompt"], wd)
    u = usage_delta(d["usage"])
    return [{
        "kind": "single",
        "model": model,
        "condition": cond,
        "id": item["id"],
        "rep": rep,
        "turn": 1,
        "cost_usd": None,
        "result": d.get("response", ""),
        **u,
    }]


def multi(model, cond, item, rep, base, conditions):
    wd = make_workdir(base, cond, conditions)
    rows, cid, prev_u = [], None, None
    for i, turn in enumerate(item["turns"], 1):
        d = call(model, turn, wd, conversation_id=cid)
        cid = d["conversation_id"]
        u = usage_delta(d["usage"], prev_u)
        prev_u = d["usage"]
        rows.append({
            "kind": "multi",
            "model": model,
            "condition": cond,
            "id": item["id"],
            "rep": rep,
            "turn": i,
            "cost_usd": None,
            "result": d.get("response", ""),
            **u,
        })
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["gemini-4-carbon-medium", "gemini-4-neon-medium"])
    ap.add_argument("--conditions", nargs="+", default=["baseline", "jezgra", "sharp-en"])
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--ref", default=None, help="Optional git ref to load jezgra.md and profiles from")
    ap.add_argument("--skip-multi", action="store_true")
    ap.add_argument("--out", default=str(ROOT / "benchmark" / "results" / "raw-gemini.jsonl"))
    a = ap.parse_args()

    conditions = load_conditions(a.ref)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    # Resume-safe: skip (kind, model, condition, id, rep) already present in output file
    existing = set()
    if out.exists():
        for line in out.open():
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("turn") == 1:
                existing.add((r["kind"], r["model"], r["condition"], r["id"], r["rep"]))

    with tempfile.TemporaryDirectory(prefix="terminator-dry-gemini-") as base:
        jobs = []
        with ThreadPoolExecutor(a.jobs) as ex:
            for m in a.models:
                for c in a.conditions:
                    for r in range(1, a.reps + 1):
                        for it in SPEC["single_turn"]:
                            if ("single", m, c, it["id"], r) not in existing:
                                jobs.append(ex.submit(single, m, c, it, r, base, conditions))
                        if not a.skip_multi:
                            for it in SPEC["multi_turn"]:
                                if ("multi", m, c, it["id"], r) not in existing:
                                    jobs.append(ex.submit(multi, m, c, it, r, base, conditions))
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
