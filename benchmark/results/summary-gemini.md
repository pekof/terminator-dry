Calls: 288 · source: `raw-gemini.jsonl`

Protocol size (extra input tokens per call over baseline): jezgra 1052, sharp-en 660

### Single-turn prompts

Mean per prompt. Δ is relative to the baseline for the same model.

| Model | Condition | n | Input (incl. CLI harness) | Output | of which thinking | Visible output | Visible words | Δ output | Δ visible output | Δ words |
| :-- | :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| gemini-4-carbon-medium | baseline | 24 | 12777 | 499 | 135 | 364 | 193 | — | — | — |
| gemini-4-carbon-medium | jezgra | 24 | 13829 | 968 | 660 | 308 | 157 | +94 % | -15 % | -18 % |
| gemini-4-carbon-medium | sharp-en | 24 | 13437 | 733 | 485 | 249 | 129 | +47 % | -32 % | -33 % |
| gemini-4-neon-medium | baseline | 24 | 12778 | 539 | 232 | 307 | 161 | — | — | — |
| gemini-4-neon-medium | jezgra | 24 | 14407 | 1060 | 825 | 235 | 118 | +97 % | -23 % | -27 % |
| gemini-4-neon-medium | sharp-en | 24 | 13995 | 991 | 778 | 213 | 109 | +84 % | -30 % | -32 % |

### Four-turn conversations (cumulative over all turns)

Mean per conversation. Δ is relative to the baseline for the same model.

| Model | Condition | n | Input (incl. CLI harness) | Output | of which thinking | Visible output | Visible words | Δ output | Δ visible output | Δ words |
| :-- | :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| gemini-4-carbon-medium | baseline | 6 | 65298 | 3665 | 1602 | 2064 | 1000 | — | — | — |
| gemini-4-carbon-medium | jezgra | 6 | 84974 | 4263 | 2417 | 1846 | 874 | +16 % | -11 % | -13 % |
| gemini-4-carbon-medium | sharp-en | 6 | 87015 | 3343 | 1669 | 1674 | 780 | -9 % | -19 % | -22 % |
| gemini-4-neon-medium | baseline | 6 | 60766 | 3244 | 1584 | 1661 | 809 | — | — | — |
| gemini-4-neon-medium | jezgra | 6 | 66805 | 3329 | 2300 | 1030 | 502 | +3 % | -38 % | -38 % |
| gemini-4-neon-medium | sharp-en | 6 | 62344 | 3116 | 1910 | 1207 | 572 | -4 % | -27 % | -29 % |

### Visible words per prompt (single turn, all models pooled)

| Prompt | baseline | jezgra | sharp-en | Δ jezgra | Δ sharp-en |
| :-- | --: | --: | --: | --: | --: |
| fact-en | 148 | 155 | 127 | +5 % | -14 % |
| car-en | 205 | 126 | 142 | -39 % | -31 % |
| car-hr | 210 | 161 | 113 | -23 % | -46 % |
| fact-hr | 192 | 218 | 184 | +14 % | -5 % |
| howto-en | 73 | 64 | 61 | -12 % | -16 % |
| code-en | 109 | 61 | 54 | -44 % | -51 % |
| noise-hr | 99 | 86 | 81 | -13 % | -18 % |
| dump-hr | 238 | 36 | 45 | -85 % | -81 % |
| plan-hr | 365 | 296 | 238 | -19 % | -35 % |
| vent-en | 93 | 162 | 124 | +75 % | +34 % |
| yesno-en | 92 | 83 | 76 | -10 % | -17 % |
| relation-en | 298 | 203 | 183 | -32 % | -39 % |

### StarDate line compliance (rule 9, first turn)

| Model | jezgra | sharp-en |
| :-- | --: | --: |
| gemini-4-carbon-medium | 30/30 | 30/30 |
| gemini-4-neon-medium | 30/30 | 30/30 |

Measured through Antigravity CLI (`agy -p`, isolated `GEMINI.md` per run). `agy` injects ~12,750 tokens of fixed agent-harness context per call and keeps built-in tools enabled (17 of 288 calls triggered an internal tool step); preview models have no published per-token list price, so net cost is omitted here. `Output` includes `thinking_tokens`; `Visible output` = `Output - thinking`.
