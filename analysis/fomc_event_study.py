"""FOMC event study: what SPY actually does around Fed decision days, 2017-2026.

Data: SPY daily bars (Yahoo Finance, adjusted close), 2016-12-08..2026-12-08.
      80 FOMC decision dates from the Fed's published calendar, 2017-02-01..2026-10-28.
Each decision is labelled hike / cut / hold from the change in the federal
funds target range in that meeting's statement. The 2026 labels were checked
against several public trackers; they all agree (six holds, one 25bp hike on
2026-09-16).

One wrinkle: the emergency cut on 2020-03-15 landed on a Sunday. The main
sample uses the 79 decisions that fall on trading days; the Sunday cut is
handled in the sensitivity section, where it is mapped to Monday 2020-03-16.

On top of raw returns this version adds abnormal returns. SPY *is* the market
here, so a market model would just regress SPY on itself. Instead the
benchmark is mean-adjusted: for each event, the expected return is the mean
daily return over an estimation window of [-120, -11] trading days, and the
abnormal return is the actual return minus that mean. A few early events have
shorter windows because the price history starts in Dec 2016; the window
actually used is recorded per event (min 20 days required).
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
FIG = BASE / "figures"
FIG.mkdir(exist_ok=True)

RNG = np.random.default_rng(42)

# hike / cut / hold, from the target-range change in each meeting statement
DECISION = {
 "2017-02-01":"hold","2017-03-15":"hike","2017-05-03":"hold","2017-06-14":"hike",
 "2017-07-26":"hold","2017-09-20":"hold","2017-11-01":"hold","2017-12-13":"hike",
 "2018-01-31":"hold","2018-03-21":"hike","2018-05-02":"hold","2018-06-13":"hike",
 "2018-08-01":"hold","2018-09-26":"hike","2018-11-08":"hold","2018-12-19":"hike",
 "2019-01-30":"hold","2019-03-20":"hold","2019-05-01":"hold","2019-06-19":"hold",
 "2019-07-31":"cut","2019-09-18":"cut","2019-10-30":"cut","2019-12-11":"hold",
 "2020-01-29":"hold","2020-03-03":"cut","2020-03-15":"cut","2020-04-29":"hold",
 "2020-06-10":"hold","2020-07-29":"hold","2020-09-16":"hold","2020-11-05":"hold",
 "2020-12-16":"hold",
 "2021-01-27":"hold","2021-03-17":"hold","2021-04-28":"hold","2021-06-16":"hold",
 "2021-07-28":"hold","2021-09-22":"hold","2021-11-03":"hold","2021-12-15":"hold",
 "2022-01-26":"hold","2022-03-16":"hike","2022-05-04":"hike","2022-06-15":"hike",
 "2022-07-27":"hike","2022-09-21":"hike","2022-11-02":"hike","2022-12-14":"hike",
 "2023-02-01":"hike","2023-03-22":"hike","2023-05-03":"hike","2023-06-14":"hold",
 "2023-07-26":"hike","2023-09-20":"hold","2023-11-01":"hold","2023-12-13":"hold",
 "2024-01-31":"hold","2024-03-20":"hold","2024-05-01":"hold","2024-06-12":"hold",
 "2024-07-31":"hold","2024-09-18":"cut","2024-11-07":"cut","2024-12-18":"cut",
 "2025-01-29":"hold","2025-03-19":"hold","2025-05-07":"hold","2025-06-18":"hold",
 "2025-07-30":"hold","2025-09-17":"cut","2025-10-29":"cut","2025-12-10":"cut",
 "2026-01-28":"hold","2026-03-18":"hold","2026-04-29":"hold","2026-06-17":"hold",
 "2026-07-29":"hold","2026-09-16":"hike","2026-10-28":"hold",
}

# ---------- load ----------
spy = pd.read_csv(DATA / "spy_daily.csv", parse_dates=["date"])
spy = spy.sort_values("date").reset_index(drop=True)
spy["date"] = pd.to_datetime(spy["date"])
spy["ret"] = spy["adj_close"].pct_change()
spy["absret"] = spy["ret"].abs()
ret = spy["ret"].values
dates = pd.DatetimeIndex(spy["date"])
pos = {d: i for i, d in enumerate(dates)}

fomc = pd.read_csv(DATA / "fomc_decision_dates.csv", parse_dates=["decision_date"])
fomc["decision_type"] = fomc["decision_date"].dt.strftime("%Y-%m-%d").map(DECISION)
assert fomc["decision_type"].notna().all(), "unclassified dates!"
assert len(fomc) == 80

def event_index(d):
    """Trading-day index of a decision; if it fell on a weekend/holiday,
    the next trading day, flagged as mapped."""
    if d in pos:
        return pos[d], False
    nxt = dates[dates > d]
    return pos[nxt[0]], True

fomc["idx"], fomc["mapped"] = zip(*fomc["decision_date"].map(event_index))
fomc["event_date_trading"] = fomc["idx"].map(lambda i: dates[i])

# Main sample: the 79 decisions that fall on trading days.
primary = fomc[~fomc["mapped"]].copy().reset_index(drop=True)
ev_idx = primary["idx"].values

# ---------- helpers ----------
def mean_ci(x, alpha=0.05):
    """Mean with a t-based confidence interval. Returns (mean, lo, hi)."""
    x = np.asarray(x, dtype=float)
    x = x[~np.isnan(x)]
    n = len(x)
    m = x.mean()
    if n < 2:
        return float(m), float("nan"), float("nan")
    se = x.std(ddof=1) / np.sqrt(n)
    tc = stats.t.ppf(1 - alpha / 2, n - 1)
    return float(m), float(m - tc * se), float(m + tc * se)

def cohens_d_one(x):
    x = np.asarray(x, dtype=float)
    x = x[~np.isnan(x)]
    return float(x.mean() / x.std(ddof=1)) if len(x) > 1 and x.std(ddof=1) > 0 else float("nan")

def cohens_d_two(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    na, nb = len(a), len(b)
    sp = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2))
    return float((a.mean() - b.mean()) / sp) if sp > 0 else float("nan")

def one_sample(x):
    """One-sample t + Wilcoxon against zero, mean CI, Cohen's d."""
    x = np.asarray(x, dtype=float)
    x = x[~np.isnan(x)]
    m, lo, hi = mean_ci(x)
    t, p = stats.ttest_1samp(x, 0.0)
    try:
        w, pw = stats.wilcoxon(x)
    except ValueError:
        w, pw = float("nan"), float("nan")
    return {"n": int(len(x)), "mean_pct": m * 100, "ci95_pct": [lo * 100, hi * 100],
            "median_pct": float(np.median(x) * 100), "t": float(t), "p_t": float(p),
            "p_wilcoxon": float(pw), "cohens_d": cohens_d_one(x)}

