Calls: 504 · source: `raw.jsonl`

Protocol size (extra input tokens per call over baseline): jezgra 1642, sharp-en 984

### Single-turn prompts

Mean per prompt. Δ is relative to the baseline for the same model.

| Model | Condition | n | Input | Output | of which thinking | Visible words | Weighted cost¹ | Δ input | Δ output | Δ words | Δ cost | Δ cost, cached protocol² |
| :-- | :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| haiku-5-5 | baseline | 36 | 678 | 741 | 190 | 208 | 4381 | — | — | — | — | — |
| haiku-5-5 | jezgra | 36 | 2320 | 440 | 113 | 108 | 4520 | +242 % | -41 % | -48 % | +3 % | -31 % |
| haiku-5-5 | sharp-en | 36 | 1662 | 502 | 175 | 122 | 4174 | +145 % | -32 % | -41 % | -5 % | -25 % |
| sonnet-5-5 | baseline | 36 | 657 | 450 | 39 | 153 | 2907 | — | — | — | — | — |
| sonnet-5-5 | jezgra | 36 | 2299 | 361 | 64 | 113 | 4105 | +250 % | -20 % | -26 % | +41 % | -10 % |
| sonnet-5-5 | sharp-en | 36 | 1641 | 319 | 67 | 90 | 3238 | +150 % | -29 % | -41 % | +11 % | -19 % |
| opus-5-5 | baseline | 12 | 655 | 771 | 65 | 247 | 4510 | — | — | — | — | — |
| opus-5-5 | jezgra | 12 | 2297 | 618 | 114 | 181 | 5388 | +251 % | -20 % | -27 % | +19 % | -13 % |
| opus-5-5 | sharp-en | 12 | 1639 | 622 | 98 | 187 | 4748 | +150 % | -19 % | -24 % | +5 % | -14 % |

### Four-turn conversations (cumulative over all turns)

Mean per conversation. Δ is relative to the baseline for the same model.

| Model | Condition | n | Input | Output | of which thinking | Visible words | Weighted cost¹ | Δ input | Δ output | Δ words | Δ cost | Δ cost, cached protocol² |
| :-- | :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| haiku-5-5 | baseline | 9 | 8627 | 3300 | 1219 | 801 | 25127 | — | — | — | — | — |
| haiku-5-5 | jezgra | 9 | 12727 | 1901 | 361 | 539 | 22233 | +48 % | -42 % | -33 % | -12 % | -35 % |
| haiku-5-5 | sharp-en | 9 | 10364 | 1992 | 618 | 522 | 20326 | +20 % | -40 % | -35 % | -19 % | -33 % |
| sonnet-5-5 | baseline | 9 | 5568 | 1593 | 146 | 532 | 13533 | — | — | — | — | — |
| sonnet-5-5 | jezgra | 9 | 11896 | 1400 | 239 | 412 | 18897 | +114 % | -12 % | -23 % | +40 % | -4 % |
| sonnet-5-5 | sharp-en | 9 | 8948 | 1306 | 242 | 379 | 15480 | +61 % | -18 % | -29 % | +14 % | -12 % |
| opus-5-5 | baseline | 3 | 7367 | 2979 | 490 | 901 | 22261 | — | — | — | — | — |
| opus-5-5 | jezgra | 3 | 14057 | 2901 | 659 | 756 | 28564 | +91 % | -3 % | -16 % | +28 % | +2 % |
| opus-5-5 | sharp-en | 3 | 11098 | 2839 | 696 | 744 | 25293 | +51 % | -5 % | -17 % | +14 % | -2 % |

### Visible words per prompt (single turn, all models pooled)

| Prompt | baseline | jezgra | sharp-en | Δ jezgra | Δ sharp-en |
| :-- | --: | --: | --: | --: | --: |
| code-en | 162 | 88 | 93 | -45 % | -43 % |
| fact-en | 197 | 138 | 127 | -30 % | -36 % |
| howto-en | 104 | 73 | 65 | -30 % | -37 % |
| car-en | 242 | 157 | 146 | -35 % | -40 % |
| fact-hr | 188 | 134 | 133 | -29 % | -29 % |
| car-hr | 207 | 132 | 130 | -36 % | -37 % |
| noise-hr | 92 | 51 | 50 | -45 % | -46 % |
| yesno-en | 123 | 79 | 79 | -36 % | -36 % |
| relation-en | 254 | 175 | 156 | -31 % | -39 % |
| vent-en | 174 | 149 | 140 | -14 % | -19 % |
| dump-hr | 268 | 70 | 99 | -74 % | -63 % |
| plan-hr | 274 | 199 | 193 | -27 % | -29 % |

### StarDate line compliance (rule 9, first turn)

| Model | jezgra | sharp-en |
| :-- | --: | --: |
| haiku-5-5 | 44/45 | 45/45 |
| sonnet-5-5 | 45/45 | 45/45 |
| opus-5-5 | 15/15 | 15/15 |

¹ Weighted cost = input + 5 × output tokens (output is priced 5× input on current Claude list prices). Output includes thinking tokens, which are billed as output.

² Same, with the protocol's extra system-prompt tokens billed as cache reads (0.1× input), as they are when prompt caching is on (claude.ai, Claude Code and most API clients cache the system prompt).
