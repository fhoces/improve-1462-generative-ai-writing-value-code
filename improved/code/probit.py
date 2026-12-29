"""Equation (1) of the paper: Pr(select AI) = Phi(a + b*dw); value of the AI help = -dw* = a/b (Section 3.4)."""
import csv
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm

import settings as S


def fit_cells(dw, k, n):
    """Binomial probit on cells: k choices of AI out of n (k may be fractional). Returns a, b, value."""
    dw, k, n = map(lambda v: np.asarray(v, float), (dw, k, n))

    def nll(p):
        q = np.clip(norm.cdf(p[0] + p[1] * dw), 1e-12, 1 - 1e-12)
        return -(k * np.log(q) + (n - k) * np.log(1 - q)).sum()

    res = minimize(nll, x0=[0.0, 1.0], method="BFGS", options={"gtol": 1e-10})
    if not res.success and res.status != 2:
        sys.exit(f"STOP: probit did not converge: {res.message}")
    a, b = res.x
    if b <= 0:
        sys.exit("STOP: slope of the probit is not positive; the threshold is not defined")
    return float(a), float(b), float(a / b)


def cells_from_shares(rows, series):
    """Cells from the figure reading: equal cell sizes (settings.EQUAL_CELLS)."""
    rs = [r for r in rows if r["series"] == series and not (r["hidden"] and S.DROP_HIDDEN)]
    if not S.EQUAL_CELLS:
        sys.exit("STOP: only equal cells are defined")
    n = S.N_TREATMENT[series] / len(S.OFFERS)
    dw = [r["dw"] for r in rs]
    k = [r["share"] * n for r in rs]
    return dw, k, [n] * len(rs)


# Participant-level path (route 3 part): a file laid out as the paper describes its records.
REQUIRED = ["participant_id", "treatment", "task", "offer_ai", "chosen_mode", "attention_1_pass", "attention_2_pass"]


def read_participants(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit(f"STOP: no rows in {path}")
    miss = [c for c in REQUIRED if c not in rows[0]]
    if miss:
        sys.exit(f"STOP: columns missing in {path}: {miss}")
    return rows


def cells_from_participants(rows, series, task=None):
    """Keep rows that passed both attention checks (Section 3.3); one treatment; dw = offer - 3; outcome = chose the AI mode."""
    kept = [r for r in rows if r["attention_1_pass"] == "1" and r["attention_2_pass"] == "1"
            and r["treatment"] == series and (task is None or r["task"] == task)]
    cells = {}
    for r in kept:
        dw = round(float(r["offer_ai"]) - S.FIXED_PAY, 4)
        k, n = cells.get(dw, (0, 0))
        cells[dw] = (k + (r["chosen_mode"] == series), n + 1)
    dws = sorted(cells)
    return dws, [cells[d][0] for d in dws], [cells[d][1] for d in dws], len(kept)