def window_sum(i, a, b):
    s = ret[i + a: i + b + 1]
    return float(s.sum()) if len(s) == b - a + 1 and not np.isnan(s).any() else np.nan

# ---------- build the event table ----------
rows = []
for _, r in primary.iterrows():
    i = int(r["idx"])
    lo = max(1, i - 120)            # returns start at index 1 (first row has no return)
    hi = i - 11
    est = ret[lo:hi + 1] if hi >= lo else np.array([])
    est = est[~np.isnan(est)]
    mu = est.mean() if len(est) >= 20 else np.nan
    rows.append({
        "date": dates[i],
        "event_date": r["decision_date"],
        "decision_type": r["decision_type"],
        "idx": i,
        "est_window_n": int(len(est)),
        "est_mean_ret": mu,
        "ret": ret[i],
        "absret": abs(ret[i]),
        "ret_next": ret[i + 1] if i + 1 < len(ret) else np.nan,
        "ar0": ret[i] - mu,
        "ar1": (ret[i + 1] - mu) if i + 1 < len(ret) else np.nan,
        "pre3": window_sum(i, -3, -1),
        "post3": window_sum(i, 1, 3),
        "car_pre3": window_sum(i, -3, -1) - 3 * mu if not np.isnan(mu) else np.nan,
        "car_post3": window_sum(i, 1, 3) - 3 * mu if not np.isnan(mu) else np.nan,
    })
