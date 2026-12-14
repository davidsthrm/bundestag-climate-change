"""Figures for the data understanding chapter of the paper, from the tables of step 7.

Input : results/2_data_understanding/tables/07_monthly.csv, 07_party_total.csv
        (src/07_dashboard_tables.py)
Output: results/2_data_understanding/figures/07b_attention_and_drivers.pdf
        results/2_data_understanding/figures/07b_climate_share_by_party.pdf

python src/07b_figures.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results" / "2_data_understanding" / "tables"
FIGURES = ROOT / "results" / "2_data_understanding" / "figures"

# Categorical slots in fixed order; text and grid in neutral inks.
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
TEXT, MUTED, GRID = "#191919", "#666666", "#e5e5e5"
# English names as in the paper text; the font has no umlauts.
NAMES = {"GRÜNE": "Greens", "DIE LINKE": "Die Linke"}

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["cmr10"], "mathtext.fontset": "cm",
    "axes.formatter.use_mathtext": True, "font.size": 8,
    "axes.edgecolor": MUTED, "axes.labelcolor": TEXT, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False,
})


def attention_and_drivers(m: pd.DataFrame) -> None:
    """Three panels on one time axis: monthly values thin, 12-month means bold."""
    m = m.assign(date=pd.to_datetime(m["month"]))
    fig, axes = plt.subplots(3, 1, figsize=(6.3, 4.6), sharex=True)
    panels = [
        (axes[0], [("share", "share_12m", BLUE, None)], 100,
         "Climate-relevant sentences (%)"),
        (axes[1], [("Klimawandel", "Klimawandel_12m", ORANGE, None)], 1,
         "Google Trends, search term Klimawandel (index 0 to 100)"),
        (axes[2], [(None, "anomaly_de_12m", YELLOW, ("Germany", 5)),
                   (None, "anomaly_global_12m", AQUA, ("global", -5))], 1,
         r"Temperature anomaly against 1991 to 2020 ($^\circ$C), 12-month mean"),
    ]
    for ax, series, scale, title in panels:
        for raw, smooth, color, label in series:
            if raw:  # monthly German anomalies swing by several degrees: 12-month mean only
                ax.plot(m["date"], m[raw] * scale, color=color, lw=0.6, alpha=0.35)
            ax.plot(m["date"], m[smooth] * scale, color=color, lw=1.6)
            if label:
                last = m.dropna(subset=[smooth]).iloc[-1]
                ax.annotate(label[0], (last["date"], last[smooth] * scale), xytext=(4, label[1]),
                            textcoords="offset points", va="center", fontsize=7.5, color=TEXT)
        ax.set_title(title, loc="left", fontsize=8.5, color=TEXT, pad=3)
        ax.grid(axis="y", color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    axes[2].axhline(0, color=MUTED, lw=0.6)
    axes[2].set_xlim(m["date"].min(), m["date"].max() + pd.Timedelta(days=420))
    axes[2].set_xticks(pd.to_datetime([f"{y}-01-01" for y in range(2004, 2027, 2)]))
    axes[2].xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%Y"))
    fig.text(0.01, 0.005, "Thin: monthly values. Bold: 12-month rolling mean. "
             "Months without sittings have no attention value.", fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.02, 1, 1), h_pad=0.6)
    fig.savefig(FIGURES / "07b_attention_and_drivers.pdf")
    plt.close(fig)


def climate_share_by_party(p: pd.DataFrame) -> None:
    """One series: share of climate-relevant sentences per group, 2004-2026."""
    p = p[p["party"] != "BSW"]  # BSW: 3,819 sentences only
    p = p.assign(share=p["climate"] / p["sentences"]).sort_values("share")  # unrounded
    p["party"] = p["party"].replace(NAMES)
    fig, ax = plt.subplots(figsize=(4.2, 1.9))
    ax.barh(p["party"], p["share"] * 100, color=BLUE, height=0.62)
    for y, v in enumerate(p["share"] * 100):
        ax.text(v + 0.03, y, f"{v:.2f} %", va="center", fontsize=7.5, color=TEXT)
    ax.set_xlim(0, (p["share"].max() * 100) * 1.18)
    ax.set_xlabel("Share of climate-relevant sentences, 2004 to 2026 (%)", fontsize=8)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(FIGURES / "07b_climate_share_by_party.pdf")
    plt.close(fig)


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    attention_and_drivers(pd.read_csv(TABLES / "07_monthly.csv"))
    climate_share_by_party(pd.read_csv(TABLES / "07_party_total.csv"))


if __name__ == "__main__":
    main()
