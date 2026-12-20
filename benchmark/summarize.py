#!/usr/bin/env python3
"""Summarize benchmark/results/raw.jsonl into Markdown tables."""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent
raw = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results" / "raw.jsonl"
rows = [json.loads(l) for l in raw.open() if l.strip()]

KNOWN_ORDER = [
    "claude-haiku-5-5",
    "claude-sonnet-5-5",
    "claude-opus-5-5",
    "gemini-4-carbon-medium",
    "gemini-4-neon-medium",
]
MODELS = [m for m in KNOWN_ORDER if any(r["model"] == m for r in rows)]
MODELS += [m for m in dict.fromkeys(r["model"] for r in rows) if m not in MODELS]
IS_CLAUDE = all(m.startswith("claude-") for m in MODELS)
CONDS = ["baseline", "jezgra", "sharp-en"]
OUT_W = 5  # output tokens priced at 5x input on current Claude list prices
CACHE_W = 0.1  # cache reads are priced at 0.1x input


def words(text):
    return len(re.findall(r"\w+", text))


def pct(new, old):
    return f"{(new - old) / old * 100:+.0f} %" if old else "—"


def sys_extra():
    """Extra input tokens per call the protocol adds over the baseline (single-turn medians)."""
    t = defaultdict(list)
    for r in rows:
        if r["kind"] == "single":
            t[(r["model"], r["condition"])].append(r["input_tokens"])
    agg_fn = mean if IS_CLAUDE else median
    return {k: agg_fn(v) - agg_fn(t[(k[0], "baseline")]) for k, v in t.items()}


SYS = sys_extra()


def agg(kind):
    """Per model/condition: mean per prompt (single) or per conversation (multi)."""
    by = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
    for r in rows:
        if r["kind"] != kind:
            continue
        k = (r["id"], r["rep"])
        b = by[(r["model"], r["condition"])][k]
        b["in"] += r["input_tokens"]
        b["out"] += r["output_tokens"]
        b["think"] += r["thinking_tokens"]
        b["vis"] += r["output_tokens"] - r["thinking_tokens"]
        b["words"] += words(r["result"])
        b["cached_in"] += r["input_tokens"] - (1 - CACHE_W) * SYS[(r["model"], r["condition"])]
    res = {}
    for key, units in by.items():
        u = list(units.values())
        res[key] = {f: mean(x[f] for x in u) for f in ["in", "out", "think", "vis", "words", "cached_in"]}
        res[key]["n"] = len(u)
        res[key]["cost"] = res[key]["in"] + OUT_W * res[key]["out"]
        res[key]["ccost"] = res[key]["cached_in"] + OUT_W * res[key]["out"]
    return res


def table(kind, title, unit):
    a = agg(kind)
    print(f"### {title}\n")
    print(f"Mean per {unit}. Δ is relative to the baseline for the same model.\n")
    if IS_CLAUDE:
        print("| Model | Condition | n | Input | Output | of which thinking | Visible words | Weighted cost¹ | Δ input | Δ output | Δ words | Δ cost | Δ cost, cached protocol² |")
        print("| :-- | :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |")
        for m in MODELS:
            base = a.get((m, "baseline"))
            for c in CONDS:
                x = a.get((m, c))
                if not x or not base:
                    continue
                d = (lambda f: "—") if c == "baseline" else (lambda f: pct(x[f], base[f]))
                print(f"| {m.removeprefix('claude-')} | {c} | {x['n']} | {x['in']:.0f} | {x['out']:.0f} | "
                      f"{x['think']:.0f} | {x['words']:.0f} | {x['cost']:.0f} | {d('in')} | {d('out')} | "
                      f"{d('words')} | {d('cost')} | {d('ccost')} |")
    else:
        print("| Model | Condition | n | Input (incl. CLI harness) | Output | of which thinking | Visible output | Visible words | Δ output | Δ visible output | Δ words |")
        print("| :-- | :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: |")
        for m in MODELS:
            base = a.get((m, "baseline"))
            for c in CONDS:
                x = a.get((m, c))
                if not x or not base:
                    continue
                d = (lambda f: "—") if c == "baseline" else (lambda f: pct(x[f], base[f]))
                print(f"| {m} | {c} | {x['n']} | {x['in']:.0f} | {x['out']:.0f} | "
                      f"{x['think']:.0f} | {x['vis']:.0f} | {x['words']:.0f} | {d('out')} | {d('vis')} | {d('words')} |")
    print()


def per_prompt():
    print("### Visible words per prompt (single turn, all models pooled)\n")
    w = defaultdict(list)
    for r in rows:
        if r["kind"] == "single":
            w[(r["id"], r["condition"])].append(words(r["result"]))
    ids = list(dict.fromkeys(r["id"] for r in rows if r["kind"] == "single"))
    print("| Prompt | baseline | jezgra | sharp-en | Δ jezgra | Δ sharp-en |")
    print("| :-- | --: | --: | --: | --: | --: |")
    for i in ids:
        b, j, s = (mean(w[(i, c)]) if w[(i, c)] else 0 for c in CONDS)
        print(f"| {i} | {b:.0f} | {j:.0f} | {s:.0f} | {pct(j, b)} | {pct(s, b)} |")
    print()


def stardate():
    print("### StarDate line compliance (rule 9, first turn)\n")
    print("| Model | jezgra | sharp-en |")
    print("| :-- | --: | --: |")
    for m in MODELS:
        cells = []
        for c in ["jezgra", "sharp-en"]:
            f = [r for r in rows if r["model"] == m and r["condition"] == c and r["turn"] == 1]
            ok = sum(bool(re.match(r"\s*StarDate-\d{4}-\d{2}-\d{2}", r["result"])) for r in f)
            cells.append(f"{ok}/{len(f)}")
        print(f"| {m.removeprefix('claude-')} | {' | '.join(cells)} |")
    print()


print(f"Calls: {len(rows)} · source: `{raw.name}`\n")
print("Protocol size (extra input tokens per call over baseline): " + ", ".join(
    f"{c} {mean(v for (m, cc), v in SYS.items() if cc == c):.0f}" for c in CONDS[1:]) + "\n")
table("single", "Single-turn prompts", "prompt")
table("multi", "Four-turn conversations (cumulative over all turns)", "conversation")
per_prompt()
stardate()
if IS_CLAUDE:
    print("¹ Weighted cost = input + 5 × output tokens (output is priced 5× input on current Claude list prices). "
          "Output includes thinking tokens, which are billed as output.\n\n"
          "² Same, with the protocol's extra system-prompt tokens billed as cache reads (0.1× input), "
          "as they are when prompt caching is on (claude.ai, Claude Code and most API clients cache the system prompt).")
else:
    print("Measured through Antigravity CLI (`agy -p`, isolated `GEMINI.md` per run). "
          "`agy` injects ~12,750 tokens of fixed agent-harness context per call and keeps built-in tools enabled "
          "(17 of 288 calls triggered an internal tool step); preview models have no published per-token list price, "
          "so net cost is omitted here. `Output` includes `thinking_tokens`; `Visible output` = `Output - thinking`.")
