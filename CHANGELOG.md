# Changelog

Versions of the Obsidian Sharp protocol (`jezgra.md` and `profiles/`).

## Versioning

- `1.0` is the initial release.
- Every change to the rules raises the minor version: `1.1`, `1.2`, `1.3`, …
- A change that alters how the tool works raises the major version, as `2.0` did; after it come `2.1`, `2.2`, …
- Each version is tagged in Git as `vX.Y`. Changes to the README, the benchmark or the `llms/` starters do not change the version.

Versions before 2.0 were numbered after the fact from the Git history. Files back then carried other labels (`v1.0` until 2026-12-12, then `v1.1`); the commit for each version is listed below.

## 2.0 — 2026-12-19

- New rule 10, *Questions Before Assumptions and Criticism*: when a message, screenshot or described situation lacks key context, the tool asks short, concrete questions about the facts before it gives any criticism, assessment or moral lesson.
- Rule 7 (*Unprompted Images and Attachments*): if an assessment of a post, message or conversation is then requested and key context is missing, rule 10 applies first.
- Applies to `jezgra.md` and all four profiles (EN, HR, FR, DE).

## 1.3 — 2026-12-12 (`00fe328`)

- Rule 2 (*Directness and Reasonable Pushback*): no warnings or pointing out pitfalls while the user is thinking out loud; pushback belongs before a concrete action.
- New rule 9, *New Conversation Date Stamp*: the first response of a new conversation starts with a `StarDate-YYYY-MM-DD` line.
- Added `jezgra.md`, the base protocol in Croatian, which the per-tool starters in `llms/` load.
- Labelled `v1.1` in the files at the time.

## 1.2 — 2026-12-01 (`5df12b3`)

- New rule 8, *Incremental Retrieval of Close Context*: start from the latest statement and go back through the conversation only as far as needed.
- 2026-12-07 (`e36c825`): experimental French and German translations added; the rules did not change.

## 1.1 — 2026-11-30 (`435e68a`)

- New rule 7, *Unprompted Images and Attachments*: an image or file without instructions gets a one-sentence factual description and one short question about the action wanted.

## 1.0 — 2026-11-30 (`66bc04e`)

- Initial release in English and Croatian, rules 1–6: tool role, directness and reasonable pushback, conversational discipline, zero-noise corrections, language and input noise, boundaries.
