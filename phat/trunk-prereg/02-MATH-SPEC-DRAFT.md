# Mathematical specification (DRAFT, proposed definitions, nothing proved)

Provisional engineering definitions. They are not recovered from the Opus. If original definitions of caju or seed are found, differences are documented here, not silently replaced. G-order is not used: capacity is the engineering parameter B (objects per trunk). Mapping G -> B does not exist (Stage B, deferred).

Setting: a corpus is a finite set X of objects with content ids cid(x) and a dependency relation D ⊆ X × X (x depends on y). Dependency closure cl(x) is the reflexive-transitive image of x under D. The frozen harness stores objects with ids and edges to earlier objects, so D is acyclic.

1. Representation.
 - Seed s: record (cid, kind, params, deps) where deps is a list of cids. A seed is independently addressable by cid. It resolves to a structure by the expansion rule of its kind; a seed does not carry proof of mathematical truth (a digest commits to content, nothing more).
 - Caju: a locally expandable composite: a finite set of seeds and references to seeds, closed under a declared local relation.
 - Trunk T_i: a caju with at most B objects and an address; it stores its own index and an explicit list of external references (cid, trunk id) for dependencies outside it.
 - Forest F = {T_1..T_n} plus a shared seed table S; every cid has exactly one home (a trunk or S).
2. Expansion semantics. expand(s) = the set of objects obtained by resolving deps recursively inside the home trunk, resolving external references through the forest. Expansion is lazy: expand to a given depth or a given closure, and report materialized size separately.
3. Identity and equivalence. Identity is cid equality. Two seeds are equivalent if they expand to equal object sets; equivalence is not assumed to be decidable here and is not used to deduplicate unless equal cids.
4. Dependency closure. cl is computed over the forest; the oracle for every test is an independent computation of cl from the raw edge list, never from the index under test.
5. Cross-trunk references. An edge (x,y) with home(x) ≠ home(y) is a cross-trunk edge. Its fraction is a measured quantity, not an assumption.
6. Shared-seed resolution. A seed is placed in S by a fixed pre-registered rule (top q percent most-referenced objects, q fixed before measurement). References to S resolve in one lookup; S has its own memoized closures.
7. Reconstruction. reconstruct(cl(x)) must be byte-identical to the stored record stream, in the frozen harness's order, for every tested target.
8. Update and invalidation. Changing object x invalidates exactly the objects whose closure contains x (the reverse closure). The forest must return a superset of the true reverse closure (soundness) and the cache entries dropped are reported (precision). A change to a seed in S invalidates in every trunk that references it.
9. Termination. D acyclic and finite, so expansion terminates; depth is bounded by the longest path. No constant-time claim is made for materializing a closure: output cost is at least |cl(x)|.
10. Verification obligations. (a) reconstruction digest equals the committed digest; (b) closure equals the oracle; (c) forest invariants: unique homes, every external reference resolves, trunk size ≤ B; (d) invalidation sound against the oracle. None of this verifies mathematical content of the objects.

Open mathematical questions (not claimed): is expansion compositional across trunks (cl(x) = union over resolved deps of cl(y))? True by definition of closure; whether a trunk-local cache of cl(y) for external y stays valid after updates depends on item 8 and is a test, not a theorem. Whether equivalent structures can share validated representations is not addressed beyond cid equality.

Separation: items 1-10 are the design. Implementation assumptions (SQLite partitions, mmap CSR, uint32 or uint64 offsets) belong to the comparators in 05 and are not part of the definitions.
