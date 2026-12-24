"""The Rayleigh-Jeans model of word-frequency Lorenz curves, written from the equations of
K. M. Frahm and D. L. Shepelyansky, "Thermodynamics of words", arXiv:2611.14039 (2026), Sections 3-4.

Levels        E(s) = (exp(a s) - 1) / D,  D = exp(a) - 1,  0 <= s <= 1
Occupation    rho(s) = T / (E(s) - mu),  T = eps - mu,  mu < 0
mu follows from a and eps through their Eq. (5):
              1 = (eps - mu) / (a (1/D + mu)) * ln( exp(-a) (1 - mu) / (-mu) )
Lorenz curve  h(s) = (eps - mu) / (a (1/D + mu)) * ln( (1 - c exp(-a s)) / (1 - c) ),  c = 1 + mu D
              w(s) = (1 - mu/eps) s + (mu/eps) h(s)                                      (their Eq. 3)
"""
import numpy as np
from scipy.optimize import brentq

_S = np.unique(np.concatenate([np.geomspace(1e-16, 1e-3, 6000), np.linspace(1e-3, 1.0, 20000), [0.0]]))


def _solve_log_minus_mu(a, eps):
    """log(-mu) from Eq. (5). Solving for the logarithm keeps extremely small -mu from underflowing."""
    D = np.expm1(a)
    if not 0 < eps < 1.0 / a - 1.0 / D:          # a positive temperature needs eps below the mean level energy
        raise ValueError(f"eps={eps} is outside the allowed range for a={a}")

    def g(logx):
        x = np.exp(logx)
        c = 1.0 - x * D
        num = np.log1p(-c * np.exp(-a)) - (logx + np.log(D))
        L = -np.expm1(-a) if abs(c) < 1e-10 else num / c
        return float((eps + x) * (D / a) * L - 1.0)

    lo = -2.0 * a / (eps * D) - 100.0
    hi = np.log(1e3)
    while g(hi) > 0:
        hi += 10.0
        if hi > 600:
            raise ValueError(f"no root for a={a}, eps={eps}")
    return float(brentq(g, lo, hi, xtol=1e-12, rtol=1e-14, maxiter=2000))


def solve_mu(a, eps):
    return -float(np.exp(_solve_log_minus_mu(a, eps)))


def lorenz(a, eps, s=_S):
    """(h, w, mu): share of people and share of wealth on the grid s, and the chemical potential."""
    D = np.expm1(a)
    logx = _solve_log_minus_mu(a, eps)
    x = np.exp(logx)
    mu = -x
    c = 1.0 - x * D
    s = np.asarray(s, dtype=np.float64)
    with np.errstate(divide="ignore"):
        inner = np.log(-np.expm1(-a * s) + x * D * np.exp(-a * s)) - (logx + np.log(D))
    inner = np.where(s == 0, 0.0, inner)
    if abs(c) > 1e-10:
        h = (eps + x) * (D / a) * inner / c
    else:
        h = (eps + x) * (D / a) * (-np.expm1(-a * s))
    w = (1.0 - mu / eps) * s + (mu / eps) * h
    return h, w, mu


def gini_of_curve(h, w):
    """1 - 2 x the area under a piecewise-linear Lorenz curve."""
    return float(1.0 - np.sum(np.diff(h) * (w[1:] + w[:-1])))


def gini_of_model(a, eps):
    h, w, _ = lorenz(a, eps)
    return gini_of_curve(h, w)


def lorenz_of_counts(counts):
    """One word type = one person, wealth = count - 1. Returns N + 1 points (share of people, share of wealth)."""
    f = np.sort(np.asarray(counts, dtype=np.float64))
    wealth = f - 1.0
    n = len(f)
    return np.arange(n + 1) / n, np.concatenate([[0.0], np.cumsum(wealth)]) / wealth.sum()


def eps_for_gini(a, G):
    """The eps at which the model has the Gini coefficient G (Brent's method in log eps)."""
    hi = (1.0 / a - 1.0 / np.expm1(a)) * 0.999
    return float(np.exp(brentq(lambda le: gini_of_model(a, np.exp(le)) - G, np.log(1e-9), np.log(hi),
                               xtol=1e-12, rtol=1e-12, maxiter=300)))
