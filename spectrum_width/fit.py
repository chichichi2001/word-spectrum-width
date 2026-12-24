"""Fitting the model to a table of word counts, and delta (Sections 2.1-2.3 and Appendix A.2 of the paper).

For each a on a lattice (0.05, 0.10, ..., 100) eps is set so that the model has the Gini coefficient of the table.
The distance is the root mean square of the shortest distances from the points of the data Lorenz curve to the model
curve (resampled to 20,001 points equally spaced in arc length). The a with the smallest distance is taken.
"""
import math

import numpy as np
from scipy.spatial import cKDTree

from . import model

STEP = 0.05
LATTICE = np.round(np.arange(0.05, 100.0001, STEP), 2)
COARSE = np.round(np.concatenate([np.arange(0.2, 20.0001, 0.2), np.arange(21.0, 100.0001, 1.0)]), 2)
N_CURVE = 20_001
SEED_FACTOR = 1.5      # coarse local minima within this factor of the best coarse distance are followed down
NEAR_FACTOR = 1.05     # "near-best" fits: distance within this factor of the smallest
LOOKAHEAD = 20         # lattice points also computed on both sides of every near-best point


def _by_arc_length(h, w, n):
    t = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(h), np.diff(w)))])
    u = np.linspace(0.0, t[-1], n)
    return np.interp(u, t, h), np.interp(u, t, w)


def distance(a, eps, h_data, w_data):
    h, w, _ = model.lorenz(a, eps)
    h, w = _by_arc_length(h, w, N_CURVE)
    d = cKDTree(np.column_stack([h, w])).query(np.column_stack([h_data, w_data]))[0]
    return float(np.sqrt((d ** 2).mean()))


def search(counts):
    """{'a', 'eps', 'distance', 'at_edge', 'evaluated': {a: (eps, distance)}} for one table of counts."""
    h, w = model.lorenz_of_counts(np.asarray(counts, dtype=np.int64))
    G = model.gini_of_curve(h, w)
    done, unreachable = {}, set()

    def ev(i):
        if i in unreachable:
            return np.inf
        if i not in done:
            a = float(LATTICE[i])
            try:
                e = model.eps_for_gini(a, G)
            except ValueError:               # no eps gives this Gini coefficient at this a
                unreachable.add(i)
                return np.inf
            done[i] = (e, distance(a, e, h, w))
        return done[i][1]

    n = len(LATTICE)
    index = {float(a): i for i, a in enumerate(LATTICE)}
    ci = [index[float(a)] for a in COARSE]
    vals = [ev(i) for i in ci]
    best = min(vals)
    if not np.isfinite(best):
        raise ValueError("no a on the coarse lattice reaches the Gini coefficient of the table")
    for j, i in enumerate(ci):
        is_min = (j == 0 or vals[j] <= vals[j - 1]) and (j == len(ci) - 1 or vals[j] <= vals[j + 1])
        if not (np.isfinite(vals[j]) and is_min and vals[j] <= SEED_FACTOR * best):
            continue
        while True:                          # walk down to the lattice minimum
            k = min((k for k in (i - 1, i + 1) if 0 <= k < n), key=ev)
            if ev(k) >= ev(i):
                break
            i = k
    changed = True
    while changed:                           # fill in the surroundings of the near-best points
        changed = False
        dmin = min(v[1] for v in done.values())
        for i in [i for i, v in done.items() if v[1] <= NEAR_FACTOR * dmin]:
            for k in range(max(0, i - LOOKAHEAD), min(n, i + LOOKAHEAD + 1)):
                if k not in done and k not in unreachable:
                    ev(k)
                    changed = True
    ib = min(done, key=lambda i: done[i][1])
    return dict(a=float(LATTICE[ib]), eps=done[ib][0], distance=done[ib][1],
                at_edge=ib in (0, n - 1) or (ib + 1) in unreachable,
                evaluated={float(LATTICE[i]): done[i] for i in sorted(done)})


def delta_of(a, eps):
    """delta = |log10(D |mu|)|: the number of decades between the two knees."""
    return abs(math.log10(math.expm1(a) * abs(model.solve_mu(a, eps))))


def measure(counts):
    """Fit one table of counts (one number per word type). 'decided' is the rule of Appendix A.2."""
    c = np.asarray([x for x in counts if x > 0], dtype=np.int64)
    out = dict(N=int(c.sum()), V=len(c), f1=int((c == 1).sum()), decided=False, delta=None)
    if len(c) < 3 or np.all(c == c[0]):
        return out
    r = search(c)
    a, eps = r["a"], r["eps"]
    mu = model.solve_mu(a, eps)
    b = math.log1p(1.0 / abs(mu))            # the mirror partner of a
    lo = min(a, b)
    ev = {int(round(x / STEP)) for x, v in r["evaluated"].items() if np.isfinite(v[1])}
    g = int(round(lo / STEP))
    decided = (g - 1) in ev and (g + 1) in ev and not (a > b and r["at_edge"])
    out.update(a=a, eps=eps, mu=mu, mirror=b, distance=r["distance"], decided=bool(decided),
               delta=delta_of(a, eps) if decided else None)
    return out
