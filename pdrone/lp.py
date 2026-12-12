"""Tiny dense two-phase simplex solver (Bland's rule). Standard library only.

Used by the control-allocation analysis. Problems here have < 40 variables,
so clarity is preferred over speed.
"""
from __future__ import annotations

EPS = 1e-10


def _pivot(T: list[list[float]], r: int, c: int) -> None:
    pv = T[r][c]
    T[r] = [v / pv for v in T[r]]
    Tr = T[r]
    for i, Ti in enumerate(T):
        if i != r:
            f = Ti[c]
            if f != 0.0:
                T[i] = [a - f * b for a, b in zip(Ti, Tr)]


def _simplex(T, basis, cost, allowed) -> str:
    m = len(T)
    ncols = len(cost)
    for _ in range(20000):
        in_basis = set(basis)
        cb = [cost[b] for b in basis]
        enter = None
        for j in range(ncols):
            if not allowed[j] or j in in_basis:
                continue
            reduced = cost[j] - sum(cb[i] * T[i][j] for i in range(m))
            if reduced > 1e-9:
                enter = j
                break
        if enter is None:
            return "optimal"
        leave, best = None, None
        for i in range(m):
            a = T[i][enter]
            if a > 1e-9:
                ratio = T[i][-1] / a
                if (best is None or ratio < best - EPS
                        or (abs(ratio - best) <= EPS and basis[i] < basis[leave])):
                    best, leave = ratio, i
        if leave is None:
            return "unbounded"
        _pivot(T, leave, enter)
        basis[leave] = enter
    raise RuntimeError("simplex iteration limit reached")


def linprog_max(c: list[float], A: list[list[float]], b: list[float]):
    """Maximize c.x subject to A x = b, x >= 0.

    Returns (status, x, objective) where status is 'optimal', 'infeasible'
    or 'unbounded' (x and objective are None unless optimal).
    """
    m, n = len(A), len(c)
    T = []
    for i in range(m):
        row, rhs = list(map(float, A[i])), float(b[i])
        if rhs < 0:
            row, rhs = [-v for v in row], -rhs
        T.append(row + [1.0 if k == i else 0.0 for k in range(m)] + [rhs])
    basis = [n + i for i in range(m)]

    # Phase 1: minimise the sum of artificials.
    _simplex(T, basis, [0.0] * n + [-1.0] * m, [True] * (n + m))
    if sum(T[i][-1] for i in range(m) if basis[i] >= n) > 1e-7:
        return "infeasible", None, None

    # Drive zero-valued artificials out of the basis; drop redundant rows.
    for i in range(m):
        if basis[i] >= n:
            for j in range(n):
                if abs(T[i][j]) > 1e-9:
                    _pivot(T, i, j)
                    basis[i] = j
                    break
    keep = [i for i in range(len(T)) if basis[i] < n]
    T = [T[i] for i in keep]
    basis = [basis[i] for i in keep]

    # Phase 2.
    status = _simplex(T, basis, list(map(float, c)) + [0.0] * m, [True] * n + [False] * m)
    if status == "unbounded":
        return "unbounded", None, None
    x = [0.0] * n
    for i, bi in enumerate(basis):
        x[bi] = T[i][-1]
    return "optimal", x, sum(ci * xi for ci, xi in zip(c, x))
