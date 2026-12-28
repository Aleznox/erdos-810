#!/usr/bin/env python3
"""Search Z_n circulant, 2k-regular, colour c({x,x+s})=x+h(s) mod n,
every C4 rainbow. Constraint per 4-cycle through 0: if all its generator
reps are selected, no two of its edges share a colour."""
import sys, json, time, itertools
try:
    from ortools.sat.python import cp_model
except ImportError:
    cp_model = None  # only needed for the CP-SAT path, not constraints()

def constraints(n):
    reps = [s for s in range(1, n) if 2*s < n]
    cons = set()  # (gens tuple, s, t, delta) s<t, h_s-h_t=delta forbidden
    bans = set()  # gens tuple not all selectable (same-gen equal colours)
    def edge(x, y):
        d = (y - x) % n
        if 2*d == n:
            return None
        if 2*d < n:
            return (d, x)
        s = n - d
        return (s, (x - s) % n)
    for v1, v2, v3 in itertools.permutations(range(1, n), 3):
        # reversal symmetry: cycle 0,v1,v2,v3 reversed is 0,v3,v2,v1
        if v1 > v3:
            continue
        vs = [0, v1, v2, v3]
        es = [edge(vs[i], vs[(i+1) % 4]) for i in range(4)]
        if any(e is None for e in es):
            continue
        gens = tuple(sorted({e[0] for e in es}))
        for i, j in itertools.combinations(range(4), 2):
            s, bx = es[i]; t, by = es[j]
            delta = (by - bx) % n
            if s == t:
                if delta == 0:
                    bans.add(gens)
            elif s < t:
                cons.add((gens, s, t, delta))
            else:
                cons.add((gens, t, s, (-delta) % n))
    return reps, cons, bans

def solve(n, k, tlim=120, seed=810):
    reps, cons, bans = constraints(n)
    print(f"n={n} k={k} cons={len(cons)} bans={len(bans)}", flush=True)
    m = cp_model.CpModel()
    p = {s: m.NewBoolVar(f"p{s}") for s in reps}
    h = {s: m.NewIntVar(0, n-1, f"h{s}") for s in reps}
    m.Add(sum(p.values()) == k)
    if all(n % q for q in range(2, int(n**0.5)+1)):
        m.Add(p[1] == 1); m.Add(h[1] == 0)
    for gens in bans:
        m.AddBoolOr([p[s].Not() for s in gens])
    for (gens, s, t, delta) in cons:
        en = [p[g] for g in gens]
        m.Add(h[s] - h[t] != delta).OnlyEnforceIf(en)
        if delta != 0:
            m.Add(h[s] - h[t] != delta - n).OnlyEnforceIf(en)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = tlim
    solver.parameters.num_search_workers = 4
    solver.parameters.random_seed = seed
    t0 = time.time()
    st = solver.Solve(m)
    print("status", solver.StatusName(st), "time", round(time.time()-t0, 1), flush=True)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        S = [s for s in reps if solver.Value(p[s])]
        H = {s: solver.Value(h[s]) for s in S}
        print("S", S, "H", H, flush=True)
        return {"n": n, "k": k, "S": S, "H": {str(s): H[s] for s in S}}
    return None

if __name__ == "__main__":
    n = int(sys.argv[1]); k = int(sys.argv[2])
    tlim = float(sys.argv[3]) if len(sys.argv) > 3 else 120
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 810
    r = solve(n, k, tlim, seed)
    if r:
        with open(f"witness_{n}_{k}.json", "w") as f:
            json.dump(r, f)
