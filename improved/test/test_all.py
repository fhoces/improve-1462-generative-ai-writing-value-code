"""Checks of the rebuild. python3 -I test/test_all.py <inputs folder> <out folder>

1. Step check: our fitted probabilities at dw = -1.5 and +1.5 against the authors' drawn curves of Figure 1a, read by the same reader.
   The drawn curves are the authors' result: they appear here only, never in code/.
2. Made-up participant files (made up, never the authors' data): the code recovers a known value; four planted errors must fail.
3. The printed targets of the paper, compared with out/results.tsv by the frozen match rule. The probit fitted again on the
   shares read off Figure 1a is a last step on the authors' drawn summaries: a step check reported with its numbers, carrying no level.
"""
import csv
import os
import random
import sys

import numpy as np
from scipy.stats import norm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "code"))
import settings as S  # noqa: E402
import digitize  # noqa: E402
import probit  # noqa: E402

checks = []


def record(name, ours, target, ok):
    checks.append((name, ours, target, "passed" if ok else "failed"))


# ---------- 1. step check against the drawn curves
def curve_center(a, bx, by, series, dw):
    """Center of the drawn curve at the first column near dw (moving inward) where it is free of markers and has a
    band of 6 to 16 colored rows inside the plot area (the legend sits above y = 1.05)."""
    top, bottom = by[0] * 1.05 + by[1], by[0] * -0.05 + by[1]
    m = digitize.color_mask(a, S.COLORS[series])
    start = int(round(bx[0] * dw + bx[1]))
    step = 1 if dw < 0 else -1
    for off in range(14, 80):
        col = start + step * off
        rows = [r for r in np.where(m[:, col])[0] if top < r < bottom]
        if not rows:
            continue
        runs, cur = [], [rows[0]]
        for i in rows[1:]:
            if i == cur[-1] + 1:
                cur.append(i)
            else:
                runs.append(cur); cur = [i]
        runs.append(cur)
        if len(runs) == 1 and 6 <= len(runs[0]) <= 16:
            return (np.mean(runs[0]) - by[1]) / by[0], (col - bx[1]) / bx[0]
    raise SystemExit(f"STOP: no clean column of the drawn curve near dw={dw} for {series}")


def step_check(inp, out):
    pdf = os.path.join(inp, "li2024_arxiv_v1.pdf")
    a = digitize.figure_array(pdf)
    bx, by = digitize.axes(a)
    res = {r["series"]: r for r in csv.DictReader(open(os.path.join(out, "results.tsv")), delimiter="\t")}
    for series in ("ai_primary", "human_primary"):
        A, B = float(res[series]["intercept_a"]), float(res[series]["slope_b"])
        for dw in (-1.5, 1.5):
            drawn, dw_at = curve_center(a, bx, by, series, dw)
            ours = norm.cdf(A + B * dw_at)
            record(f"step check of the figure reading: fitted Pr(AI) at dw={dw_at:+.3f}, {series} (drawn curve, tolerance 0.02)", round(ours, 3),
                   round(drawn, 3), abs(ours - drawn) <= 0.02)


# ---------- 2. made-up participant files
def make_fake(path, n_ai, n_hu, a_ai, b_ai, a_hu, b_hu, n_fail, seed):
    """Rows as the paper describes its records: one per participant, offer drawn from the 11 values, two tasks,
    two attention checks. Failures choose the AI offer at random with probability 0.9 (so a wrong filter shows)."""
    rnd = random.Random(seed)
    rows = []
    pid = 0
    for series, n, A, B in (("human_primary", n_hu, a_hu, b_hu), ("ai_primary", n_ai, a_ai, b_ai)):
        for i in range(n + n_fail):
            pid += 1
            x = rnd.choice(S.OFFERS)
            fail = i >= n
            p = 0.9 if fail else norm.cdf(A + B * (x - S.FIXED_PAY))
            chose_ai = rnd.random() < p
            att1, att2 = ("1", "0") if fail and rnd.random() < 0.5 else (("0", "1") if fail else ("1", "1"))
            rows.append(dict(participant_id=f"P{pid:05d}", treatment=series,
                             task=rnd.choice(["argumentative_essay", "creative_story"]),
                             offer_ai=f"{x:.2f}", chosen_mode=series if chose_ai else "independent",
                             attention_1_pass=att1, attention_2_pass=att2,
                             age_group=rnd.choice(["18-24", "25-34", "35-44", "45-54", "55+", ""]),
                             gender=rnd.choice(["Female", "Male", "Other", ""])))
    rnd.shuffle(rows)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return rows


def wrong_filter(rows, series, task=None):
    kept = [r for r in rows if r["treatment"] == series]
    return _cells(kept, series, lambda r: float(r["offer_ai"]) - S.FIXED_PAY)


