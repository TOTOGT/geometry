# PHAT identifier workflow — Collatz pilot

A deterministic indexer handles every mapped object on the public geometry research branch. It is deliberately separate from the formal PHAT canonical identity specification.

- Stable provenance record identifier: domain-separated SHA-256 of the Collatz local identity, independent of the statement revision.
- Revision identifier: domain-separated SHA-256 of deterministic JSON for the complete mapping record.
- Lean artifact identifier: declaration plus source-file SHA-256 (source identity, not an elaborated expression identity).
- SLU text identifier: exact UTF-8 text (text identity, not mathematical equivalence).
- Native PHAT codec: the existing v0.2 interpreter decodes the supplied positive corpus, verifies encode/decode equivalence and retains native declared object identities. It exports versioned per-object snapshot digests of canonical statement, proof, renderings and declared dependencies. It does not prove the theorems.
- Canonical doc-47 OIDs remain null until canonical P/L/S encodings and verified correspondence certificates are actually available. Claimed IDs in inputs are not certified by the indexer. This is especially relevant to the Collatz mapping: the v0.2 reference grammar covers only a limited Nat expression fragment, not the full integer, modular, set/cardinality, limit, and quantifier statements.

Run from geometry root:
    args=()
    while IFS= read -r -d '' p; do args+=(--mapping "$p"); done < <(find Orthogenesis/Collatz/reX -name SLU-PHAT-collatz-delta.json -print0)
    python3 tools/phat_identifiers.py "${args[@]}" --ckfu phat/spec-v0.2/examples/arith.ckfu --out Orthogenesis/Collatz/reX/phat-identifiers.json
    python3 tools/test_phat_identifiers.py

The geometry branch workflow generates the same index on matching pushes, fails on drift or conflicting revisions, and uploads a read-only artifact. It cannot push or change main. The permanent hourly PHAT/Lean/SLU sweep regenerates the checked-in index when objects change, uses actual hash/receipt checks, and runs the terms.py vocabulary guard; unmodified inputs should not generate new commits. The native example is a public PHAT v0.2 codec regression, not a canonical translation of the Collatz theorem.
