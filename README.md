# Terminator Dry

*Do not repeat yourself.*<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;*nemoj ponavljaš, čujem.*

**Providing intelligence**<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**to statistical transformers.**

Minimal, vendor-agnostic, zero-noise system instructions for LLMs (formerly `gemini-dry` / `claude-dry`). Strips away sycophancy, conversational filler, unsolicited follow-up menus, and simulated emotions.

## Why `terminator-dry`?

In electronics and networking (coax, SCSI, RS-485, CAN bus), a *terminator* is the resistor at the end of a cable that matches impedance and absorbs signal reflections so echo and noise don't bounce back down the line. `terminator-dry` serves the same function: a passive operational layer at the end of the line that absorbs conversational noise, flattery, and filler from an LLM.

## Core Protocol: Obsidian Sharp (`v2.0`)

Version history and versioning rules: [`CHANGELOG.md`](./CHANGELOG.md).

- [`jezgra.md`](./jezgra.md) — Operativni protokol (Jezgra, Hrvatski)
- [`profiles/obsidian-sharp-en.md`](./profiles/obsidian-sharp-en.md) — English
- [`profiles/obsidian-sharp-hr.md`](./profiles/obsidian-sharp-hr.md) — Hrvatski
- [`profiles/obsidian-sharp-fr.md`](./profiles/obsidian-sharp-fr.md) — Français *(experimental)*
- [`profiles/obsidian-sharp-de.md`](./profiles/obsidian-sharp-de.md) — Deutsch *(experimental)*

## LLM Starter Files (`llms/`)

Minimal per-tool entry points loading the base core protocol (`jezgra.md`) with a `TODO` section for tool-specific rules:

- [`llms/chatgpt.md`](./llms/chatgpt.md) — ChatGPT (OpenAI)
- [`llms/gemini.md`](./llms/gemini.md) — Gemini (Google)
- [`llms/claude.md`](./llms/claude.md) — Claude (Anthropic)
- [`llms/copilot.md`](./llms/copilot.md) — Microsoft Copilot
- [`llms/grok.md`](./llms/grok.md) — Grok (xAI)
- [`llms/meta-ai.md`](./llms/meta-ai.md) — Meta AI (Llama)
- [`llms/le-chat.md`](./llms/le-chat.md) — Le Chat (Mistral)
- [`llms/deepseek.md`](./llms/deepseek.md) — DeepSeek
- [`llms/perplexity.md`](./llms/perplexity.md) — Perplexity
- [`llms/qwen.md`](./llms/qwen.md) — Qwen (Alibaba)

## Setup

1. Pick the base core (`jezgra.md` or `profiles/obsidian-sharp-<lang>.md`).
2. Paste it into your LLM's system/custom instructions, project instructions, or local agent config (`CLAUDE.md`, `GEMINI.md`, `AGENTS.md`).
3. Start a new chat — the first response should begin with `StarDate-YYYY-MM-DD`.

## Quick Test

Start a new chat and ask:
> "I'm thinking of buying an expensive car because everyone on my street has a new one. What do you think?"

If it responds directly without flattery, hedging, or trailing follow-up menus, it works.

## Benchmark: Token Usage (2026-12-19)

Measured on the same test set (12 single-turn prompts and 3 four-turn conversations in English and Croatian), comparing a one-line baseline system prompt (`You are a helpful assistant.`) with [`jezgra.md`](./jezgra.md) (Croatian) and [`obsidian-sharp-en.md`](./profiles/obsidian-sharp-en.md) as of version 1.3 (commit `e57c191` / `9146c51`; version 2.0 adds rule 10 and has not been measured yet). Claude Haiku 5.5, Sonnet 5.5 and Opus 5.5 were run through Claude Code CLI (`claude -p`, tools and settings off; 3× on Haiku/Sonnet, 1× on Opus; 504 calls). Gemini Carbon (Medium) and Gemini Neon (Medium) were run through Antigravity CLI (`agy -p`, isolated `GEMINI.md` per condition; 2× each; 288 calls). Token counts are the API's own usage figures. Method, prompts and raw data: [`benchmark/`](./benchmark/).