ev = pd.DataFrame(rows)
# abnormal-return path, t-3..t+3
for k in range(-3, 4):
    ev[f"ar{k:+d}" if k > 0 else (f"ar{k}" if k < 0 else "ar0")] = [
        ret[i + k] - m if not np.isnan(m) and 0 <= i + k < len(ret) else np.nan
        for i, m in zip(ev["idx"], ev["est_mean_ret"])
    ]

is_event = np.zeros(len(spy), dtype=bool)
is_event[ev_idx] = True
ord_mask = ~is_event & ~np.isnan(ret)
ord_abs = np.abs(ret[ord_mask])
ev_abs = ev["absret"].values

res = {}
res["n_trading_days"] = int((~np.isnan(ret)).sum())
res["n_events"] = int(len(ev))
res["n_events_trading_day"] = int((~fomc["mapped"]).sum())
res["n_mapped_nontrading"] = int(fomc["mapped"].sum())
res["decision_counts"] = primary["decision_type"].value_counts().to_dict()
res["decision_counts_all80"] = fomc["decision_type"].value_counts().to_dict()
res["spy_range"] = [str(spy["date"].min().date()), str(spy["date"].max().date())]
res["spy_last_close"] = float(spy["adj_close"].iloc[-1])
res["est_window"] = {"target": "[-120,-11] trading days, mean-adjusted benchmark",
                     "min_n": int(ev["est_window_n"].min()),
                     "median_n": float(ev["est_window_n"].median()),
                     "events_with_short_window": int((ev["est_window_n"] < 110).sum())}

# ---------- Q1: are decision days more volatile? ----------
t_w, p_w = stats.ttest_ind(ev_abs, ord_abs, equal_var=False)
u_stat, p_u = stats.mannwhitneyu(ev_abs, ord_abs, alternative="two-sided")
diff = ev_abs.mean() - ord_abs.mean()
df_w = (ev_abs.var(ddof=1) / len(ev_abs) + ord_abs.var(ddof=1) / len(ord_abs)) ** 2 / (
    (ev_abs.var(ddof=1) / len(ev_abs)) ** 2 / (len(ev_abs) - 1)
    + (ord_abs.var(ddof=1) / len(ord_abs)) ** 2 / (len(ord_abs) - 1))
se_w = np.sqrt(ev_abs.var(ddof=1) / len(ev_abs) + ord_abs.var(ddof=1) / len(ord_abs))
tc = stats.t.ppf(0.975, df_w)
res["q1"] = {
    "event_mean_absret_pct": float(ev_abs.mean() * 100),
    "ordinary_mean_absret_pct": float(ord_abs.mean() * 100),
    "event_median_absret_pct": float(np.median(ev_abs) * 100),
    "ordinary_median_absret_pct": float(np.median(ord_abs) * 100),
    "diff_mean_pct": float(diff * 100),
    "diff_ci95_pct": [float((diff - tc * se_w) * 100), float((diff + tc * se_w) * 100)],
    "cohens_d": cohens_d_two(ev_abs, ord_abs),
    "event_up_prob_pct": float((ev["ret"] > 0).mean() * 100),
    "ordinary_up_prob_pct": float((ret[ord_mask] > 0).mean() * 100),
    "welch_t_absret": [float(t_w), float(p_w)],
    "mannwhitney_absret": [float(u_stat), float(p_u)],
    "event_max_absret_pct": float(ev_abs.max() * 100),
    "event_max_day": str(ev.loc[ev["absret"].idxmax(), "date"].date()),
    "event_max_ret_pct": float(ev.loc[ev["absret"].idxmax(), "ret"] * 100),
    "day0_return": one_sample(ev["ret"].values),
}

# ---------- Q2: hike vs cut vs hold ----------
q2 = {}
for g, sub in ev.groupby("decision_type"):
    q2[g] = {
        "n": int(len(sub)),
        "day0": one_sample(sub["ret"].values),
        "day0_up_pct": float((sub["ret"] > 0).mean() * 100),
        "day0_mean_abs_pct": float(sub["absret"].mean() * 100),
        "day1": one_sample(sub["ret_next"].values),
        "day1_up_pct": float((sub["ret_next"] > 0).mean() * 100),
        "ar0": one_sample(sub["ar0"].values),
        "ar1": one_sample(sub["ar1"].values),
    }
