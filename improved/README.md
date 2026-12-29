# The value of ChatGPT writing help (Li, Liang, Peng and Yin, 2024): code written from the paper

The report: [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

The authors published no code and no data. This folder holds code written from Sections 3.2 to 3.4 of the paper.

## What each file does

- `code/settings.py`: every open choice, with its place in the paper.
- `code/probit.py`: equation (1), Pr(choose the AI-assisted job) = Phi(a + b dw) with dw = offer minus 3 dollars; the value of the AI help is
  a/b. Reads a participant file (keeps those who passed both attention checks, one fit per treatment) or the read shares of Figure 1a.
- `code/digitize.py`: reads the 22 plotted shares of Figure 1a from the paper's PDF.
- `code/run_all.py`: runs the figure path, or the participant path with `--participants <file.csv>`. Writes `out/results.tsv`.
- `test/test_all.py`: makes participant files (made up, never the authors' data), checks that the code recovers known values and that planted
  errors fail, and compares the figure path with the printed numbers and the drawn curves. Writes `out/checks.txt`.
- `test/diagnostics.py`: the figure path without the hidden marker at a premium of 1.5 dollars.

## Running

From this folder, with the paper saved as `inputs/li2024_arxiv_v1.pdf`:

    python3 code/run_all.py inputs out
    python3 test/test_all.py inputs out
    python3 test/diagnostics.py out
