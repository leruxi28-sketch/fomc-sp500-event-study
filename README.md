# What does the S&P 500 actually do around Fed decisions?

An event study. Ten years of SPY daily data, 79 FOMC decisions, and three pieces of market folklore put to the test.

## What I found

Decision days move a bit more than ordinary days — mean absolute return 0.82% vs 0.74% — but the gap is small (Cohen's d = 0.09), its confidence interval includes zero, and two different tests both say it isn't significant (Welch p = 0.43, Mann-Whitney p = 0.80). SPY actually went *up* less often on decision days than on normal ones: 46.8% vs 55.3%.

Hikes, cuts and holds are indistinguishable on the day (Kruskal-Wallis p = 0.53), and the same holds for abnormal returns, computed against each event's own estimation window. The "sell off before the meeting, rally after" story isn't there either: +0.24% on average in the three days before, −0.14% in the three days after, paired p = 0.22.

The one thing I haven't fully buried: after a hike, the next day averaged −0.61%, with only 7 of 19 positive. A permutation test likes it (p = 0.025); the t-test (p = 0.096) and a bootstrap confidence interval that just touches zero don't. Correct for the fact that I went looking for it and the case collapses. It stays in the report as a labelled hypothesis, not a result. Full reasoning in `REPORT.md`.

## Data

- **SPY daily bars** (Yahoo Finance, adjusted close): Dec 8, 2016 – Dec 8, 2026, 2,513 rows.
- **FOMC decision dates** (Federal Reserve meeting calendar, verified one by one): 80 meetings, Feb 2017 – Oct 2026. Labels — 19 hikes, 11 cuts, 50 holds — from the target-range change in each meeting's statement.
- **Main sample: 79 events.** The emergency cut of Sunday, Mar 15, 2020 has no trading day to land on; it appears in the sensitivity checks instead of quietly bending the averages.

## Run it

```bash
python analysis/fomc_event_study.py
```

Writes every number to `analysis/results.json` and five figures to `figures/`. Everything quoted in the report comes out of that one run.

## Files

| File | Contents |
|---|---|
| `REPORT.md` | The full write-up (English) |
| `REPORT_CN.md` / `README_CN.md` | The earlier Chinese version, kept for reference |
| `data/` | Raw prices, decision dates, and the per-event table the script builds |
| `analysis/fomc_event_study.py` | All of the analysis |
| `figures/` | fig1 volatility distribution · fig2 decision groups · fig3 event-window path · fig4 biggest days · fig5 cumulative abnormal returns |

## Next

The FOMC announces again on Dec 10, 2026 (~3:00 a.m. Beijing time). That's sample number 81, and the first genuinely out-of-sample event for this study — I'll add it the same morning and update the numbers.

## Limitations, briefly

Small groups (10 cuts, 19 hikes), one instrument, daily bars around a 2:00 p.m. ET announcement, no control for other news, and no measure of how much of each decision was already priced in. The report's limitations and "notes and dead ends" sections have the longer version.

*For research and study only — not investment advice.*