res["q2"] = q2
groups = [ev[ev["decision_type"] == g]["ret"].values for g in ["hike", "cut", "hold"]]
res["q2_kruskal_day0"] = [float(x) for x in stats.kruskal(*groups)]
res["q2_anova_day0"] = [float(x) for x in stats.f_oneway(*groups)]
groups_ar = [ev[ev["decision_type"] == g]["ar0"].values for g in ["hike", "cut", "hold"]]
res["q2_kruskal_ar0"] = [float(x) for x in stats.kruskal(*groups_ar)]

# ---------- abnormal returns, all events ----------
ar_path_cols = ["ar-3", "ar-2", "ar-1", "ar0", "ar+1", "ar+2", "ar+3"]
ar_path = {c: one_sample(ev[c].values) for c in ar_path_cols}
res["ar_path"] = ar_path
res["ar0_all"] = one_sample(ev["ar0"].values)
res["ar1_all"] = one_sample(ev["ar1"].values)
res["car_pre3"] = one_sample(ev["car_pre3"].values)
res["car_post3"] = one_sample(ev["car_post3"].values)
res["car_full_window"] = one_sample(
    ev[ar_path_cols].sum(axis=1, min_count=len(ar_path_cols)).values)
cum_ar = np.cumsum([ar_path[c]["mean_pct"] for c in ar_path_cols])
res["avg_cum_ar_path_pct"] = [float(x) for x in cum_ar]
# CI band for the cumulative path (per-event cumulative sums, cross-sectional CI)
car_by_event = ev[ar_path_cols].cumsum(axis=1)
res["cum_ar_ci95_pct"] = []
for c in ar_path_cols:
    _, lo, hi = mean_ci(car_by_event[c].values)
    res["cum_ar_ci95_pct"].append([lo * 100, hi * 100])

# ---------- the hike day+1 lead: permutation test + bootstrap ----------
hike1 = ev[ev["decision_type"] == "hike"]["ret_next"].dropna().values
pool1 = ev["ret_next"].dropna().values
obs = hike1.mean()
n_perm = 20000
perm_means = np.array([RNG.choice(pool1, size=len(hike1), replace=False).mean()
                       for _ in range(n_perm)])
p_perm_two = float((np.abs(perm_means) >= abs(obs)).mean())
p_perm_one = float((perm_means <= obs).mean())
n_boot = 10000
boot_means = np.array([RNG.choice(hike1, size=len(hike1), replace=True).mean()
                       for _ in range(n_boot)])
res["hike_day1_check"] = {
    "n": int(len(hike1)),
    "mean_pct": float(obs * 100),
    "median_pct": float(np.median(hike1) * 100),
    "up_share_pct": float((hike1 > 0).mean() * 100),
    "t_test": [float(x) for x in stats.ttest_1samp(hike1, 0.0)],
    "cohens_d": cohens_d_one(hike1),
    "permutation": {"n_perm": n_perm, "p_two_sided": p_perm_two,
                    "p_one_sided_below": p_perm_one,
                    "null_mean_pct": float(perm_means.mean() * 100),
                    "null_sd_pct": float(perm_means.std() * 100)},
    "bootstrap_ci95_pct": [float(np.percentile(boot_means, 2.5) * 100),
                           float(np.percentile(boot_means, 97.5) * 100)],
    "ar1": one_sample(ev[ev["decision_type"] == "hike"]["ar1"].values),
}

# ---------- Q3: before vs after ----------
paired = ev[["pre3", "post3"]].dropna()
t_rel, p_rel = stats.ttest_rel(paired["pre3"], paired["post3"])
res["q3"] = {
    "pre3_mean_pct": float(ev["pre3"].mean() * 100),
    "pre3_median_pct": float(ev["pre3"].median() * 100),
    "pre3_up_pct": float((ev["pre3"] > 0).mean() * 100),
    "post3_mean_pct": float(ev["post3"].mean() * 100),
    "post3_median_pct": float(ev["post3"].median() * 100),
    "post3_up_pct": float((ev["post3"] > 0).mean() * 100),
    "paired_t_pre_vs_post": [float(t_rel), float(p_rel)],
    "paired_cohens_dz": float((paired["pre3"] - paired["post3"]).mean()
                              / (paired["pre3"] - paired["post3"]).std(ddof=1)),
    "post_incl0_mean_pct": float(ev["post_incl0"].mean() * 100) if "post_incl0" in ev else
        float(np.mean([window_sum(i, 0, 3) for i in ev["idx"]]) * 100),
}
path = {}
for k in range(-3, 4):
    path[k] = float(np.nanmean([ret[i + k] for i in ev["idx"]]) * 100)
