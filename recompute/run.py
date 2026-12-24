"""Apply the independent fitting code (fit.py in this folder) to the New Testament tables of data/.
python3 recompute/run.py               all 156 tables (about 15 minutes on 2 cores)
python3 recompute/run.py original      only the 39 original texts"""
import multiprocessing as mp
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from fit import fit_counts
from spectrum_width import tables as T


def job(x):
    id_, kind, t = x
    r = fit_counts(T.counts_from(t))
    return id_, kind, r["a"], r["delta"], r["decided"], t["a"], t["delta"]


if __name__ == "__main__":
    kinds = sys.argv[1:] or ["original", "1-gram", "2-gram", "3-gram"]
    J = [(b["id"], k, b["tables"][k]) for b in T.load("new_testament")["books"] for k in kinds]
    with mp.Pool() as pool:
        rows = pool.map(job, J, chunksize=1)
    ratio = [r[3] / r[6] for r in rows]
    print(f"{len(rows)} tables: same a in {sum(abs(r[2] - r[5]) < 0.025 for r in rows)}, fit decided in {sum(r[4] for r in rows)}, "
          f"delta / stored delta between {min(ratio):.5f} and {max(ratio):.5f}")
