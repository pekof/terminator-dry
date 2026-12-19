# Token benchmark

Compares a one-line baseline system prompt with `jezgra.md` and `profiles/obsidian-sharp-en.md`.

- `prompts.json`: test set (12 single-turn prompts, 3 four-turn conversations, English and Croatian) and the baseline system prompt.
- `run.py`: runs each prompt under each profile through `claude -p` (Claude Code CLI, logged in; tools, MCP, settings and slash commands off) and appends the API usage of every call to `results/raw.jsonl`. Conversations continue with `--resume`.
- `summarize.py`: turns `results/raw.jsonl` into `results/summary.md`.

```bash
python3 benchmark/run.py --models claude-haiku-5-5 claude-sonnet-5-5 --reps 3
python3 benchmark/run.py --models claude-opus-5-5 --reps 1
python3 benchmark/summarize.py > benchmark/results/summary.md
```

## Notes

- Input is the full prompt the API received: the CLI adds about 650 tokens of fixed context (environment details) to every call under every profile, so it cancels out in the comparison. The protocol's own size is the difference from the baseline: about 1,640 tokens for `jezgra.md` and 980 for `obsidian-sharp-en.md`.
- Output includes adaptive thinking tokens, which are billed as output. Thinking varies a lot from run to run, which is why prompts are repeated. "Visible words" counts only the answer text.
- Results cover Claude models only. Other vendors' tokenizers and default verbosity differ, so their savings will too.
- Run on 2026-12-19, repository commit `e57c191`, Claude Code 2.1.353.
