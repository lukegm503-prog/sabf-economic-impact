"""Load the survey and rebuild the per-person direct spending measures from the raw answers.

The real survey file (data/raw/bookfest_2026_survey.sav) has respondent-level answers, including
zip codes and free-text reasons for attending, so it is not committed. Without it, the scripts use
data/synthetic/bookfest_synthetic.csv, which has the same columns and no real responses.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REAL = ROOT / "data" / "raw" / "bookfest_2026_survey.sav"
SYNTHETIC = ROOT / "data" / "synthetic" / "bookfest_synthetic.csv"

PARTY_SPEND = {"Food": "Foodspend", "Shopping": "Shopspend", "Transportation": "Transportationspend",
               "Entertainment": "Entertainmentspend", "Lodging": "AccomodationSpending"}
CHANNELS = {"hear_social": "Social media", "hear_wom": "Word of mouth", "hear_past": "Attended in the past",
            "hear_library": "Library", "hear_ad": "Advertising", "hear_other": "Other"}


def load():
    """Return (respondent table, label for the data source)."""
    if REAL.exists():
        import pyreadstat
        df, _ = pyreadstat.read_sav(REAL)
        source = "real"
    else:
        df = pd.read_csv(SYNTHETIC)
        source = "synthetic"
    return add_direct_spending(df), source


def add_direct_spending(df):
    """Direct spending = what each party spent, times the share the respondent attributed to the
    festival, divided by party size.

    Respondents who said their expenses were a direct result of the festival count in full. Those
    who said no were asked what share was directly related (0% to 95%), and only that share counts.
    """
    df = df.copy()
    share = np.where(df["DirectExpenses"] == 1, 1.0, df["ExpensePercentage"])
    share = np.where(df["DirectExpenses"].isna(), np.nan, share)
    df["direct_share"] = share
    for name, col in PARTY_SPEND.items():
        df[f"per_person_{name.lower()}"] = df[col].fillna(0) * df["direct_share"] / df["PartySize"]
    cols = [f"per_person_{n.lower()}" for n in PARTY_SPEND]
    df["per_person_total"] = df[cols].sum(axis=1, min_count=len(cols))
    df["per_person_food_shop"] = df["per_person_food"] + df["per_person_shopping"]
    return df
