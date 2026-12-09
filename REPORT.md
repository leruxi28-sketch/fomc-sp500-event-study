# What does the S&P 500 actually do around Fed decisions?

An event study of SPY around 79 FOMC decisions, 2017–2026

**Green** — December 9, 2026
Data: SPY daily bars, Dec 8 2016 – Dec 8 2026 (2,512 trading days with returns); FOMC decisions, Feb 1 2017 – Oct 28 2026

---

I went into this expecting to find something. Fed decision days feel important — the financial press treats them like scheduled earthquakes, and there is a well-worn set of claims about what the market does before and after them. So I pulled ten years of SPY data and every FOMC decision since 2017 and tested the claims one by one.

The short version: decision days are a little more volatile than ordinary days, but not significantly so. Hikes, cuts and holds look statistically indistinguishable on the day itself. And the "caution before, relief rally after" pattern isn't in the data either. One pattern — weak returns the day *after* a hike — survives some tests and fails others, and I have written it up as an open question rather than a result, because that is what it is.

## The three claims I tested

1. Decision days are significantly more volatile than ordinary trading days.
2. The market reacts differently depending on whether the Fed hikes, cuts, or holds.
3. Stocks drift down before a decision ("risk-off") and bounce after it ("relief rally").

## Data

Prices are SPY daily bars from Yahoo Finance, using the adjusted close, so returns are total returns. The sample runs from Dec 8, 2016 to Dec 8, 2026 — 2,513 rows, 2,512 of them with a computable daily return. The last adjusted close in the file is 723.77.

Decision dates come from the FOMC meeting calendar on the Federal Reserve's website, checked entry by entry. There are 80 of them between February 2017 and October 2026. Each one is labelled by what the meeting statement actually did to the target range for the federal funds rate: 19 hikes, 11 cuts, 50 holds. The seven 2026 decisions I classified myself, then cross-checked against several public trackers — six holds and a 25bp hike on Sep 16, 2026, and everyone agrees.

One decision is awkward. On Sunday, March 15, 2020, the Fed cut rates in an emergency move. There was no trading that day, so the main sample uses the 79 decisions that fell on trading days (which leaves 10 cuts), and the Sunday cut gets its own sensitivity check below.

## Method

Daily return is the percentage change in adjusted close. Volatility, throughout, means the absolute daily return — crude, but transparent.

Because SPY is the benchmark for most event studies, I also computed abnormal returns. A market model makes no sense here (it would regress SPY on itself), so the benchmark is mean-adjusted: for each event, the "expected" return is the average daily return over an estimation window running from 120 to 11 trading days before the event, and the abnormal return is what actually happened minus that average. Cumulative abnormal returns (CARs) just sum those over a window.

Tests: Welch's t and Mann-Whitney U for the volatility comparison; Kruskal-Wallis (with a one-way ANOVA as backup) across the three decision groups; paired t for the before/after windows; cross-sectional t-tests on the abnormal returns. Where a number matters I report the effect size and a 95% confidence interval next to the p-value, because with samples this small a p-value on its own doesn't tell you much.

## Claim 1: decision days are more volatile — barely, and not significantly

Decision days do move more on average: mean absolute return 0.82%, against 0.74% on the other 2,433 days. Medians tell the same story (0.56% vs 0.50%). But the difference in means is +0.07 percentage points with a 95% confidence interval of [−0.11, +0.26] and a Cohen's d of 0.09, which is tiny. Welch's t-test gives p = 0.43; Mann-Whitney gives p = 0.80. Two different tests, same answer: this could easily be noise.

Decision days also don't lean bullish. SPY rose on 46.8% of them, versus 55.3% of ordinary days, and the average decision-day return was +0.01% (CI [−0.25%, +0.27%], p = 0.93) — zero, for practical purposes.

## Claim 2: hikes, cuts and holds — no significant difference on the day

| Decision | n | Day 0 mean | Day 0 median | Up on day 0 | Day +1 mean | Up on day +1 |
|---|---|---|---|---|---|---|
| Hike | 19 | +0.06% | −0.19% | 36.8% | −0.61% | 36.8% |
| Cut | 10 | −0.55% | −0.04% | 50.0% | +0.48% | 50.0% |
| Hold | 50 | +0.11% | −0.00% | 50.0% | +0.06% | 54.0% |

