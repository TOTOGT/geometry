# Book VI · first Harris application

Open book6/ch-geometry-of-information-loss.html at #infinite-recovery. The original v0.5.1 PDF remains unchanged. This package supersedes the earlier expanded chapter locally. The chapter is a candidate replacement, not a change on GitHub. Compare against main 9678d09370142c8d0dfdbf34bb868c7c21440302 and preserve its navigation, any new patches and current evidence bindings. Update the translation ledger separately after source review. The supplementary index is local. H55B is an analogy only. Do not promote its connectedness lemma to a dependency.

Verify SHA256SUMS before replay. In a copy, enter book6 and run

    export CHAPTER="$PWD"
    cd /path/to/mathlib4
    git rev-parse HEAD
    lake env bash -c 'cd "$CHAPTER" && python3 heat-replay.py'

Lean 4.32.0, Mathlib 81a5d257c8e410db227a6665ed08f64fea08e997 with cached imports. The receipt records the six declarations across two files. The new proof uses the coordinate lemma directly for every finite prefix. Keep the older 49 script records separate from the supplementary index. The 19 supplementary records include sections and are not a theorem count. Local review and commit only.
