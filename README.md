# Improvement of "The Value, Benefits, and Concerns of Generative AI-Powered Assistance in Writing" (Li, Liang, Peng and Yin)

arXiv 2403.12004, version 1, 2024 (the authors' edition of the CHI 2024 paper).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that goes from participant records to the probit of equation (1) and the value participants place on ChatGPT help,
tested on made-up files; and, as a step check, the same probit fitted again on the shares read off Figure 1a. Everything is in `improved/`. It
holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://arxiv.org/pdf/2403.12004v1. The authors published no code and no data for it. Section 2 of the report lists the places
  searched.
- **Participant records** (choices of the 379 participants who passed the attention checks): held by the authors, not public.

## Running

Python 3 with numpy, scipy and PyMuPDF. From `improved/`, with the paper saved as `inputs/li2024_arxiv_v1.pdf`:

    python3 code/run_all.py inputs out      # reads Figure 1a and fits the probit on the read shares
    python3 test/test_all.py inputs out     # made-up participant files, planted errors, step checks

With participant records: `python3 code/run_all.py inputs <out folder> --participants <file.csv>`. Details in `improved/README.md`.
