"""Create data/synthetic/bookfest_synthetic.csv, a stand-in for the confidential survey file.

Each column is sampled independently from the real answers, so no synthetic row matches a real
respondent and relationships between columns are not preserved (results on it won't match the
README). Free-text reasons and zip codes are left blank. Requires the real file; run once:
    python src/make_synthetic.py
"""
import numpy as np
import pandas as pd

from load import REAL, SYNTHETIC

N = 300
rng = np.random.default_rng(7)


def main():
    import pyreadstat
    real, _ = pyreadstat.read_sav(REAL)
    syn = pd.DataFrame({c: real[c].sample(N, replace=True, random_state=int(rng.integers(1e9))).values
                        for c in real.columns})
    syn["PrimaryVisitReason"] = ""
    syn["Zipcode"] = np.nan
    SYNTHETIC.parent.mkdir(parents=True, exist_ok=True)
    syn.to_csv(SYNTHETIC, index=False)
    print(f"Wrote {len(syn)} synthetic rows to {SYNTHETIC}")


if __name__ == "__main__":
    main()