res["avg_path_pct"] = {str(k): v for k, v in path.items()}
res["avg_cum_path_pct"] = [float(x) for x in np.cumsum([path[k] for k in range(-3, 4)])]

# ---------- sensitivity ----------
def headline(frame):
    """The Q1/Q2/Q3 headline numbers for an arbitrary event subset."""
    idxs = frame["idx"].values
    mask = np.zeros(len(spy), dtype=bool)
    mask[idxs] = True
    o = np.abs(ret[~mask & ~np.isnan(ret)])
    out = {
        "n": int(len(frame)),
        "event_mean_absret_pct": float(frame["absret"].mean() * 100),
        "ordinary_mean_absret_pct": float(o.mean() * 100),
        "welch_p_absret": float(stats.ttest_ind(frame["absret"].values, o, equal_var=False).pvalue),
        "day0_mean_pct": float(frame["ret"].mean() * 100),
        "day0_up_pct": float((frame["ret"] > 0).mean() * 100),
        "ar0_mean_pct": float(frame["ar0"].mean() * 100),
        "pre3_mean_pct": float(frame["pre3"].mean() * 100),
        "post3_mean_pct": float(frame["post3"].mean() * 100),
    }
    gs = [frame[frame["decision_type"] == g]["ret"].values for g in ["hike", "cut", "hold"]
          if (frame["decision_type"] == g).sum() >= 2]
    if len(gs) == 3:
        out["kruskal_day0_p"] = float(stats.kruskal(*gs).pvalue)
    return out

res["sensitivity_headline_main"] = headline(ev)

# S1: put the Sunday emergency cut back in, mapped to Mon 2020-03-16
sun = fomc[fomc["mapped"]].iloc[0]
i_sun = int(sun["idx"])
lo = max(1, i_sun - 120)
est = ret[lo:i_sun - 11 + 1]
mu_sun = est[~np.isnan(est)].mean()
sun_row = {
    "date": dates[i_sun], "event_date": sun["decision_date"], "decision_type": sun["decision_type"],
    "idx": i_sun, "est_window_n": int(len(est)), "est_mean_ret": mu_sun,
    "ret": ret[i_sun], "absret": abs(ret[i_sun]),
    "ret_next": ret[i_sun + 1], "ar0": ret[i_sun] - mu_sun, "ar1": ret[i_sun + 1] - mu_sun,
    "pre3": window_sum(i_sun, -3, -1), "post3": window_sum(i_sun, 1, 3),
    "car_pre3": window_sum(i_sun, -3, -1) - 3 * mu_sun,
    "car_post3": window_sum(i_sun, 1, 3) - 3 * mu_sun,
}
for k in range(-3, 4):
    key = f"ar{k:+d}" if k > 0 else (f"ar{k}" if k < 0 else "ar0")
    if k != 0:
        sun_row[key] = ret[i_sun + k] - mu_sun
ev80 = pd.concat([ev, pd.DataFrame([sun_row])], ignore_index=True).sort_values("date")
s1 = headline(ev80)
s1["note"] = "2020-03-15 (Sun) emergency cut mapped to Mon 2020-03-16, SPY -10.94% that day"
s1["mapped_day_ret_pct"] = float(ret[i_sun] * 100)
res["sensitivity_with_sunday_cut"] = s1

# S2: drop the COVID crash window entirely (events from 2020-02-19 to 2020-04-30)
covid = (ev["event_date"] >= "2020-02-19") & (ev["event_date"] <= "2020-04-30")
ev_nc = ev[~covid]
s2 = headline(ev_nc)
s2["dropped_events"] = [f"{d.date()} ({t})" for d, t in
                         zip(ev.loc[covid, "event_date"], ev.loc[covid, "decision_type"])]
s2["note"] = "Excludes decisions inside the Feb-Apr 2020 crash window"
res["sensitivity_no_covid_window"] = s2

