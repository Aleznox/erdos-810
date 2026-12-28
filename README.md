# Erdős Problem #810: dense C4-rainbow graphs for n = 43..56

Let e(n) be the maximum number of edges in an n-vertex graph whose edges
are coloured with n colours so that every 4-cycle (not necessarily
induced) is rainbow (all four edges distinct colours). Erdős #810 asks
whether e(n) >= eps n^2 for some eps > 0 and all large n; that stays open.
This package gives explicit finite lower bounds extending the previous
contiguous frontier.

## Prior work and credit

- EPAD working report #810: exact e(1..10).
- teorth/erdosproblems#499: exact values to n=13, constructions to n=25.
- **rolottr** (erdosproblemaday submission gvpj9m, VERIFIED 2026-12-25;
  repo rolottr/erdos-810-dense-rainbow-c4-n26-n42): constructions for
  n=26..42, up to e(42) >= 420, and exact minimum circulant orders
  n_circ(5)=18, n_circ(6)=21, n_circ(7)=27, with n_circ(10) <= 40.
  This package starts where rolottr stopped, at n=43, and uses the same
  Z_n-circulant family: generators S, colour c({x,x+s}) = x + h(s) mod n.

## Results (all witnesses in witnesses.json)

| n | e(n) >= | construction |
|---:|---:|---|
| 43 | 430 | circulant k=10 |
| 44 | 445 | vertex+colour deletion from n=46 circulant (circulant alone: 440) |
| 45 | 474 | vertex+colour deletion from n=46 circulant (circulant alone: 450) |
| 46 | 506 | circulant k=11 |
| 47 | 517 | circulant k=11 |
| 48 | 528 | circulant k=11 |
| 49 | 539 | circulant k=11 |
| 50 | 550 | circulant k=11 |
| 51 | 561 | circulant k=11 |
| 52 | 581 | deletion from n=54 circulant (circulant alone: 572) |
| 53 | 613 | deletion from n=54 circulant (circulant alone: 583) |
| 54 | 648 | circulant k=12 |
| 55 | 660 | circulant k=12 |
| 56 | 672 | circulant k=12 |

In particular the minimum order of a 22-regular (k=11) Z_n-circulant of
this form is at most 46, and of a 24-regular (k=12) one at most 54.
No exactness/minimality is claimed: k=11 at n=43,44,45 and k=12 at n=53
were not decided within the search budget (SAT timeouts, not UNSAT).

## Verification

```
python3 verify_erdos810.py
```

Stdlib only, ~2 s. It rebuilds every graph from the definition,
enumerates all 4-cycles via diagonal pairs, and checks each is rainbow.
Controls: it reproduces rolottr's published n=18 witness (90 edges,
891 rainbow C4s) and rejects a perturbed colouring.

## How the witnesses were found

SAT (CaDiCaL via PySAT, only needed to reproduce the search, not to
verify): variables for generator selection p_s, colour offsets h_s,
and auxiliary equality variables e_{s,t,delta} = [h_s - h_t = delta];
one clause per 4-cycle through vertex 0 forbidding a repeated colour
when all its generators are selected. See sat810.py / search810.py.
The n=43 witness was found by simulated annealing and then verified
the same way. Deletion witnesses delete t vertices and t colours
(keeping n-1 resp. n-2 vertices and colours) chosen to maximise the
remaining edge count; the explicit edge lists are in witnesses.json.

AI assistance (Mega, an AI agent) was used for the search, code and
packaging, declared here and in the submission. Signed: Aleznox.
License: MIT.
