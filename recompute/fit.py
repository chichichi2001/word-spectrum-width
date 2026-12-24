"""Rebuild of the fitting procedure from paper.md sec 2.1 and appendix A.2 only.

Model (continuum, N -> infinity), levels s in [0,1]:
  E(s) = (e^{a s} - 1)/D, D = e^a - 1
  rho(s) = T/(E(s) - mu), T = eps - mu, mu < 0
  normalisation int rho ds = 1  <=> eq. 5 of Frahm & Shepelyansky
We work with x = D|mu| = -mu*D > 0 (so delta = |log10 x|).
"""
import math
import numpy as np
from scipy.optimize import brentq
from scipy.special import spence
from scipy.spatial import cKDTree


def Li2(z):
    # real dilogarithm for z <= 1 ; scipy.spence(w) = Li2(1-w)
    return spence(1.0 - z)


def D_of(a):
    return math.expm1(a)


def Ec_of(a):
    # mean of E over uniform s (equipartition limit, mu -> -inf): upper bound for eps with T>0
    D = D_of(a)
    return 1.0 / a - 1.0 / D


def _Lratio(logx, a):
    """ln((1 - e^{-a}(1-x))/x) / (1-x), stable near x = 1; takes log x."""
    x = math.exp(logx) if logx < 700 else float('inf')
    ea = math.exp(-a)
    if math.isinf(x):
        # (ln(e^{-a} x + 1 - e^{-a}) - ln x)/(1-x) for huge x
        return -(math.log(ea + (1.0 - ea) * math.exp(-logx))) / (1.0 - x)
    y = 1.0 - x
    if abs(y) < 1e-6:
        return (1.0 - ea) + y * (1.0 - ea * ea) / 2.0
    return (math.log1p(-ea * y) - logx) / y


def norm_residual(logx, a, eps):
    """eq.5 : 1 = (D eps + x)/(a(1-x)) ln(...)  -> return RHS - 1"""
    x = math.exp(min(logx, 700.0))
    D = D_of(a)
    return (D * eps + x) / a * _Lratio(logx, a) - 1.0


def solve_logx(a, eps):
    """solve eq.5 for log x, x = D|mu|. Returns log x or None."""
    lo, hi = -10.0, 0.0
    flo = norm_residual(lo, a, eps)
    while flo <= 0 and lo > -1e12:
        lo *= 4.0
        flo = norm_residual(lo, a, eps)
    if flo <= 0:
        return None
    fhi = norm_residual(hi, a, eps)
    while fhi > 0 and hi < 700:
        hi += 20.0
        fhi = norm_residual(hi, a, eps)
    if fhi > 0:
        return None
    # if lo was extended, tighten: bracket [lo, lo/4]
    lx = brentq(norm_residual, lo, hi, args=(a, eps), xtol=1e-13, rtol=1e-15, maxiter=1000)
    return lx


def solve_x(a, eps):
    lx = solve_logx(a, eps)
    return None if lx is None else math.exp(lx)


def model_gini(a, eps, logx=None):
    if logx is None:
        logx = solve_logx(a, eps)
        if logx is None:
            return None
    x = math.exp(logx)
    D = D_of(a)
    c = 1.0 - x
    ea = math.exp(-a)
    # int_0^1 h(s) ds = K [ (Li2(c e^{-a}) - Li2(c))/a - ln x ],  K = (D eps + x)/(a c)
    if abs(c) < 1e-5:
        br_over_c = (ea - 1.0) / a + 1.0 + c * ((ea * ea - 1.0) / (4.0 * a) + 0.5)
        Ih = (D * eps + x) / a * br_over_c
    else:
        br = (Li2(c * ea) - Li2(c)) / a - logx
        Ih = (D * eps + x) / (a * c) * br
    mean_s = 1.0 - Ih            # int s dh
    r = x / (D * eps)            # -mu/eps ; T/eps = 1 + r
    # int w dh = (1+r) mean_s - r/2 ; G = 1 - 2 int w dh
    return 1.0 - 2.0 * (1.0 + r) * mean_s + r


