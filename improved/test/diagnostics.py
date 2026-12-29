"""Diagnostics of the miss (marked as such; they do not change the level). python3 -I test/diagnostics.py <out folder>
A. The frozen switch: drop the hidden AI-primary cell at dw = +1.5.
(A second diagnostic, cell sizes guessed from the smallest fraction that fits each read share, was tried and removed:
its sizes summed to 123 and 124, not 196 and 183, so it says nothing about the authors' cells.)"""
import csv, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "code"))
import probit
out = sys.argv[1]
rows = list(csv.DictReader(open(os.path.join(out, "figure1a_shares.tsv")), delimiter="\t"))
lines = []
for series in ("ai_primary", "human_primary"):
    rs = [r for r in rows if r["series"] == series]
    keep = [r for r in rs if r["hidden"] == "0"]
    dw = [float(r["dw"]) for r in keep]; sh = [float(r["share"]) for r in keep]
    v = probit.fit_cells(dw, [s * 10 for s in sh], [10] * len(sh))[2]
    lines.append(f"A\t{series}\tdrop hidden cells ({len(rs) - len(keep)})\t{v:.4f}")
open(os.path.join(out, "diagnostics.tsv"), "w").write("diagnostic\tseries\tvariant\tvalue_dollars\n" + "\n".join(lines) + "\n")
print("\n".join(lines))