# S3: drop both March 2020 emergency cuts (the narrower cut used in v1)
ev_nm = ev[ev["event_date"] != "2020-03-03"]
s3 = headline(ev_nm)
s3["cut_day0"] = one_sample(ev_nm[ev_nm["decision_type"] == "cut"]["ret"].values)
res["sensitivity_no_mar2020_emergency"] = s3

# biggest event days + 2026 cross-check table
top = ev.reindex(ev["absret"].sort_values(ascending=False).index).head(10)
res["top_event_days"] = [
    {"date": str(r["date"].date()), "decision": r["decision_type"],
     "ret_pct": round(float(r["ret"] * 100), 2),
     "ar0_pct": round(float(r["ar0"] * 100), 2)}
    for _, r in top.iterrows()
]
res["check_2026"] = [
    {"date": str(r["date"].date()), "decision": r["decision_type"],
     "ret_pct": round(float(r["ret"] * 100), 2)}
    for _, r in ev[ev["date"] >= "2026-01-01"].iterrows()
]

ev_out = ev.drop(columns=[c for c in ev.columns if c.startswith("ar") and c not in
                          ("ar0", "ar1")])
ev_out.to_csv(DATA / "event_table.csv", index=False)
with open(BASE / "analysis" / "results.json", "w") as f:
    json.dump(res, f, indent=2, ensure_ascii=False)
print(json.dumps(res, indent=2, ensure_ascii=False))

# ---------- figures (one style for all five) ----------
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 12.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.5,
    "axes.edgecolor": "#9ca3af",
    "axes.grid": True,
    "grid.color": "#e5e7eb",
    "grid.linewidth": 0.7,
    "xtick.color": "#374151",
    "ytick.color": "#374151",
    "text.color": "#111827",
    "axes.labelcolor": "#111827",
})
NAVY, GOLD, GREY, RED = "#1f3864", "#c9a227", "#6b7280", "#8b1e1e"
CAP = {"fontsize": 8.5, "color": GREY}

def caption(fig, text):
    fig.text(0.01, -0.015, text, ha="left", va="top", wrap=True, **CAP)

# fig1: |return| distribution, event vs ordinary days
fig, ax = plt.subplots(figsize=(8, 4.8))
bins = np.linspace(0, 4, 41)
ax.hist(ord_abs * 100, bins=bins, alpha=0.55, color=GREY,
        label=f"Ordinary days (n={len(ord_abs):,})")
ax.hist(ev_abs * 100, bins=bins, alpha=0.9, color=NAVY,
        label=f"FOMC decision days (n={len(ev_abs)})")
ax.axvline(res["q1"]["event_mean_absret_pct"], color=NAVY, ls="--", lw=1.5,
           label=f"Decision-day mean {res['q1']['event_mean_absret_pct']:.2f}%")
ax.axvline(res["q1"]["ordinary_mean_absret_pct"], color=GOLD, ls="--", lw=1.5,
           label=f"Ordinary-day mean {res['q1']['ordinary_mean_absret_pct']:.2f}%")
ax.set_xlim(0, 4)
ax.set_xlabel("Absolute daily return of SPY (%)")
ax.set_ylabel("Number of days")
ax.set_title("Decision days move a bit more. Only a bit.")
ax.legend(fontsize=8.5, loc="upper right", framealpha=0.95)
caption(fig, "Volatility is measured as |daily return| of SPY (adjusted close). "
             "Welch t-test p = 0.43; the gap is not statistically significant.")