def model_curve_param(a, eps, logx, s):
    """h(s), w(s) of the model Lorenz curve."""
    x = math.exp(logx)
    D = D_of(a)
    c = 1.0 - x
    K = (D * eps + x) / a
    # h(s) = K/c * ln((1 - c e^{-a s})/x)
    if abs(c) < 1e-9:
        # limit c->0: (1/c) ln((1-c e^{-as})/(1-c)) -> 1 - e^{-as}
        h = K * (1.0 - np.exp(-a * s))
    else:
        # ln(1 - c e^{-as}) = ln( -expm1(-as) + x e^{-as} )
        with np.errstate(divide='ignore'):
            t1 = np.log(-np.expm1(-a * s))
        h = K / c * (np.logaddexp(t1, logx - a * s) - logx)
    r = x / (D * eps)
    w = (1.0 + r) * s - r * h
    return h, w


def model_s_of_h(a, eps, logx, h):
    x = math.exp(logx)
    D = D_of(a)
    c = 1.0 - x
    if abs(c) < 1e-9:
        return -np.log1p(-h * a / (D * eps + x)) / a
    y = a * c * h / (D * eps + x)
    with np.errstate(divide='ignore', invalid='ignore', over='ignore'):
        if c > 0:
            # arg = -(x/c) expm1(y), y >= 0 ; compute log|arg|
            logexpm1 = np.where(y > 30, y + np.log1p(-np.exp(-np.minimum(y, 700))), np.log(np.expm1(np.minimum(y, 30))))
            logarg = logx - math.log(c) + logexpm1
            arg = -np.exp(np.minimum(logarg, 0.0))
        else:
            arg = -(x / c) * np.expm1(y)
        s = -np.log1p(arg) / a
    s = np.where(np.isfinite(s), s, 1.0)
    return s


def model_curve_resampled(a, eps, logx, npts=20001, ndense=200001):
    s1 = np.linspace(0.0, 1.0, ndense)
    hh = np.linspace(0.0, 1.0, ndense)
    s2 = model_s_of_h(a, eps, logx, hh)
    s3 = np.geomspace(1e-12, 1.0, ndense)
    s = np.unique(np.clip(np.concatenate([s1, s2, s3, [0.0, 1.0]]), 0.0, 1.0))
    h, w = model_curve_param(a, eps, logx, s)
    # enforce end points exactly
    h[0], w[0] = 0.0, 0.0
    h[-1], w[-1] = 1.0, 1.0
    seg = np.hypot(np.diff(h), np.diff(w))
    L = np.concatenate([[0.0], np.cumsum(seg)])
    t = np.linspace(0.0, L[-1], npts)
    return np.interp(t, L, h), np.interp(t, L, w)


def data_curve(counts):
    c = np.sort(np.asarray(counts, dtype=np.float64))
    wealth = c - 1.0
    V = len(c)
    h = np.arange(V + 1) / V
    cw = np.concatenate([[0.0], np.cumsum(wealth)])
    w = cw / cw[-1]
    # Gini = 1 - 2 * area under Lorenz polygon (trapezoid)
    area = np.sum(np.diff(h) * (w[1:] + w[:-1]) / 2.0)
    return h, w, 1.0 - 2.0 * area


def solve_eps(a, G):
    Ec = Ec_of(a)
    lo = math.log(1e-9)
    hi = math.log(0.999 * Ec)

    def f(le):
        g = model_gini(a, math.exp(le))
        return (g if g is not None else float('nan')) - G

    flo, fhi = f(lo), f(hi)
    if not (np.isfinite(flo) and np.isfinite(fhi)) or flo * fhi > 0:
        return None
    le = brentq(f, lo, hi, xtol=1e-14, rtol=1e-15, maxiter=500)
    return math.exp(le)