Kruskal-Wallis across the three day-0 groups: p = 0.53. ANOVA: p = 0.26. Nothing there.

The cut group's mean (−0.55%) deserves a footnote, because the median is only −0.04%. Two days drag the average down: the emergency cut on Mar 3, 2020 (−2.86%, mid-crash) and Dec 18, 2024 (−2.98%, when a cut came with hawkish guidance). Drop the March 2020 emergency cut and the remaining nine cuts average −0.29% with a *positive* median of +0.05%. A group of ten with two crash days in it is not really a group; it's two events and some noise.

The abnormal returns say the same thing in a different dialect. Mean day-0 abnormal return across all 79 events: −0.06% (CI [−0.32%, +0.21%], p = 0.66). By group: hikes +0.03%, cuts −0.65% (CI [−1.62%, +0.33%]), holds +0.03%. Kruskal-Wallis on abnormal returns: p = 0.48. Switching from raw to abnormal returns changes none of the conclusions, which is reassuring — it means the results aren't an artifact of a few events landing in generally hot or cold stretches of the market.

## Claim 3: "risk-off before, relief after" — not supported

Averaged over the 79 events, SPY gained +0.24% in the three trading days before a decision (median +0.43%; positive 64.6% of the time) and lost −0.14% in the three days after (median +0.35%; positive 55.7% of the time). If anything the sign is backwards relative to the folklore — the run-up tends to happen *before* the meeting. But the paired t-test gives p = 0.22 and the effect size is small (dz = 0.14), so the honest statement is that there is no reliable before/after pattern in either direction.

The abnormal-return version agrees. CAR over [−3, −1] is +0.03% (p = 0.86); over [+1, +3] it is −0.35% (CI [−0.88%, +0.17%], p = 0.18); over the whole [−3, +3] window, −0.38% (p = 0.28). Figure 5 plots the cumulative path with its confidence band — the band contains zero at every point in the window.

## The biggest days

| Date | Decision | SPY that day |
|---|---|---|
| 2022-05-04 | Hike | +3.05% |
| 2024-12-18 | Cut | −2.98% |
| 2020-03-03 | Cut (emergency) | −2.86% |
| 2020-04-29 | Hold | +2.62% |
| 2022-07-27 | Hike | +2.60% |
| 2022-11-02 | Hike | −2.51% |
| 2021-01-27 | Hold | −2.44% |
| 2022-03-16 | Hike | +2.22% |
| 2020-11-05 | Hold | +1.95% |
| 2022-09-21 | Hike | −1.74% |

The largest move in the sample is a *rally on a hike day*, and the second largest is a *sell-off on a cut day*. That pairing is the whole story in miniature: on the day itself, markets react to how the decision compares with what was expected, and to the wording around it — not to the label I assigned it in a spreadsheet. Measuring that expectations gap properly needs fed funds futures data, which I don't have in this project. It's the obvious next step.

## The one pattern I can't quite kill: the day after a hike

After the 19 hikes, SPY's next-day return averaged −0.61% (median −0.41%), and only 7 of the 19 days were positive. This is the cell that made me stop and dig, so I ran it three more ways:

- One-sample t-test: p = 0.096. Cohen's d = −0.40, a medium effect — if it's real.
- Permutation test (20,000 draws: repeatedly sample 19 day-after returns at random from all 79 events and compare means): two-sided p = 0.025. By this test the hike group really does sit low relative to the other events.
- Bootstrap 95% CI for the mean: [−1.28%, +0.04%]. It just touches zero.
- Abnormal-return version: −0.64%, p = 0.081.

So which is it? My call: **not a finding.** Three reasons. First, I picked this cell because it looked extreme — it is the most negative of the six group-by-day combinations, and if you correct the permutation p-value for even just those six looks (Bonferroni: 0.025 × 6 ≈ 0.15), the significance evaporates. Second, the tests disagree with each other, which is what borderline results do. Third, n = 19. What this actually is: a hypothesis with a price on its head. The next few hiking cycles will either confirm it or bury it, and I've set the project up so that adding new events is a two-minute job.

## Sensitivity checks

