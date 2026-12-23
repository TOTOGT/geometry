# Independent brute-force test of U3 (no Lean): L(3n)=2n, L(3n+1)=4n+1, L(3n+2)=4n+3.
def L(x):
    n, r = divmod(x, 3)
    return 2*n if r == 0 else 4*n + (1 if r == 1 else 3)
def tv(k, x):
    w = []
    for _ in range(k):
        w.append(x % 3); x = L(x)
    return tuple(w)
# permutation of {0..N}: image of [0,N) under L covers; check bijection on a window via inverse
N = 3**9
img = {L(x) for x in range(N)}
assert len(img) == N and all(L(x) != L(y) for x, y in [(1, 2), (0, 3)])
for k in range(0, 8):
    M = 3**k
    reps = {}
    for r in range(M):
        w = tv(k, r); assert w not in reps; reps[w] = r
    assert len(reps) == M
    # selection: agree iff 3^k | x-y, over a window incl. negatives
    for x in range(-200, 200):
        for y in range(-60, 60):
            assert (tv(k, x) == tv(k, y)) == ((x - y) % M == 0), (k, x, y)
print("ok: k<=7, selection iff and unique canonical rep verified")