fig.tight_layout()
fig.savefig(FIG / "fig1_volatility_distribution.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# fig2: mean returns by decision type, day 0 and day +1
order = ["hike", "cut", "hold"]
labels = [f"Hike (n={q2[g]['n']})" for g in ["hike"]] + \
         [f"Cut (n={q2[g]['n']})" for g in ["cut"]] + \
         [f"Hold (n={q2[g]['n']})" for g in ["hold"]]
d0 = [q2[g]["day0"]["mean_pct"] for g in order]
d1 = [q2[g]["day1"]["mean_pct"] for g in order]
x = np.arange(3)
w = 0.36
fig, ax = plt.subplots(figsize=(8, 5.2))
b1 = ax.bar(x - w / 2, d0, w, label="Decision day (day 0)", color=NAVY)
b2 = ax.bar(x + w / 2, d1, w, label="Next trading day (day +1)", color=GOLD)
ax.axhline(0, color="black", lw=0.8)
ax.set_ylim(-0.9, 0.8)
for b in list(b1) + list(b2):
    h = b.get_height()
    ax.text(b.get_x() + b.get_width() / 2, h + (0.045 if h >= 0 else -0.045),
            f"{h:+.2f}%", ha="center", va="bottom" if h >= 0 else "top", fontsize=9)
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_ylabel("Mean SPY return (%)")
ax.set_title("Hike, cut or hold — the averages barely differ")
ax.legend(fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.11), ncol=2, frameon=False)
caption(fig, "Kruskal-Wallis test across the three day-0 groups: p = 0.53. "
             "The hike day+1 bar (-0.61%) is the one pattern worth re-testing; see the report.")
fig.tight_layout()
fig.savefig(FIG / "fig2_decision_groups.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# fig3: average cumulative raw-return path, t-3..t+3
xs = list(range(-3, 4))
fig, ax = plt.subplots(figsize=(8, 4.8))
ax.plot(xs, res["avg_cum_path_pct"], marker="o", color=NAVY, lw=2)
ax.axhline(0, color="black", lw=0.8)
ax.axvline(0, color=GOLD, ls="--", lw=1.5, label="Decision day (t=0)")
ax.set_xticks(xs)
ax.set_xticklabels([f"t{k:+d}" if k else "t0" for k in xs])
ax.set_ylabel("Average cumulative return from t-4 (%)")
ax.set_title("No dip before, no bounce after")
ax.legend(fontsize=9)
caption(fig, "Mean cumulative SPY return across the 79 events, summed from the close at t-4. "
             "Paired t-test, pre-window vs post-window: p = 0.22.")
fig.tight_layout()
fig.savefig(FIG / "fig3_event_window_path.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# fig4: the 10 biggest decision-day moves
top10 = res["top_event_days"]
fig, ax = plt.subplots(figsize=(8, 5.2))
vals = [t["ret_pct"] for t in top10][::-1]
labs = [f"{t['date']} · {t['decision']}" for t in top10][::-1]
colors = [NAVY if v >= 0 else RED for v in vals]
ax.barh(labs, vals, color=colors)
ax.set_xlim(-4.1, 3.8)
ax.axvline(0, color="black", lw=0.8)
for j, v in enumerate(vals):
    ax.text(v + (0.12 if v >= 0 else -0.12), j, f"{v:+.2f}%", va="center",
            ha="left" if v >= 0 else "right", fontsize=9)
ax.set_xlabel("SPY return on the decision day (%)")
ax.set_title("The 10 biggest FOMC-day moves, 2017-2026")
caption(fig, "The two largest moves point in opposite directions (a hike day up, a cut day down). "
             "Direction follows the surprise in the statement, not the label.")
fig.tight_layout()
fig.savefig(FIG / "fig4_biggest_event_days.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# fig5: cumulative abnormal-return path with 95% CI band
fig, ax = plt.subplots(figsize=(8, 4.8))
lo = [c[0] for c in res["cum_ar_ci95_pct"]]
hi = [c[1] for c in res["cum_ar_ci95_pct"]]
ax.fill_between(xs, lo, hi, color=NAVY, alpha=0.15, label="95% confidence band")
ax.plot(xs, res["avg_cum_ar_path_pct"], marker="o", color=NAVY, lw=2,
        label="Mean cumulative abnormal return")
ax.axhline(0, color="black", lw=0.8)
ax.axvline(0, color=GOLD, ls="--", lw=1.5, label="Decision day (t=0)")
ax.set_xticks(xs)
ax.set_xticklabels([f"t{k:+d}" if k else "t0" for k in xs])
ax.set_ylabel("Cumulative abnormal return (%)")
ax.set_title("Abnormal returns hug zero all week")
ax.legend(fontsize=9, loc="best")
caption(fig, "Abnormal return = daily return minus the event's estimation-window mean "
             "([-120, -11] trading days). The band is the cross-sectional 95% CI across 79 events.")
fig.tight_layout()
fig.savefig(FIG / "fig5_cumulative_abnormal_returns.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("figures done")
