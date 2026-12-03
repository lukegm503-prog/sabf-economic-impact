"""README charts, from aggregates computed on the survey."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from load import PARTY_SPEND, ROOT, load

SURFACE, INK, INK_2, INK_3 = "#fcfcfb", "#0b0b0b", "#52514e", "#898781"
GRID, BASELINE, BLUE, AMBER = "#e1e0d9", "#c3c2b7", "#2a78d6", "#b7791f"
plt.rcParams["font.family"] = "DejaVu Sans"


def style(ax, title):
    ax.set_facecolor(SURFACE)
    ax.set_axisbelow(True)
    ax.yaxis.grid(True, color=GRID, zorder=0)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BASELINE)
    ax.tick_params(colors=INK_3, labelsize=9)
    ax.tick_params(axis="x", length=0, colors=INK, labelsize=10)
    ax.set_title(title, fontsize=13, color=INK, fontweight="bold", loc="left", pad=14)


def by_residence(df, out):
    cats = list(PARTY_SPEND)
    means = df.groupby("BexarCounty")[[f"per_person_{c.lower()}" for c in cats]].mean()
    n = df["BexarCounty"].value_counts()
    fig, ax = plt.subplots(figsize=(10, 4.6), dpi=200)
    fig.patch.set_facecolor(SURFACE)
    x, w = np.arange(len(cats)), 0.38
    for i, (key, label, color) in enumerate([("Yes", f"Bexar County residents (n={n['Yes']})", BLUE),
                                             ("No", f"Visitors from outside Bexar (n={n['No']})", AMBER)]):
        vals = means.loc[key].values
        bars = ax.bar(x + (i - 0.5) * w, vals, w, color=color, label=label, zorder=3, edgecolor=SURFACE, linewidth=1.5)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 1, f"${v:,.0f}", ha="center", fontsize=8.5, color=INK_2)
    ax.set_xticks(x)
    ax.set_xticklabels(cats)
    ax.set_ylabel("Average direct spending per person", fontsize=10, color=INK_2)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"${v:,.0f}"))
    ax.legend(frameon=False, fontsize=9.5, labelcolor=INK_2, loc="upper right")
    style(ax, "Out-of-county visitors spend more in every category")
    plt.tight_layout()
    plt.savefig(out / "figures" / "spending_by_residence.png", facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)


def by_party(df, out):
    local = df[df["BexarCounty"] == "Yes"].copy()
    local["party"] = local["PartySize"].clip(upper=5).astype(int).astype(str).replace({"5": "5+"})
    g = local.groupby("party")["per_person_food_shop"]
    t = pd.DataFrame({"median": g.median(), "n": g.size()})
    fig, ax = plt.subplots(figsize=(8, 4.4), dpi=200)
    fig.patch.set_facecolor(SURFACE)
    bars = ax.bar(range(len(t)), t["median"], color=BLUE, width=0.6, zorder=3)
    for b, (_, r) in zip(bars, t.iterrows()):
        ax.text(b.get_x() + b.get_width() / 2, r["median"] + 1, f"${r['median']:,.0f}", ha="center", fontsize=9, color=INK_2)
    ax.set_xticks(range(len(t)))
    ax.set_xticklabels([f"{p}\n(n={int(r.n)})" for p, r in t.iterrows()])
    ax.set_xlabel("People in the party", fontsize=10, color=INK_2)
    ax.set_ylabel("Median food + shopping per person", fontsize=10, color=INK_2)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"${v:,.0f}"))
    style(ax, "Solo visitors spend the most per person (Bexar residents)")
    plt.tight_layout()
    plt.savefig(out / "figures" / "spending_by_party_size.png", facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    df, source = load()
    out = ROOT / "outputs" if source == "real" else ROOT / "outputs" / "synthetic_run"
    (out / "figures").mkdir(parents=True, exist_ok=True)
    by_residence(df, out)
    by_party(df, out)
    print(f"Saved charts to {out / 'figures'}")
