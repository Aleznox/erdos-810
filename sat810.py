#!/usr/bin/env python3
import sys, json, time, itertools
from pysat.solvers import Cadical195
from pysat.card import CardEnc, EncType
from search810 import constraints

def solve(n, k):
    reps, cons, bans = constraints(n)
    print(f"n={n} k={k} cons={len(cons)} bans={len(bans)}", flush=True)
    # var ids
    nxt = 1
    p = {}
    for s in reps: p[s] = nxt; nxt += 1
    hv = {}
    for s in reps:
        for v in range(n): hv[s, v] = nxt; nxt += 1
    e = {}
    for s, t in itertools.combinations(reps, 2):
        for d in range(n): e[s, t, d] = nxt; nxt += 1
    clauses = []
    for s in reps:
        clauses.append([hv[s, v] for v in range(n)])
        for a, b in itertools.combinations(range(n), 2):
            clauses.append([-hv[s, a], -hv[s, b]])
    for (s, t, d), ev in e.items():
        for v in range(n):
            w = (v - d) % n
            clauses.append([-ev, -hv[s, v], hv[t, w]])   # e -> equality
            clauses.append([-hv[s, v], -hv[t, w], ev])   # equality -> e
    for gens in bans:
        clauses.append([-p[g] for g in gens])
    for (gens, s, t, delta) in cons:
        clauses.append([-p[g] for g in gens] + [-e[s, t, delta]])
    card = CardEnc.equals(lits=[p[s] for s in reps], bound=k, top_id=nxt, encoding=EncType.seqcounter)
    clauses += card.clauses
    units = [p[1], hv[1, 0]]  # heuristic restriction: 1 in S (wlog if S has a unit, by scaling)
    print("vars~", nxt, "clauses", len(clauses), flush=True)
    t0 = time.time()
    with Cadical195(bootstrap_with=clauses) as solver:
        sat = solver.solve(assumptions=units)
        print("sat", sat, "time", round(time.time()-t0, 1), flush=True)
        if sat:
            model = set(solver.get_model())
            S = [s for s in reps if p[s] in model]
            H = {s: next(v for v in range(n) if hv[s, v] in model) for s in S}
            print("S", S, "H", H, flush=True)
            return {"n": n, "k": k, "S": S, "H": {str(s): H[s] for s in S}}
    return None

if __name__ == "__main__":
    n, k = int(sys.argv[1]), int(sys.argv[2])
    r = solve(n, k)
    if r:
        json.dump(r, open(f"witness_{n}_{k}.json", "w"))
