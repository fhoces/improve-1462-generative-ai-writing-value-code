"""Run the whole rebuild: python3 code/run_all.py <inputs folder> [<out folder>] [--participants <file.csv>]

Without --participants: reads Figure 1a of the paper (arXiv 2403.12004 v1) and fits equation (1) on the plotted cell shares.
With --participants: fits equation (1) on a participant-level file laid out as the paper describes (never run on the authors' data).
"""
import csv
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import settings as S  # noqa: E402
import digitize  # noqa: E402
import probit  # noqa: E402


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check_inputs(inp):
    src = os.path.join(inp, "SOURCES.tsv")
    if not os.path.exists(src):
        sys.exit(f"STOP: {src} is missing")
    with open(src) as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for r in rows:
        p = os.path.join(inp, r["file"])
        if not os.path.exists(p):
            sys.exit(f"STOP: input missing: {r['file']} (get it from {r['public_address']})")
        if sha256(p) != r["sha256"]:
            sys.exit(f"STOP: {r['file']} differs from the release listed in SOURCES.tsv")
    return os.path.join(inp, rows[0]["file"])


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    inp = argv[1]
    out = argv[2] if len(argv) > 2 and not argv[2].startswith("--") else os.path.join(os.path.dirname(HERE), "out")
    os.makedirs(out, exist_ok=True)
    results = []
    if "--participants" in argv:
        path = argv[argv.index("--participants") + 1]
        rows = probit.read_participants(path)
        for series in ("ai_primary", "human_primary"):
            dw, k, n, kept = probit.cells_from_participants(rows, series)
            a, b, value = probit.fit_cells(dw, k, n)
            results.append(dict(source="participants", series=series, a=a, b=b, value=value, kept=kept))
    else:
        pdf = check_inputs(inp)
        rows, _, _ = digitize.read_shares(pdf)
        with open(os.path.join(out, "figure1a_shares.tsv"), "w") as f:
            f.write("series\tdw\tshare\tmatch_score\thidden\n")
            for r in rows:
                f.write(f"{r['series']}\t{r['dw']:.2f}\t{r['share']:.4f}\t{r['score']:.3f}\t{int(r['hidden'])}\n")
        for series in ("ai_primary", "human_primary"):
            dw, k, n = probit.cells_from_shares(rows, series)
            a, b, value = probit.fit_cells(dw, k, n)
            results.append(dict(source="figure1a", series=series, a=a, b=b, value=value, kept=len(dw)))
    with open(os.path.join(out, "results.tsv"), "w") as f:
        f.write("source\tseries\tintercept_a\tslope_b\tvalue_dollars\tshare_of_3_dollars_pct\tcells_or_rows\n")
        for r in results:
            f.write(f"{r['source']}\t{r['series']}\t{r['a']:.5f}\t{r['b']:.5f}\t{r['value']:.4f}\t"
                    f"{100 * r['value'] / S.FIXED_PAY:.2f}\t{r['kept']}\n")
    for r in results:
        print(f"{r['source']} {r['series']}: value {r['value']:.4f} dollars ({100 * r['value'] / S.FIXED_PAY:.2f} percent of 3)")
    return results


if __name__ == "__main__":
    main(sys.argv)
