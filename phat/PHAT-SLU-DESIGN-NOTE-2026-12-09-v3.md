# PHAT Lean, SLU and CKFU — design note (dated 2026-12-09, v3; supersedes v2, which is kept)

Status: design discussion, not a specification and not a result. This note does NOT modify the frozen manifesto v2, checkpoint 1 or the Angie journal. Authored from Pablo Nogueira Grossi's statements in the 2026-12-07 and 2026-12-09 sessions; Claude (Sonnet 5.5) recorded and annotated them. Labels: STATED = Pablo's position; ANNOTATION = Claude's comment; UNVERIFIED = not checked. v3 changes from v2: adds section 4b (grammar: polysemy, explicit decoding) and two open questions; all other text is unchanged from v2. Terminology: see PHAT-NAMING-CONVENTION-2026-12-09.md (the language is now called PHAT, .ckfu is its extension).

## 1. Position (STATED)
- SLU is not an optional human-language interface and not a translation layer added after the mathematics is written. It is a native, human-readable dimension of formal mathematical code, alongside mathematical notation and the executable (Lean) representation.
- Every published mathematical object should carry three representations of the same object, not three independently maintained documents: human language (SLU), mathematical notation, and executable formal code (statement and proof).
- Proposed names: PHAT = general architecture of cumulative knowledge; CKFU = the compressed generative language; PHAT Lean = the Lean-specific reconstruction and verification implementation; SLU = the human-language dimension. Other disciplines (economics, biology) are a later extension.
- Principle proposed for the manifesto (NOT inserted into it): mathematics must not become inaccessible to humanity as a consequence of becoming accessible to machines; verification establishes correctness, readability preserves understanding.

## 2. Six distinct research properties (STATED; v2 adds Identity)
| property | question |
|---|---|
| Validity | Is it proved? |
| Fidelity | Does it express the intended mathematics? |
| Readability | Can a human understand it? |
| Identity | Is the mathematical object unambiguously identified (independent of its abbreviated name)? |
| Composability | Can it coexist with other verified knowledge? |
| Compressibility | Can it be reconstructed without unnecessary repetition? |
Identity is its own category because it underlies both composability and semantic interpretation (STATED). They are recorded as separate properties: a result can have one without the others. Lean's kernel addresses validity only.
Evidence in this project: the Euler F8 composition failed in run #7 only because two libraries declare the same root-level name `phiSh` (composability, independent of validity); the PHAT fidelity experiments address fidelity; the readability of large formalizations is the motivating concern for SLU.

## 3. Proposed `.ckfu` object syntax (STATED, illustrative, not implemented)
```
object pi_ge_one
    slu:   Pi is greater than or equal to one.
    math:  π ≥ 1
    lean:  Real.pi ≥ (1 : ℝ)
    proof: linarith [Real.pi_gt_three]
end
```
The Lean lines are illustrative and were not compiled in the session. ANNOTATION: such a block would need a machine-checked link from the `lean:` statement to the `slu:` and `math:` text; Lean can certify only the formal statement.

## 4. Context-dependence of symbols (STATED, 2026-12-07)
The same symbol can mean different things: π as the constant, π(x) as the prime-counting function. SLU must record what an expression means within its declared mathematical context, not only how it is pronounced. ANNOTATION: in Lean the meaning is fixed by the declaration a name resolves to (`Real.pi`, `Nat.primeCounting`), so the SLU reading should be attached to the resolved declaration. Also: `π(x) ≥ 1` holds exactly when x ≥ 2, so its SLU reading is a condition, not a fact; a set description such as "primes ≥ 1" is not a statement and needs a different SLU form.

## 4b. CKFU grammar: polysemy and explicit decoding (STATED direction, 2026-12-09; idea only)
- STATED: the project has studied polysemy and related phenomena, and Lean as a language; the next step is to write one language for the resulting grammar.
- STATED / design principle: natural-language colexification (one word covering several related concepts) is ambiguous and lossy. The language should instead have explicit decoding rules, so that encode -> symbol -> decode reconstructs the structure with mathematical meaning preserved. Context-dependence (section 4) is the same issue seen from the notation side: a polysemous symbol is acceptable only if its decoding in context is rule-governed and checkable.
- ANNOTATION: a natural test is a round trip through the Lean kernel (decode, elaborate, compare with the original statement), plus a size comparison that counts the decoder/interpreter, because v0.4/v0.4b found no size advantage for PHAT payloads once infrastructure is counted (see PHAT-RESEARCH-RECORD.md).
- Prompt: Jackson et al., Science 2019 (colexification across 2,474 languages; cultural variation plus shared valence/arousal structure). Claude did NOT read the paper; the summary came from a GPT note based on the abstract and a figure. The graph-Laplacian / spectral formulation and TOGT mapping in that note are GPT's proposed extensions, not findings of the authors. UNVERIFIED.
- No grammar specification, decoder or experiment exists yet.

## 5. Identity classes proposed for investigation (STATED)
Identical names for different objects (software interoperability); different names for definitionally equal objects; different definitions of provably equivalent structures; merely analogous structures. The first is the Euler `phiSh` situation; the other three are semantic.

## 6. Conceptual layering (STATED, proposal)
Mathematical seed -> (PHAT) Lean expression -> (elaboration) proof term -> (kernel) certification. PHAT would sit above the elaborator and leave the kernel unchanged. These are proposed extensions, not demonstrated capabilities.

## 7. Caveats
- The Lean paper referenced is an early (2015) system description, not a specification of Lean 4; a technical design needs a separate audit of current Lean's environments, macros, module system and APIs. I did not read the uploaded PDF in this session beyond its being cited by the user: UNVERIFIED.
- The extent of complaints about the Alpoge formalization and the "250,000 pages" scale figure were not verified (the user flagged this).
- No SLU/CKFU/PHAT Lean implementation exists; nothing here has been tested.

## 7b. Research proposals arising from the R8 audit (STATED, proposals, not capabilities)
Identity registry (identify objects independent of abbreviated names); composition preflight (detect incompatible declaration environments before expensive restoration and compilation); SLU representation (human-readable meaning with notation, formal definition and provenance). Case: root-level `phiSh` names two unrelated constructions (Euler parity map on a lattice shell; Stacks sheaf-comparison morphism); R8 audit source-level inventory of 189,455 distinct RP/Stacks names (incomplete, source-level only).

## 8. Open questions
How is fidelity between the `slu:`, `math:` and `lean:` fields checked, and by whom? What is the identity relation between objects across libraries? What is measured for readability and compressibility? (v3) What is the formal grammar of the decoding rules, and how is "mathematical meaning preserved" tested across a round trip? (v3) How much can a structure change while its essential meaning is preserved?