class Fitter:
    def __init__(self, counts, npts=20001):
        self.h, self.w, self.G = data_curve(counts)
        self.pts = np.column_stack([self.h, self.w])
        self.cache = {}
        self.npts = npts

    def at(self, i):
        """i : grid index, a = 0.05 * i (i = 1..2000)."""
        if i in self.cache:
            return self.cache[i]
        a = round(0.05 * i, 10)
        res = None
        eps = solve_eps(a, self.G)
        if eps is not None:
            lx = solve_logx(a, eps)
            if lx is not None:
                mh, mw = model_curve_resampled(a, eps, lx, self.npts)
                tree = cKDTree(np.column_stack([mh, mw]))
                d, _ = tree.query(self.pts)
                dist = float(np.sqrt(np.mean(d * d)))
                res = dict(a=a, eps=eps, logx=lx, dist=dist)
        self.cache[i] = res
        return res

    def dist(self, i):
        r = self.at(i)
        return r['dist'] if r is not None else float('inf')


IMIN, IMAX = 1, 2000


def coarse_indices():
    # 20 まで 0.2 刻み (0.2..20), そこから 100 まで 1 刻み (21..100)
    idx = list(range(4, 401, 4)) + list(range(420, 2001, 20))
    return idx


def fit_counts(counts, full_grid=False):
    F = Fitter(counts)
    ci = coarse_indices()
    for i in ci:
        F.at(i)
    dc = [F.dist(i) for i in ci]
    best = min(dc)
    # local minima on coarse grid within 1.5x best
    starts = []
    for k, i in enumerate(ci):
        d = dc[k]
        if not np.isfinite(d) or d > 1.5 * best:
            continue
        left = dc[k - 1] if k > 0 else float('inf')
        right = dc[k + 1] if k < len(ci) - 1 else float('inf')
        if d <= left and d <= right:
            starts.append(i)
    # descend on fine grid
    for i in starts:
        cur = i
        while True:
            cand = [j for j in (cur - 1, cur + 1) if IMIN <= j <= IMAX]
            dj = {j: F.dist(j) for j in cand}
            jbest = min(dj, key=dj.get)
            if dj[jbest] < F.dist(cur):
                cur = jbest
            else:
                break
    # +-20 around every grid point within 1.05x of min
    computed = {i: F.dist(i) for i in list(F.cache)}
    dmin = min(computed.values())
    near = [i for i, d in computed.items() if d <= 1.05 * dmin]
    for i in near:
        for j in range(i - 20, i + 21):
            if IMIN <= j <= IMAX:
                F.at(j)
    if full_grid:
        for j in range(IMIN, IMAX + 1):
            F.at(j)
    computed = {i: F.dist(i) for i in list(F.cache)}
    ibest = min(computed, key=computed.get)
    r = F.at(ibest)
    a, eps, lx = r['a'], r['eps'], r['logx']
    D = D_of(a)
    logabsmu = lx - math.log(D)
    mu = -math.exp(logabsmu)
    # b = ln(1 + 1/|mu|)
    b = math.log1p(math.exp(-logabsmu)) if -logabsmu < 700 else -logabsmu
    delta = abs(lx) / math.log(10.0)
    lo_a, hi_a = min(a, b), max(a, b)
    side = 'lo' if a <= b else 'hi'
    # decided?
    jlo = int(round(lo_a / 0.05))
    neigh_ok = (IMIN <= jlo - 1 and jlo + 1 <= IMAX and F.at(jlo - 1) is not None
                and F.at(jlo + 1) is not None)
    at_edge = False
    if side == 'hi':
        if ibest == IMAX or F.at(ibest + 1) is None:
            at_edge = True
    decided = bool(neigh_ok and not at_edge)
    return dict(a=a, eps=eps, mu=mu, logx=lx, delta=delta, b=b, lo=lo_a, hi=hi_a, side=side,
                dist=r['dist'], G=F.G, decided=decided, at_edge=at_edge,
                n_evaluated=len(F.cache), fitter=F)