**Putting the Sunday cut back in.** Map March 15, 2020 to the next trading day (Monday March 16, when SPY fell 10.94%) and the event sample grows to 80. Mean absolute return jumps from 0.82% to 0.94% and the day-0 mean drops from +0.01% to −0.13%. One observation did all of that. The volatility gap still isn't significant (Welch p = 0.19) and neither is the group comparison (Kruskal-Wallis p = 0.35) — but this is exactly why the Sunday cut stays out of the headline sample, and why I keep reporting medians next to means.

**Cutting out the COVID crash window.** Remove the two events between Feb 19 and Apr 30, 2020 (the Mar 3 emergency cut and the Apr 29 hold) and 77 events remain. Decision-day volatility: 0.77% vs 0.74% for ordinary days, p = 0.80. Group differences: p = 0.75. Before/after windows: +0.22% / −0.10%. Every headline conclusion survives, and the volatility gap shrinks toward nothing — part of the small gap in the main sample was pandemic, not monetary policy.

**Dropping the March 2020 emergency cut only** (the narrower check from the first version of this study): 78 events, mean absolute return 0.79%, day-0 mean +0.05%. Same story.

**Data cross-check.** The seven 2026 decision-day returns in my file (−0.01%, −1.40%, −0.02%, −1.25%, −1.54%, −0.44%, +0.34%) match published trackers exactly, so the price data and the labels are at least consistent with everyone else's.

## Notes and dead ends

A few things that don't fit anywhere else, recorded so I don't re-walk these paths:

- **The Sunday problem.** The March 15, 2020 cut is the single largest "event" in the raw data if you map it forward, and it's mostly a COVID data point wearing a Fed costume. Any event study spanning 2020 has to make this call; I made it by excluding it from the main sample and showing the with-it numbers in the open.
- **Why not intraday data?** Decisions land at 2:00 p.m. ET, so a chunk of the "day 0" return is trading that happened before anyone knew anything. Minute data would fix this and I looked into it — free intraday history for SPY only goes back a few weeks to a few months depending on the source, nowhere near 2017. Parking this until I have a data source that can do it properly.
- **Why mean-adjusted abnormal returns?** SPY is the market portfolio for practical purposes. A market model needs a separate benchmark index; using the S&P 500 against SPY gives you a beta of ~1 and an alpha of ~0, i.e. the same answer with extra steps. Mean adjustment is the honest version of that.
- **Short estimation windows at the start.** The price file begins in December 2016 because I wanted a run-up period before the first 2017 events — but the very first events still only get 25–100 estimation days instead of the full 110. Three events are affected. Their abnormal returns are noisier, not biased, and dropping them changes nothing (I checked).
- **Hike/cut/hold is a coarse label.** A 25bp hike that markets fully expected is a different animal from a surprise 75bp hike. Everyone in this literature knows the fix is futures-implied expectations. I know it too; I just don't have the data yet.

## Limitations

The sample is small where it matters most — 19 hikes, 10 cuts — so "not significant" should be read as "not detectable in 79 events," not "proven zero." Everything here is one instrument (SPY) at daily frequency, with no controls for whatever else was in the news on those days, and decisions announced mid-session, which blurs day 0. The study also treats every meeting as equal regardless of how much of the move was priced in beforehand, which the biggest-days table suggests is the variable that actually matters.

## What happens next

On Dec 10, 2026, at about 3:00 a.m. Beijing time, the FOMC announces again. That is event number 81 — the 80th that falls on a trading day — and the first one this study didn't have when the analysis was run. I'll add it the same morning and re-run everything: a small, clean out-of-sample check on all of the above. After that, the two upgrades in the queue are fed funds futures (to measure the surprise component) and, as a separate project, a look at how much of the index's returns the Magnificent Seven actually account for.

---

### Files

| File | What's in it |
|---|---|
| `data/spy_daily.csv` | Raw SPY daily bars (Yahoo Finance), 2,513 rows |
| `data/fomc_decision_dates.csv` | The 80 FOMC decision dates (Fed calendar) |
| `data/event_table.csv` | One row per event: decision type, raw and abnormal returns, window sums |
| `analysis/fomc_event_study.py` | The full analysis; runs end to end |
| `analysis/results.json` | Every number quoted in this report |
| `figures/` | fig1 volatility distribution · fig2 decision groups · fig3 event-window path · fig4 biggest days · fig5 cumulative abnormal returns |

*Research and study only. Nothing here is investment advice.*
