"""Figures 1-3 of the paper from data/. Writes figures/fig1.pdf, fig2.pdf, fig3.pdf and .png previews.
python3 scripts/figures.py          needs matplotlib and the font Noto Sans CJK JP"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import NullFormatter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from spectrum_width import tables as T

plt.rcParams.update({
    "font.family": "Noto Sans CJK JP", "font.size": 8, "axes.linewidth": 0.6, "xtick.major.width": 0.6,
    "ytick.major.width": 0.6, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42,
    "legend.frameon": False})
ORIGINAL, THREE, TWO, ONE = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, BAND = "#333333", "#e9e9e9"
WIDTH = 3.15                                                # inches, one column

B = T.load("new_testament")["books"]
length = np.array([b["mean_word_length"] for b in B])
D = {k: np.array([b["tables"][k]["delta"] for b in B]) for k in ("original", "1-gram", "2-gram", "3-gram")}


def save(fig, n):
    os.makedirs(os.path.join(ROOT, "figures"), exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(ROOT, "figures", f"fig{n}.{ext}"), dpi=200, metadata={"CreationDate": None} if ext == "pdf" else None)
    plt.close(fig)


def log_axis(axis, ticks):
    axis.set_minor_formatter(NullFormatter())
    axis.set_ticks(ticks)
    axis.set_ticklabels([f"{t:g}" for t in ticks])


# ---- Figure 1: delta of the original and the generated texts
fig, ax = plt.subplots(figsize=(WIDTH, 2.4))
ax.axhspan(D["original"].min(), D["original"].max(), color=BAND, zorder=0, lw=0)
for z, (k, c, m, size, label) in enumerate((("1-gram", ONE, "D", 11, "文字 1-gram"), ("2-gram", TWO, "s", 11, "文字 2-gram"),
                                            ("3-gram", THREE, "^", 16, "文字 3-gram"), ("original", ORIGINAL, "o", 16, "原文"))):
    ax.scatter(length, D[k], s=size, marker=m, color=c, edgecolor="white", linewidth=0.4, label=label, zorder=3 + z)
for id_, k, label, dx, dy in (("san-sanvel", "original", "サンスクリット", 0.15, 1.12), ("zh", "3-gram", "中国語", 0.12, 0.92),
                              ("ja", "3-gram", "日本語", 0.12, 1.0)):
    i = next(j for j, b in enumerate(B) if b["id"] == id_)
    ax.annotate(label, (length[i], D[k][i]), xytext=(length[i] + dx, D[k][i] * dy), fontsize=6.5, color=INK,
                arrowprops=dict(arrowstyle="-", lw=0.4, color="#888888"))
ax.set_yscale("log")
log_axis(ax.yaxis, [0.5, 1, 2, 5, 10, 20, 40])
ax.set_xlabel("語の平均の長さ（符号位置の数）")
ax.set_ylabel("δ（対数目盛）")
ax.tick_params(colors=INK)
h, l = ax.get_legend_handles_labels()
fig.legend(h[::-1], l[::-1], loc="upper center", ncol=4, fontsize=6.5, handletextpad=0.1, columnspacing=0.7, bbox_to_anchor=(0.55, 1.0))
fig.tight_layout(pad=0.3, rect=(0, 0, 1, 0.92))
save(fig, 1)

# ---- Figure 2: delta read from the word types that occur 2, 3 and 4 times
X = T.load("books_and_laws")["texts"]
found = [t for b in B for t in b["tables"].values()]
found += [t for w in T.load("forty_works")["works"] for k, t in w["tables"].items() if k.endswith(", 30000 words") and t["decided"]]
books = [x["tables"]["original"] for x in X if x["kind"] == "book"]
laws = [x["tables"]["original"] for x in X if x["kind"] == "law"]
made = [t for x in X for k, t in x["tables"].items() if k != "original"]
xy = lambda ts: np.array([(T.delta_234(t), t["delta"]) for t in ts if T.delta_234(t)])
fig, ax = plt.subplots(figsize=(WIDTH, 2.6))
lim = (0.7, 50)
ax.plot(lim, lim, color="#bbbbbb", lw=0.6, zorder=1)
for ts, c, m, size, label in ((found, "#9c9c9c", "o", 6, "見つけた側（新約・40 作品、原文と生成文）"),
                              (made, TWO, "s", 12, "確かめた側：本と法律の生成文"),
                              (books, ORIGINAL, "o", 16, "確かめた側：本 20 冊"),
                              (laws, THREE, "^", 20, "確かめた側：法律 5 本")):
    p = xy(ts)
    ax.scatter(p[:, 0], p[:, 1], s=size, marker=m, color=c, edgecolor="white", linewidth=0.3, zorder=3, label=label)
rank = lambda v: np.argsort(np.argsort(v))
p, q = xy(books), xy(laws)
rho = np.corrcoef(rank(p[:, 0]), rank(p[:, 1]))[0, 1]
ax.text(0.97, 0.05, f"本 20 冊の順位相関：{rho:.3f}\n比 $\\delta_{{234}}/\\delta$ の中央値\n"
        f"本 {np.median(p[:, 0] / p[:, 1]):.2f}、法律 {np.median(q[:, 0] / q[:, 1]):.2f}",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=6.5, color=INK)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlim(lim)
ax.set_ylim(lim)
for axis in (ax.xaxis, ax.yaxis):
    log_axis(axis, [1, 2, 5, 10, 20, 50])
ax.set_xlabel("2・3・4 回の語から読んだ δ（$\\delta_{234}$）")
ax.set_ylabel("当てはめの δ")
ax.legend(loc="upper left", fontsize=6, handletextpad=0.2, borderaxespad=0.2)
fig.tight_layout(pad=0.3)
save(fig, 2)

# ---- Figure 3: generated minus original, and the Voynich manuscript
V = T.load("voynich")
gap = D["3-gram"] - D["original"]
slope, icept = np.polyfit(length, gap, 1)
vx = V["mean_word_length"]
vy = np.mean([V["tables"][f"3-gram, letters, seed {s}"]["delta"] for s in (1, 2, 3, 4)]) - V["tables"]["original"]["delta"]
fig, ax = plt.subplots(figsize=(WIDTH, 2.3))
xs = np.linspace(min(length.min(), vx) - 0.2, length.max() + 0.2, 50)
ax.axhline(0, color="#bbbbbb", lw=0.6, zorder=1)
ax.plot(xs, slope * xs + icept, color=ORIGINAL, lw=1.0, ls="--", zorder=2, label="最小二乗の直線")
ax.scatter(length, gap, s=12, color=ORIGINAL, edgecolor="white", linewidth=0.4, zorder=3, label="新約 39 言語")
ax.scatter([vx], [vy], s=40, marker="*", color=INK, zorder=4, label="ヴォイニッチ手稿")
ax.set_xlabel("語の平均の長さ（符号位置の数）")
ax.set_ylabel("δ(文字 3-gram) − δ(原文)")
ax.legend(loc="upper left", fontsize=6.5, handletextpad=0.2, borderaxespad=0.2)
fig.tight_layout(pad=0.3)
save(fig, 3)
print("figures/fig1-fig3 written; Figure 2 holds", len(xy(found)) + len(p) + len(q) + len(xy(made)), "points")
