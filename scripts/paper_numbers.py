"""Compute the numbers of the paper from data/ and compare each with the value printed in the paper.
python3 scripts/paper_numbers.py            about 30 seconds
Each line: section, what, value in the paper, value computed here, OK or DIFFERS."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from spectrum_width import fit, model
from spectrum_width import tables as T
from spectrum_width.generate import zipf_table

bad = 0


def check(section, what, paper, *values, digits=2):
    """paper: a number or a tuple of numbers, compared after rounding to the digits printed in the paper."""
    global bad
    paper = paper if isinstance(paper, tuple) else (paper,)
    got = tuple(round(float(v), digits) for v in values)
    ok = len(got) == len(paper) and all(abs(g - p) < 1e-9 for g, p in zip(got, paper))
    bad += not ok
    show = lambda t: ", ".join(f"{x:.{max(digits, 0)}f}" for x in t)
    print(f"{section:6s}{'OK      ' if ok else 'DIFFERS '}{what}：{show(paper)}" + ("" if ok else f"  （ここでの計算：{show(got)}）"))


def ranks(x):
    """Average ranks."""
    x = np.asarray(x, float)
    o = np.argsort(x, kind="stable")
    r = np.empty(len(x))
    r[o] = np.arange(len(x))
    for v in np.unique(x):
        r[x == v] = r[x == v].mean()
    return r


def rho(a, b):
    return float(np.corrcoef(ranks(a), ranks(b))[0, 1])


KINDS = ("1-gram", "2-gram", "3-gram")
B = T.load("new_testament")["books"]
name = {b["id"]: b for b in B}
real = {b["id"]: b["tables"]["original"] for b in B}
D = {k: np.array([b["tables"][k]["delta"] for b in B]) for k in ("original",) + KINDS}
length = np.array([b["mean_word_length"] for b in B])
lo, hi = D["original"].min(), D["original"].max()
inside = lambda x: lo <= x <= hi

# ---- 4.1, 4.2
check("4.1", "原文の δ の範囲（39 言語）", (1.9, 5.1), lo, hi, digits=1)
over = [b["id"] for b in B if b["tables"]["original"]["delta"] > 3.5]
check("4.1", f"3.5 を超えた言語の数 {over}", 1, len(over), digits=0)
check("4.2", "範囲に入った文字 3-gram の生成文", 5, sum(map(inside, D["3-gram"])), digits=0)
check("4.2", "範囲より上、下", (32, 2), (D["3-gram"] > hi).sum(), (D["3-gram"] < lo).sum(), digits=0)
print("      下に出た言語：", [b["id"] for b, d in zip(B, D["3-gram"]) if d < lo])
ns = [i for i, b in enumerate(B) if b["id"] != "san-sandev"]
hi_ns = D["original"][ns].max()
check("4.2", "サンスクリットを除いた範囲", (1.9, 3.5), D["original"][ns].min(), hi_ns, digits=1)
check("4.2", "その範囲に入った文字 3-gram の生成文", 2, sum(lo <= x <= hi_ns for x in D["3-gram"]), digits=0)
gap = D["3-gram"] - D["original"]
check("4.2", "語の平均の長さと差の順位相関", 0.93, rho(length, gap))

# ---- 4.3
def lower_knee(t):          # in units of one occurrence: the wealth is 1 at the most frequent word
    top = max(map(int, t["spectrum"])) - 1
    return top * min(abs(t["mu"]), 1 / math.expm1(t["a"]))
knees = [lower_knee(t) for t in real.values()]
check("4.3", "下のニー（回数の単位）の最小", 0.0001, min(knees), digits=4)
check("4.3", "下のニー（回数の単位）の最大", 0.37, max(knees))
X = T.load("books_and_laws")["texts"]
books = [x["tables"]["original"] for x in X if x["kind"] == "book"]
laws = [x["tables"]["original"] for x in X if x["kind"] == "law"]
units = [t for x in X for t in x["tables"].values()]
R = lambda ts: rho([T.delta_234(t) for t in ts], [t["delta"] for t in ts])
M = lambda ts: np.median([T.delta_234(t) / t["delta"] for t in ts])
langs = sorted({x["language"] for x in X if x["kind"] == "book"})
check("3.2", f"本の数、言語の数 {langs}、法律の数", (20, 7, 5), len(books), len(langs), len(laws), digits=0)
check("4.3", "順位相関：原文 25 本、本 20 冊", (0.886, 0.991), R(books + laws), R(books), digits=3)
check("4.3", "δ_234 / δ の中央値：本 20 冊、法律 5 本", (1.11, 1.43), M(books), M(laws))
f1 = lambda t: T.f(t, 1) / t["V"]
print("      1 回だけの語の割合：法律", [round(f1(t), 2) for t in laws], " 本の中央値", round(float(np.median([f1(t) for t in books])), 2))
r21 = lambda t: T.f(t, 2) / T.f(t, 1)
for label, g, want in (("δ", lambda t: t["delta"], (0, 2, 5)), ("f_2/f_1", r21, (0, 2, 4))):
    v = [g(t) for t in real.values()]
    n = [sum(min(v) <= g(b["tables"][k]) <= max(v) for b in B) for k in KINDS]
    check("4.3", f"{label} で原文の範囲に入った生成文（1・2・3-gram）", want, *n, digits=0)

# ---- 4.4
zk = lambda k: k * (k + 1) * math.log10((2 * k - 1) / (2 * k - 3))
check("4.4", "Zipf の形の δ_k（k = 2, 3, 4, 10）", (2.9, 2.7, 2.9, 5.3), *(zk(k) for k in (2, 3, 4, 10)), digits=1)
check("4.4", "その幾何平均（k = 2, 3, 4）", 2.8, (zk(2) * zk(3) * zk(4)) ** (1 / 3), digits=1)
Z = T.load("zipf_tables")["tables"]
fixed = [t for t in Z if "seed" not in t]
drawn = [t for t in Z if "seed" in t]
check("4.4", "s = 1 の表の δ", 2.43, next(t["delta"] for t in fixed if t["s"] == 1))
check("4.4", "s = 0.8〜1.25 の δ の最小、最大", (2.4, 2.8), min(t["delta"] for t in fixed), max(t["delta"] for t in fixed), digits=1)
check("4.4", "引き直した表の δ の中央値", 0.87, np.median([t["delta"] for t in drawn]))
check("4.4", "引き直した表の 1 回だけの語の割合", 0.3, np.median([f1(t) for t in drawn]), digits=1)
print("      s = 1 の表の作り直し：", "一致" if T.spectrum_of(zipf_table(1.0)) == next(t for t in fixed if t["s"] == 1)["spectrum"] else "不一致")

# ---- 4.5
V = T.load("voynich")
slope, icept = np.polyfit(length, gap, 1)
expected = lambda x: slope * x + icept
m3 = np.mean([V["tables"][f"3-gram, letters, seed {s}"]["delta"] for s in (1, 2, 3, 4)])
check("4.5", "ヴォイニッチ手稿の差、見込み", (1.0, 5.5), m3 - V["tables"]["original"]["delta"], expected(V["mean_word_length"]), digits=1)
W = [r for r in T.load("voynich_transliterations")["rows"] if r["words"] == 30000 and not (r["file"] == "GC2a-n" and r["alphabet"] == "all")]
vd, vg, ve = [], [], []
for fn in dict.fromkeys(r["file"] for r in W):
    o = next(r for r in W if r["file"] == fn and r["kind"] == "original")
    vd.append(o["delta"])
    vg.append(np.mean([r["delta"] for r in W if r["file"] == fn and r["kind"] == "3-gram"]) - o["delta"])
    ve.append(expected(o["mean_word_length"]))
check("A.5", "書き起こしの数", 7, len(vd), digits=0)
check("A.5", "書き起こし 7 種の δ", (4.37, 5.04), min(vd), max(vd))
check("A.5", "生成文との差、見込み", (0.2, 1.1, 3.4, 5.5), min(vg), max(vg), min(ve), max(ve), digits=1)
check("4.5", "差が見込みの 4 分の 1 以下の書き起こし", 7, sum(g <= e / 4 for g, e in zip(vg, ve)), digits=0)

# ---- Limitations
near = T.load("near_best_fits")["rows"]
out = [r for r in near if r["delta"] > r["observed_decades"]]
inn = [r for r in near if r["delta"] <= r["observed_decades"]]
w = lambda r: r["delta_max"] - r["delta_min"]
check("限界", "δ がデータの富の幅を超えた言語", 10, len(out), digits=0)
check("限界", "データの富の幅（桁）", (2.7, 3.7), min(r["observed_decades"] for r in near), max(r["observed_decades"] for r in near), digits=1)
check("限界", "10 言語の δ の動き", (0.3, 1.1), min(map(w, out)), max(map(w, out)), digits=1)
check("限界", "ほかの 29 言語の中央値", 0.29, np.median(list(map(w, inn))))
s = next(r for r in near if r["id"] == "san-sandev")
check("限界", "サンスクリットの動く範囲", (4.6, 5.7), s["delta_min"], s["delta_max"], digits=1)
n5 = {}
for r in T.load("misread_letters")["rows"]:
    if r["share_of_letters_replaced"] == 0.05 and r["id"] in name:
        n5.setdefault(r["id"], []).append(r["delta"])
print("      文字を 5% 読み違えさせて範囲の外に出た言語：", sum(not inside(np.mean(v)) for v in n5.values()), "/", len(n5))

# ---- A.1: the mirror pair gives the same Lorenz curve
worst = 0
for a, eps in ((3.0, 0.02), (6.0, 0.01), (9.9, 0.005676), (12.0, 0.003)):
    mu = model.solve_mu(a, eps)
    b = math.log1p(1 / abs(mu))
    assert abs(abs(model.solve_mu(b, eps)) * math.expm1(a) - 1) < 1e-6
    h1, w1, _ = model.lorenz(a, eps)
    h2, w2, _ = model.lorenz(b, eps)
    g = np.linspace(0, 1, 2001)
    worst = max(worst, np.abs(np.interp(g, h1, w1) - np.interp(g, h2, w2)).max())
check("A.1", "鏡の組のローレンツ曲線の差が 10^-6 以下（4 組）", 1, worst <= 1e-6, digits=0)

# ---- A.2, A.4
n_nt = sum(t["decided"] for b in B for t in b["tables"].values())
n_v = sum(t["decided"] for t in V["tables"].values())
check("A.2", "決まった当てはめ：新約、ヴォイニッチ、確かめ、Zipf", (156, 25, 75, 8), n_nt, n_v, sum(t["decided"] for t in units), sum(t["decided"] for t in Z), digits=0)
check("A.4", "(1) 75 単位の順位相関", 0.991, R(units), digits=3)
check("A.4", "(2) 原文 25 本の順位相関", 0.886, R(books + laws), digits=3)
check("A.4", "(2) 原文 25 本の比の中央値", 1.12, M(books + laws))
check("A.4", "(3) 段 2 だけの順位相関", 0.159, rho([T.delta_k(t, 2) for t in books + laws], [t["delta"] for t in books + laws]), digits=3)

# ---- A.5
TL = T.load("new_testament_text_length")["rows"]
for n, want, m in ((3000, (1.72, 7.56), 39), (10000, (1.87, 6.20), 39), (30000, (1.90, 5.09), 39), (100000, (2.21, 3.83), 32)):
    v = [r["delta"] for r in TL if r["N"] == n]
    check("A.5", f"{n} 語の δ の範囲", want, min(v), max(v))
    check("A.5", f"{n} 語に届いた言語", m, len(v), digits=0)
S = T.load("new_testament_other_seeds")["rows"]
n = []
for sd in "234":
    n.append(sum(inside(r["delta"]) for r in S if r["kind"] == "3-gram" and r["seed_label"].endswith(":" + sd)))
print("      乱数の種 1〜4 で範囲に入った文字 3-gram：", [int(sum(map(inside, D["3-gram"])))] + list(map(int, n)))
A = lambda t: t["V"] / T.f(t, 1) - 1
q1 = lambda t: r21(t) / (A(t) / (2 + A(t)))
q2 = lambda t: T.f(t, 3) / T.f(t, 2) / ((1 + A(t)) / (3 + A(t)))
med = lambda g, ts: np.median([g(t) for t in ts])
check("A.5", "法律と本の A の中央値", (2.73, 0.77), med(A, laws), med(A, books))
check("A.5", "f_2/f_1 と A/(2 + A) の比：法律、本", (0.86, 1.02), med(q1, laws), med(q1, books))
check("A.5", "f_3/f_2 と (1 + A)/(3 + A) の比：法律", 1.00, med(q2, laws))
O = list(real.values()) + books + laws
G = [b["tables"][k] for b in B for k in KINDS] + [x["tables"][k] for x in X for k in x["tables"] if k != "original"]
check("A.5", "原文と生成文の数", (64, 167), len(O), len(G), digits=0)
check("A.5", "原文 64 本の f_2/f_1 の比の中央値", 1.05, med(q1, O))
check("A.5", "δ と A の順位相関：原文、生成文", (-0.85, -1.00), rho([A(t) for t in O], [t["delta"] for t in O]), rho([A(t) for t in G], [t["delta"] for t in G]))
P = {}
for r in T.load("letter_forms")["rows"]:
    P.setdefault((r["id"], r["relabelled"]), []).append(r["delta"])
base = {b["id"]: [b["tables"]["3-gram"]["delta"]] for b in B}
for r in S:
    if r["kind"] == "3-gram":
        base[r["id"]].append(r["delta"])
far = [b for b in B if expected(b["mean_word_length"]) >= 3.4]
d0 = [np.mean(base[b["id"]]) - b["tables"]["original"]["delta"] for b in far]
d1 = [np.mean(P[b["id"], "position forms"]) - b["tables"]["original"]["delta"] for b in far]
check("A.5", "見込みが 3.4 以上の言語", 30, len(far), digits=0)
check("A.5", "文字の形を分ける前と後の差の中央値", (6.4, 4.5), np.median(d0), np.median(d1), digits=1)
small = [b["id"] for b, d in zip(far, d1) if d <= expected(b["mean_word_length"]) / 4]
check("A.5", f"見込みの 4 分の 1 以下になった言語 {small}", 0, len(small), digits=0)
C = T.load("codex_seraphinianus")
c3 = np.mean([C["tables"][f"3-gram, seed {s}"]["delta"] for s in (1, 2, 3, 4)])
check("A.5", "コデックス・セラフィニアヌスの差、見込み", (2.6, 10.7), c3 - C["tables"]["original"]["delta"], expected(C["mean_word_length"]), digits=1)
print("\n合わなかった数：", bad)
sys.exit(bad > 0)
