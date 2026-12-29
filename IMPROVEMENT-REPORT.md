# Improvement report: code for the value of ChatGPT writing help, with a refit from Figure 1a

| | |
|---|---|
| Study | The Value, Benefits, and Concerns of Generative AI-Powered Assistance in Writing |
| Authors | Zhuoyan Li, Chen Liang, Jing Peng and Ming Yin, 2024 |
| Version used | arXiv version 1 (2024), the authors' edition of the CHI 2024 paper: https://arxiv.org/abs/2403.12004v1 |
| Census score before | 3 of 7: method described with no materials; no participant data or code are posted and the paper has no availability statement |
| Census score after | 4 of 7: our code from participant records to the value of the AI help, written from the paper and tested on made-up files, since the records are private; mark "our code, never run on the authors' data" |
| Date | 28 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 3.83 dollars at API list prices: 2.27 for the searches, the code and its checks and 1.56 for the second check and this repository |

## 1. Summary
The authors posted no participant data and no code. This repository adds code that goes from participant records, laid out as the paper describes them, to the probit of equation (1) and the value of the AI help; it was tested on made-up files only, so the study moves to level 4. As a step check, the same probit was fitted again on the shares the authors drew in Figure 1a: it gives 0.869 dollars for content-generation help against the printed 0.85, a miss by the census rule, and this check carries no level.

## 2. What the authors published
The paper (arXiv version 1 and the CHI 2024 proceedings). No data, code or availability statement. Places searched on 28 December 2026: GitHub repository search by title and by topic (no result), DataCite (no candidate), the arXiv listing (version 1 only, no links to materials), Zenodo by title (one unrelated record), the last author's home page (a link to the paper only), Semantic Scholar (refused the request). The publisher's page was checked in a browser on 18 December 2026 and lists only a video of the talk. OSF was not reached from the census project's network. Harvard Dataverse was down.

## 3. What was improved
The participant-level path (`code/probit.py`, `--participants`). It reads one row per participant, keeps those who passed both attention checks, takes the wage premium as the offer minus 3 dollars, and fits a probit of "chose the AI-assisted job" on the premium, with an intercept, for each treatment. The value of the AI help is the premium at which the fitted probability is one half, with its sign changed. It never ran on the authors' records. This piece carries the level.

A reader of Figure 1a (`code/digitize.py`). It takes the figure from the paper's PDF, sets the axes from the grid lines, and finds each plotted marker by matching the shape of one clean marker of the same series. It writes the 22 shares (11 offers by 2 treatments) to `out/figure1a_shares.tsv`.

The refit on the figure (`code/probit.py`). The same probit, fitted as a binomial probit on the 22 read shares with equal cell sizes. A model fitted again from the authors' printed or drawn summaries is a last step on their results, so it is reported as a step check and carries no level.

## 4. How it was checked
- Made-up participant files (these carry the level): on a large made-up file the code recovers the value it was built with (0.814 against 0.818 for content generation, 0.154 against 0.136 for editing, both within the 0.04 tolerance). Four planted errors fail as they should: keeping attention-check failures, the wrong sign of the premium, both treatments pooled, offers merged to the wrong participants. A made-up file at the paper's size keeps 196 and 183 participants.
- Step check on the drawn summaries (no level): the probit fitted again on the shares read off Figure 1a gives 0.869 dollars against the printed 0.85 (within 4 percent but it does not round to 0.85: a miss), 0.128 against 0.10 for editing help (a miss), and 28.97 percent of the 3 dollar payment against 28.3 (a miss).
- Step check of the figure reading: the fitted curves against the curves the authors drew in Figure 1a, near both ends of the axis. Differences 0.001 to 0.013 in probability, all within 0.02.
- A run from a clean copy gives the same files.
- A second check by a new agent, who wrote a separate probit from the paper before reading this code: on both made-up files it gives the same values (1.0163 and 0.2563 at the paper's size; 0.8144 and 0.1540 on the large file) and the same 0.869 on the read shares. Four errors planted in the code itself were caught: a filter on the first attention check only, a leftover filter on one writing task, dropping participants with a blank age or gender, and a fixed payment of 2.75 dollars in place of 3. The second and third leave the value within tolerance, because the made-up files draw the task and the blanks at random; only the count of 196 and 183 participants catches them.
- The level is 4. A reading that counts the refit on Figure 1a as the chain to the main number would give level 5 (it runs and misses); the census rule for a model fitted again from printed or drawn summaries gives 4.

## 5. What it does not do
It does not use the authors' records, which are private. In the refit on the figure, the cell sizes are not printed, so equal sizes are assumed; the authors fitted on individual records, which weights each offer by its real number of participants. That is a likely reason for the miss of the step check; error in reading the markers is another. The hourly-wage numbers (1.71 dollars an hour), the regressions on perceptions and performance, and Figures 1b and 1c are not rebuilt. The participant-level path never ran on real data.

## 6. Choices the paper does not state
- Equation (1) prints no intercept; one is used, because the half-probability threshold needs it.
- Cell sizes: equal (196/11 and 183/11).
- The AI-primary marker at a premium of 1.5 dollars is hidden under a human-primary marker at a share of 1.0; it is set to 1.0. Dropping that cell gives 0.935 dollars (a diagnostic).
Details: `out/choices.tsv`.

## 7. How to get the data
The only input is the paper itself, arXiv 2403.12004 version 1 (https://arxiv.org/pdf/2403.12004v1), checked against the hash in `inputs/SOURCES.tsv`. The participants' records are held by the authors and are not public.

## 8. How to run it
Python 3.11 or later with numpy, scipy and PyMuPDF. From the folder `improved/`, with the paper's PDF (arXiv 2403.12004 version 1) saved as `inputs/li2024_arxiv_v1.pdf` beside `inputs/SOURCES.tsv`:
`python3 code/run_all.py inputs out`
`python3 test/test_all.py inputs out`
`python3 test/diagnostics.py out`
With participant records laid out as in `test/test_all.py` (one row per participant: participant_id, treatment, task, offer_ai, chosen_mode, attention_1_pass, attention_2_pass): `python3 code/run_all.py inputs <out folder> --participants <file.csv>`.

## 9. Files
All in `improved/`.
- `code/`: settings with every open choice, the figure reader, the probit (participant level and on the read shares), the runner.
- `test/`: the made-up participant files (written by the test, not kept) and their planted errors, the step checks against the printed numbers and the drawn curves, the diagnostic.
- `inputs/`: `SOURCES.tsv`, the address and hash of the paper. The paper itself is not included.
- `out/`: results, the read shares, checks, choices, diagnostics.