def wrong_sign(rows, series, task=None):
    kept = [r for r in rows if r["attention_1_pass"] == "1" and r["attention_2_pass"] == "1" and r["treatment"] == series]
    return _cells(kept, series, lambda r: S.FIXED_PAY - float(r["offer_ai"]))


def pooled(rows, series, task=None):
    kept = [r for r in rows if r["attention_1_pass"] == "1" and r["attention_2_pass"] == "1"]
    dws, k, n, m = _cells(kept, None, lambda r: float(r["offer_ai"]) - S.FIXED_PAY)
    return dws, k, n, m


def shuffled_offers(rows, series, task=None):
    rnd = random.Random(7)
    offers = [r["offer_ai"] for r in rows]
    rnd.shuffle(offers)
    rows2 = [dict(r, offer_ai=o) for r, o in zip(rows, offers)]
    return probit.cells_from_participants(rows2, series)


def _cells(kept, series, dwf):
    cells = {}
    for r in kept:
        dw = round(dwf(r), 4)
        k, n = cells.get(dw, (0, 0))
        hit = (r["chosen_mode"] != "independent") if series is None else (r["chosen_mode"] == series)
        cells[dw] = (k + hit, n + 1)
    dws = sorted(cells)
    return dws, [cells[d][0] for d in dws], [cells[d][1] for d in dws], len(kept)


def fake_tests(out):
    tmp = os.path.join(out, "made_up")
    os.makedirs(tmp, exist_ok=True)
    A_AI, B_AI, A_HU, B_HU = 0.45, 0.55, 0.15, 1.10  # made-up truths; values a/b = 0.818 and 0.136
    big = os.path.join(tmp, "made_up_large.csv")
    rows = make_fake(big, 20000, 20000, A_AI, B_AI, A_HU, B_HU, 3000, seed=11)
    truth = {"ai_primary": A_AI / B_AI, "human_primary": A_HU / B_HU}
    tol = 0.04
    for series in ("ai_primary", "human_primary"):
        dw, k, n, kept = probit.cells_from_participants(rows, series)
        v = probit.fit_cells(dw, k, n)[2]
        record(f"made-up large file: value recovered, {series} (tolerance {tol})", round(v, 4), round(truth[series], 4),
               abs(v - truth[series]) <= tol)
        for name, f in (("wrong filter (attention failures kept)", wrong_filter), ("wrong sign of dw", wrong_sign),
                        ("treatments pooled", pooled), ("offers merged to the wrong participants", shuffled_offers)):
            dw, k, n, kept = f(rows, series)
            try:
                v = probit.fit_cells(dw, k, n)[2]
            except SystemExit:
                v = float("nan")
            caught = not (abs(v - truth[series]) <= tol)
            record(f"planted error must fail: {name}, {series}", round(v, 4) if v == v else "no fit",
                   round(truth[series], 4), caught)
    # a file at the paper's scale (183 and 196 kept, a few failures) runs end to end through run_all
    small = os.path.join(tmp, "made_up_paper_scale.csv")
    make_fake(small, 196, 183, A_AI, B_AI, A_HU, B_HU, 12, seed=5)
    sys.path.insert(0, os.path.join(ROOT, "code"))
    import run_all
    res = run_all.main(["run_all.py", "unused", tmp, "--participants", small])
    kept = {r["series"]: r["kept"] for r in res}
    record("made-up paper-scale file: rows kept after attention checks (196, 183)",
           f"{kept['ai_primary']}, {kept['human_primary']}", "196, 183",
           kept == {"ai_primary": 196, "human_primary": 183})


# ---------- 3. printed targets, frozen rule
def target_checks(out):
    res = {r["series"]: r for r in csv.DictReader(open(os.path.join(out, "results.tsv")), delimiter="\t")
           if r["source"] == "figure1a"}
    v_ai = float(res["ai_primary"]["value_dollars"])
    v_hu = float(res["human_primary"]["value_dollars"])
    record("step check on drawn summaries, no level: value of content-generation help, dollars (0.85; band [0.845, 0.855))", round(v_ai, 4), 0.85,
           0.845 <= v_ai < 0.855 and abs(v_ai / 0.85 - 1) <= 0.04)
    record("step check on drawn summaries, no level: value of editing help, dollars (0.10; band [0.096, 0.104])", round(v_hu, 4), 0.10,
           0.096 <= v_hu <= 0.104)
    pct = 100 * v_ai / 3
    record("step check on drawn summaries, no level: share of the 3 dollar payment, percent (28.3; band [28.25, 28.35))", round(pct, 2), 28.3,
           28.25 <= pct < 28.35)


if __name__ == "__main__":
    inp, out = sys.argv[1], sys.argv[2]
    target_checks(out)
    step_check(inp, out)
    fake_tests(out)
    with open(os.path.join(out, "checks.txt"), "w") as f:
        f.write("check\tours\ttarget\tresult\n")
        for c in checks:
            f.write("\t".join(map(str, c)) + "\n")
    for c in checks:
        print(c)
