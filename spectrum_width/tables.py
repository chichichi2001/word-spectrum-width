"""Reading the data files. A table of word counts is stored as its frequency spectrum {k: number of word types that
occur k times}; it holds no words. The spectrum and the list of counts carry the same information."""
import json
import math
import os

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def load(name):
    with open(os.path.join(DATA, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def spectrum_of(counts):
    out = {}
    for c in sorted(int(c) for c in counts):
        out[c] = out.get(c, 0) + 1
    return {str(k): v for k, v in out.items()}


def counts_from(table):
    return [int(k) for k, v in table["spectrum"].items() for _ in range(v)]


def f(table, k):
    """Number of word types that occur k times."""
    return table["spectrum"].get(str(k), 0)


def delta_k(table, k):
    """The low-frequency formula of Section 4.3."""
    return math.log10((2 * k - 1) / (2 * k - 3)) * table["V"] / f(table, k)


def delta_234(table):
    """Geometric mean over k = 2, 3, 4; None if one of the three counts is absent."""
    if not all(f(table, k) for k in (2, 3, 4)):
        return None
    return math.prod(delta_k(table, k) for k in (2, 3, 4)) ** (1 / 3)