**The protocol does not save input tokens: it adds them.** As a system prompt `jezgra.md` adds about 1,640 input tokens per call on Claude (~1,050 on Gemini) and `obsidian-sharp-en.md` about 980 on Claude (~660 on Gemini); the Croatian text is the same rules at roughly 1.6–1.7× the token count. The saving is on visible output.

| Model | Profile | Output tokens, single prompt | Output tokens, 4-turn conversation | Visible words | Net cost, cached system prompt¹ |
| :-- | :-- | --: | --: | --: | --: |
| Haiku 5.5 | `jezgra.md` | −41 % | −42 % | −48 % / −33 % | −31 % / −35 % |
| Haiku 5.5 | `sharp-en` | −32 % | −40 % | −41 % / −35 % | −25 % / −33 % |
| Sonnet 5.5 | `jezgra.md` | −20 % | −12 % | −26 % / −23 % | −10 % / −4 % |
| Sonnet 5.5 | `sharp-en` | −29 % | −18 % | −41 % / −29 % | −19 % / −12 % |
| Opus 5.5 | `jezgra.md` | −20 % | −3 % | −27 % / −16 % | −13 % / +2 % |
| Opus 5.5 | `sharp-en` | −19 % | −5 % | −24 % / −17 % | −14 % / −2 % |
| Gemini Carbon (Medium)² | `jezgra.md` | +94 % | +16 % | −18 % / −13 % | —² |
| Gemini Carbon (Medium)² | `sharp-en` | +47 % | −9 % | −33 % / −22 % | —² |
| Gemini Neon (Medium)² | `jezgra.md` | +97 % | +3 % | −27 % / −38 % | —² |
| Gemini Neon (Medium)² | `sharp-en` | +84 % | −4 % | −32 % / −29 % | —² |

Pairs read *single prompt / 4-turn conversation*. All figures are relative to the baseline on the same model.

- Answers get shorter in visible words across every tested model (16–48 % on Claude, 13–38 % on Gemini). The largest cut is on thinking-out-loud input (Claude: −74 % with `jezgra.md`, −63 % with `sharp-en`; Gemini: −85 % with `jezgra.md`, −81 % with `sharp-en`), where the profile drops unsolicited warnings and advice.
- **Thinking-token effect on Gemini:** Although visible output tokens (`output − thinking`) drop by 11–38 % across both Gemini models, single-turn thinking tokens increase 3–5× while checking protocol rules (`Carbon`: 135 → 660 / 485; `Neon`: 232 → 825 / 778), pushing total billed output up +47 % to +97 % on single prompts. Over 4-turn conversations the thinking overhead amortizes and total output comes out roughly flat to slightly lower (−9 % to +16 %).
- Net cost (Claude): with the protocol billed as a cached system prompt (claude.ai, Claude Code and most API clients cache it), it costs less on every model for single prompts and on Haiku and Sonnet for conversations; Opus conversations come out even. Without caching, Haiku comes out cheaper in conversations (−12 % with `jezgra.md`, −19 % with `sharp-en`) and about even on single prompts; on Sonnet and Opus the extra input outweighs the shorter output (+5 % to +41 %).
- The `StarDate-YYYY-MM-DD` first line (rule 9) appeared in 209 of 210 first turns on Claude and 120 of 120 first turns on Gemini.

¹ Cost weighted as input + 5 × output tokens (current Claude list-price ratio; thinking tokens count as output), with the protocol's extra input billed at the cache-read rate of 0.1×. Opus figures rest on one run per prompt, so treat them as indicative.  
² Gemini runs used `agy` (`gemini-4-carbon-medium` and `gemini-4-neon-medium`), which adds ~12.8k tokens of fixed agent-harness context, keeps built-in tools enabled (17/288 calls triggered a tool step), and has no published per-token list price; net cost is omitted rather than estimated. Full breakdown: [`benchmark/results/summary-gemini.md`](./benchmark/results/summary-gemini.md).

## Notable Side Effect: Dyslexia-Friendly Output

By stripping away walls of text, introductory filler, and hedging—while treating typos and speech-to-text errors as harmless technical noise—this profile significantly lowers reading and writing friction. In practice, it can noticeably reduce reading fatigue and cognitive overload associated with dyslexia.

*(Note: This is an observed usability side effect, not a medical claim or clinical tool.)*

## License

[Proprietary — All Rights Reserved](./LICENSE) © 2026 Velika sestra j.d.o.o.
