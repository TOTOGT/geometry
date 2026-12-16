# Opus directives

Permanent additions to the Opus engineering directive. Each file is kept byte for byte as received; nothing here is paraphrased.

| file | received | sha256 | applies to |
|---|---|---|---|
| `harris-foundations.txt` | 2026-12-16, relayed by the founder (drafted by GPT) | `8055f331b7dfec78818ffe1ee0d2c3b9b0b3027a365ca4d133151bb9db92a386` | every volume: mathematical foundations and exposition |

Standing constraints that come with it: commit locally only; no automatic redistribution of external PDFs, pushes, publication or outreach; external references stay outside the Opus completion denominator; independent review status is unchanged until its evidence requirements are met.

Machine-checked parts are in `tests/test_references.py` (reference register discipline) and `tests/test_record_links.py` (refutations and corrected chapters link both ways, PHAT LƎ∀N SLU on every record). The prose parts (prerequisites developed in the chapter, worked examples, counterexamples, hypothesis comparison tables) are applied chapter by chapter and recorded in `references/register.json`.
