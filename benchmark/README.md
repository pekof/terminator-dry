# Token benchmark

Compares a one-line baseline system prompt with `jezgra.md` and `profiles/obsidian-sharp-en.md`.

- `prompts.json`: test set (12 single-turn prompts, 3 four-turn conversations, English and Croatian) and the baseline system prompt.
- `run.py`: runs each prompt under each profile through `claude -p` (Claude Code CLI, logged in; tools, MCP, settings and slash commands off) and appends the API usage of every call to `results/raw.jsonl`. Conversations continue with `--resume`.
- `run_gemini.py`: runs the same `prompts.json` through `agy -p` (Antigravity CLI, isolated temp git repo with `GEMINI.md` per condition, slash commands off, conversations continued with `-r` converted to per-turn deltas) and appends usage to `results/raw-gemini.jsonl`.
- `summarize.py`: turns `results/raw.jsonl` into `results/summary.md` and `results/raw-gemini.jsonl` into `results/summary-gemini.md`.

```bash
python3 benchmark/run.py --models claude-haiku-5-5 claude-sonnet-5-5 --reps 3
python3 benchmark/run.py --models claude-opus-5-5 --reps 1
python3 benchmark/summarize.py > benchmark/results/summary.md

python3 benchmark/run_gemini.py --models gemini-4-carbon-medium gemini-4-neon-medium --reps 2 --ref 9146c51
python3 benchmark/summarize.py benchmark/results/raw-gemini.jsonl > benchmark/results/summary-gemini.md
```

## Notes

- **Claude (`claude -p`):** Input is the full prompt the API received; the CLI adds about 650 tokens of fixed context to every call under every profile, so it cancels out in the comparison. The protocol's own size is about 1,640 tokens for `jezgra.md` and 980 for `obsidian-sharp-en.md`. Run on 2026-12-19, repository commit `e57c191` (`v1.3`), Claude Code 2.1.353.
- **Gemini (`agy -p`):** `agy` injects ~12,750 tokens of fixed agent-harness context per call and keeps built-in tools enabled (17 of 288 calls triggered an internal tool step). Protocol size (median single-turn delta over baseline) is about 1,050 tokens for `jezgra.md` and 660 for `obsidian-sharp-en.md`. Run on 2026-12-19/20 against the same `v1.3` protocol (`9146c51`), Antigravity CLI 1.5.30 (`gemini-4-carbon-medium` and `gemini-4-neon-medium`, 2× reps, 288 calls).
- Output includes thinking tokens on both vendors, which are billed as output. Thinking varies from run to run, which is why prompts are repeated. "Visible words" counts only the answer text, and `summary-gemini.md` also breaks out `Visible output = Output - thinking`.
