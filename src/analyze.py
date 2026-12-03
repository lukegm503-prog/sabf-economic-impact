"""Descriptive and segment analysis of attendee spending, with significance tests.

    python src/analyze.py

Writes aggregate tables (no respondent-level data) to outputs/ (or outputs/synthetic_run/ when
the real survey file isn't present).

Spending is heavily skewed (a few respondents spent far more than everyone else), so every
segment comparison reports medians alongside means and uses rank-based tests (Mann-Whitney for two
groups, Kruskal-Wallis for more), which aren't driven by a handful of large values.
"""
import json

import numpy as np
import pandas as pd
from scipy import stats

from load import CHANNELS, PARTY_SPEND, ROOT, load

AGE_ORDER = ["20 and under", "21-34", "35-44", "45-54", "55-64", "65 or more"]


def ci95(s):
    s = s.dropna()
    lo, hi = stats.t.interval(0.95, len(s) - 1, loc=s.mean(), scale=stats.sem(s))
    return round(lo, 2), round(hi, 2)


def segment_table(df, by, value="per_person_food_shop", order=None):
    g = df.groupby(by)[value]
    t = pd.DataFrame({"respondents": g.size(), "mean": g.mean(), "median": g.median()})
    if order:
        t = t.reindex([o for o in order if o in t.index])
    groups = [grp.dropna() for _, grp in df.groupby(by)[value] if len(grp.dropna()) >= 5]
    if len(groups) == 2:
        p = stats.mannwhitneyu(*groups).pvalue
        test = "Mann-Whitney"
    else:
        p = stats.kruskal(*groups).pvalue
        test = "Kruskal-Wallis"
    return t.round(2), test, float(p)


def main():
    df, source = load()
    out = ROOT / "outputs" if source == "real" else ROOT / "outputs" / "synthetic_run"
    (out / "figures").mkdir(parents=True, exist_ok=True)
    summary = {"data": source, "respondents": int(len(df))}

    # ---- Sample profile ----
    profile = {
        "bexar_county_share": df["BexarCounty"].eq("Yes").mean(),
        "first_time_share": df["AttendCount"].eq(0).mean(),
        "female_share": df["Gender"].eq("Female").mean(),
        "festival_influenced_downtown_visit_share": df["InfluencedDowntownVisit"].eq("Yes").mean(),
        "stayed_overnight_share": df["Staying"].eq("Yes").mean(),
        "fully_direct_share": df["DirectExpenses"].eq(1).mean(),
    }
    summary["profile"] = {k: round(float(v), 4) for k, v in profile.items()}
    pd.Series(df["Age"].value_counts(normalize=True).reindex(AGE_ORDER)).round(4) \
        .rename("share").to_csv(out / "age_mix.csv")
    pd.Series(df["PartySize"].clip(upper=5).value_counts(normalize=True).sort_index()).round(4) \
        .rename("share").to_csv(out / "party_size_mix.csv")
    channels = pd.Series({label: df[col].mean() for col, label in CHANNELS.items()}).sort_values(ascending=False)
    channels.round(4).rename("share_of_respondents").to_csv(out / "discovery_channels.csv")

    # ---- Direct spending per person ----
    total = df["per_person_total"].dropna()
    summary["spending"] = {
        "respondents_with_spending": int(len(total)),
        "mean": round(total.mean(), 2), "mean_95ci": ci95(total),
        "median": round(total.median(), 2),
        "trimmed_mean_5pct": round(float(stats.trim_mean(total, 0.05)), 2),
        "largest_single_value": round(total.max(), 2),
        "share_spending_nothing_direct": round(float((total == 0).mean()), 4),
    }
    rows = []
    for name in PARTY_SPEND:
        s = df[f"per_person_{name.lower()}"].dropna()
        rows.append({"category": name, "mean_per_person": s.mean(), "share_of_total": s.mean() / total.mean(),
                     "share_with_any_spending": (s > 0).mean(),
                     "coefficient_of_variation_pct": s.std() / s.mean() * 100})
    mix = pd.DataFrame(rows).sort_values("mean_per_person", ascending=False).round(4)
    mix.to_csv(out / "spending_by_category.csv", index=False)

    # ---- Segments ----
    seg = {}
    res = segment_table(df, "BexarCounty", "per_person_total")
    seg["Residence (all respondents, total direct spending)"] = res
    local = df[df["BexarCounty"] == "Yes"]
    seg["Gender (Bexar residents, food + shopping)"] = segment_table(local[local["Gender"].isin(["Female", "Male"])], "Gender")
    seg["Age (Bexar residents, food + shopping)"] = segment_table(local, "Age", order=AGE_ORDER)
    local = local.assign(party=local["PartySize"].clip(upper=5).astype(int).astype(str).replace({"5": "5+"}),
                         visits=pd.cut(local["AttendCount"], [-1, 0, 2, 5, 1000], labels=["0 (first time)", "1-2", "3-5", "6+"]))
    seg["Party size (Bexar residents, food + shopping)"] = segment_table(local, "party")
    seg["Prior visits (Bexar residents, food + shopping)"] = segment_table(local, "visits", order=["0 (first time)", "1-2", "3-5", "6+"])

    frames, tests = [], []
    for name, (t, test, p) in seg.items():
        frames.append(t.reset_index().rename(columns={t.index.name or "index": "group"}).assign(comparison=name))
        tests.append({"comparison": name, "test": test, "p_value": round(p, 4), "significant_at_05": p < 0.05})
    pd.concat(frames)[["comparison", "group", "respondents", "mean", "median"]].to_csv(out / "segments.csv", index=False)
    pd.DataFrame(tests).to_csv(out / "segment_tests.csv", index=False)
    rho, p_rho = stats.spearmanr(local["PartySize"], local["per_person_food_shop"], nan_policy="omit")
    summary["party_size_rank_correlation"] = {"rho": round(float(rho), 3), "p_value": round(float(p_rho), 4)}

    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    print(mix.to_string(index=False))
    print(pd.DataFrame(tests).to_string(index=False))


if __name__ == "__main__":
    main()
