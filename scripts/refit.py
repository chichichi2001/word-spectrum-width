"""Fit every table in data/ again and compare delta with the stored value.
python3 scripts/refit.py          all tables that hold a full spectrum (about 35 minutes on 2 cores)
python3 scripts/refit.py quick    the 39 original New Testament texts and the 8 Zipf tables (about 2 minutes)"""
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from spectrum_width import tables as T
from spectrum_width.fit import measure


def all_tables(quick):
    for b in T.load("new_testament")["books"]:
        for k, t in b["tables"].items():
            if k == "original" or not quick:
                yield f"New Testament {b['id']} {k}", t
    for t in T.load("zipf_tables")["tables"]:
        yield f"Zipf s = {t['s']} {t.get('seed', '')}", t
    if quick:
        return
    v = T.load("voynich")
    for group in (v["tables"], v["other_ways_of_cutting"], T.load("codex_seraphinianus")["tables"]):
        for k, t in group.items():
            yield k, t
    for w in T.load("forty_works")["works"]:
        for k, t in w["tables"].items():
            yield f"{w['id']} {k}", t


def job(x):
    name, t = x
    return name, t["delta"], measure(T.counts_from(t))["delta"]


if __name__ == "__main__":
    J = list(all_tables("quick" in sys.argv))
    worst, bad = 0.0, 0
    with mp.Pool() as pool:
        for n, (name, old, new) in enumerate(pool.imap_unordered(job, J), 1):
            d = float("inf") if new is None else abs(new - old)
            worst = max(worst, d)
            if d > 1e-6:
                bad += 1
                print("differs:", name, old, new, flush=True)
            if n % 50 == 0:
                print(n, "/", len(J), flush=True)
    print(f"{len(J)} tables fitted, {bad} differ, largest difference {worst:.1e}")
