# LAW3M and phase response

Verify the received archive with sha256sum -c SHA256SUMS and python3 replay.py. Use normal Python 3 without optimization. Work on a copy since the next steps regenerate logs and outputs.

The recorded build used Lean 4.32.0 with Mathlib checkout 81a5d257c8e410db227a6665ed08f64fea08e997 and dependency build directories on LEAN_PATH. No compiled dependencies are bundled. For an existing matching Mathlib checkout with its cache, from the extracted directory run

    export BUNDLE="$PWD"
    cd /path/to/mathlib4
    git rev-parse HEAD
    lake env bash -c 'cd "$BUNDLE" && python3 verify.py && python3 render.py && python3 replay.py'

An alternative for a fresh environment with network access and elan is

    lake update
    lake exe cache get
    lake env python3 verify.py
    python3 render.py
    python3 replay.py

The fresh Lake recipe is supplied for portability and was not exercised here. verify.py records every direct exit. A failed command stops verification. first-attempt.log is the historical failure of three decide proofs. original/ preserves their initial source and index. Transport.tex is the earlier note, not a build report. run.json supersedes earlier proof statuses.

PHAT.json reconstructs both Lean files. SLU.json records explanatory dependencies for Transport and direct references to preceding named theorems in Phase proof blocks, not a complete kernel dependency graph. The page includes the definitions. The chosen sine feedback and equal cost metric are modeling assumptions. No published article is changed.
