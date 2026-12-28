#!/usr/bin/env python3
"""Independent verifier for Erdos #810 circulant witnesses (stdlib only).

Definition checked from scratch: e(n) is the max number of edges of an
n-vertex graph whose edges are coloured with n colours so that every
4-cycle (not necessarily induced) is rainbow (4 distinct colours).

Each witness: vertices Z_n, generator reps S (1<=s<n/2), edges {x, x+s}
for all x and s in S (2|S|-regular, n|S| edges), colour (x+H[s]) mod n.
Every C4 is enumerated via diagonal pairs: for a<c and common neighbours
b<d, a-b-c-d-a is a C4, and every C4 arises exactly twice this way
(once per diagonal), so the count is halved.
"""
import json, itertools, os, sys

def check(n, S, H):
    assert len(S) == len(set(S)) and all(1 <= s and 2*s < n for s in S)
    assert set(H) == set(S) and all(0 <= H[s] < n for s in S)
    colour = {}
    adj = {x: set() for x in range(n)}
    for x in range(n):
        for s in S:
            y = (x + s) % n
            e = (min(x, y), max(x, y))
            c = (x + H[s]) % n
            if e in colour:
                assert colour[e] == c, "inconsistent colour"
            colour[e] = c
            adj[x].add(y); adj[y].add(x)
    assert len(colour) == n * len(S), (len(colour), n, len(S))
    assert all(len(adj[x]) == 2*len(S) for x in range(n))
    def col(a, b):
        return colour[(min(a, b), max(a, b))]
    c4 = 0
    for a, c in itertools.combinations(range(n), 2):
        common = sorted(adj[a] & adj[c])
        for b, d in itertools.combinations(common, 2):
            cols = [col(a, b), col(b, c), col(c, d), col(d, a)]
            assert len(set(cols)) == 4, f"non-rainbow C4 {(a,b,c,d)} {cols}"
            c4 += 1
    assert c4 % 2 == 0
    return len(colour), c4 // 2

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    data = json.load(open(os.path.join(here, "witnesses.json")))
    # Positive control: rolottr's published n=18 witness (e(18)>=90),
    # reps/H converted from rolottr/erdos-810-dense-rainbow-c4-n26-n42.
    e, c4 = check(18, [2, 5, 6, 7, 8], {2: 4, 5: 1, 6: 3, 7: 12, 8: 8})
    assert (e, c4) == (90, 891), (e, c4)
    print(f"control rolottr n=18: edges={e} rainbow C4={c4} OK")
    # Negative control: perturbing one H value must be caught.
    w0 = data["witnesses"][0]
    H = {int(s): v for s, v in w0["H"].items()}
    caught = False
    for s in w0["S"]:
        H2 = dict(H); H2[s] = (H2[s] + 1) % w0["n"]
        try:
            check(w0["n"], w0["S"], H2)
        except AssertionError:
            caught = True; break
    assert caught, "negative control not caught"
    print("negative control (perturbed H): caught OK")
    for w in data.get("explicit_witnesses", []):
        n = w["n"]; colour = {}; adj = {x: set() for x in range(n)}
        for a, b, c in w["explicit_edges"]:
            assert 0 <= a < b < n and 0 <= c < n
            assert (a, b) not in colour
            colour[(a, b)] = c; adj[a].add(b); adj[b].add(a)
        assert len(colour) == w["edges"]
        c4 = 0
        for a, c in itertools.combinations(range(n), 2):
            for b, d in itertools.combinations(sorted(adj[a] & adj[c]), 2):
                cols = [colour[(min(x,y),max(x,y))] for x,y in
                        [(a,b),(b,c),(c,d),(d,a)]]
                assert len(set(cols)) == 4, f"non-rainbow C4 {(a,b,c,d)}"
                c4 += 1
        assert c4 % 2 == 0
        print(f"explicit n={n} e({n})>={len(colour)} "
              f"density={len(colour)/(n*(n-1)/2):.4f} rainbow C4={c4//2} "
              f"(deletion from circulant n={w['derived_from_circulant_n']})")
    for w in data["witnesses"]:
        n, S = w["n"], w["S"]
        H = {int(s): v for s, v in w["H"].items()}
        e, c4 = check(n, S, H)
        assert e == n * w["k"] and len(S) == w["k"]
        print(f"n={n} k={w['k']} e({n})>={e} density={e/(n*(n-1)/2):.4f} "
              f"rainbow C4={c4} S={S}")
    print("PASS")

if __name__ == "__main__":
    main()
