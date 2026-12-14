"""Figures for the talk deck slides/presentation_ds.md, drawn from the processed data in the Streifen design.

Run from the repo root: python slides/make_figures.py
Input:  data/processed/panel_monthly.csv, data/processed/temperature_monthly.csv
Output: slides/img/stripes.svg (warming stripes 2004-2026, no text)
        slides/img/stripes_100.svg (warming stripes 1927-2026 from raw GISTEMP, title slide, no text)
        slides/img/fig_share_years.svg (climate share per year, stripes as the time axis)
        slides/img/fig_series.svg (the five monthly series of the panel, one row each, shared time axis)
        slides/img/fig_trends_spike.svg (Google searches "Klimawandel" per month, the Apr 2022 spike marked)
        slides/img/fig_pro_share.svg (H1b: share of pro windows, 12-month mean of all parties and per party)
        slides/img/months_2004.svg, months_2022.svg (German monthly anomaly as tiles, 5 years x 12 months, no text)
Colours and stripe scale as in config/design.yaml (design system "Streifen", PR #54).
"""
from pathlib import Path

import matplotlib
import matplotlib.dates
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "slides" / "img"
INK, INK_2, MUTED, GRID, BUNDESTAG = "#111111", "#5c5c5c", "#8a8a8a", "#e6e6e6", "#5b4bc4"
STRIPES = ["#08306b", "#08519c", "#2171b5", "#4292c6", "#6baed6", "#9ecae1", "#c6dbef", "#deebf7",
           "#fee0d2", "#fcbba1", "#fc9272", "#fb6a4a", "#ef3b2c", "#cb181d", "#a50f15", "#67000d"]
LO, HI = -0.45, 0.75

plt.rcParams.update({"font.family": "IBM Plex Sans", "svg.fonttype": "none", "font.size": 13,
                     "axes.edgecolor": "#bdbdbd", "axes.labelcolor": INK_2, "xtick.color": INK_2,
                     "ytick.color": INK_2, "axes.spines.top": False, "axes.spines.right": False})


def stripe_color(v: float) -> str:
    k = int((min(max(v, LO), HI) - LO) / (HI - LO) * (len(STRIPES) - 1))
    return STRIPES[k]


def yearly_anomaly() -> pd.Series:
    t = pd.read_csv(ROOT / "data" / "processed" / "temperature_monthly.csv")
    return t.groupby(t["month"].str[:4].astype(int))["anomaly_global"].mean()


def stripes_svg(year: pd.Series) -> None:
    w, h = 23 * 40, 40
    step = w / len(year)
    rects = "".join(f'<rect x="{i * step:.1f}" y="0" width="{step + 0.6:.1f}" height="{h}" fill="{stripe_color(v)}"/>'
                    for i, v in enumerate(year))
    (OUT / "stripes.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
                                     f'preserveAspectRatio="none">{rects}</svg>', encoding="utf-8")


def stripes_century_svg() -> None:
    """100 years of global stripes for the title slide. Yearly mean of the available months (2026: Jan-Sep),
    relative to 1991-2020 like the processed data. The colour scale spans this longer range (-0.9 to 0.75 °C),
    so the early decades do not all fall into the darkest blue."""
    g = pd.read_csv(ROOT / "data" / "raw" / "temperature" / "gistemp_GLB.Ts+dSST.csv", skiprows=1, na_values="***")
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    year = g.set_index("Year")[months].apply(pd.to_numeric, errors="coerce").mean(axis=1)
    year = year - year.loc[1991:2020].mean()
    year = year.loc[2027 - 100:2026]
    lo, hi = -0.9, 0.75
    w, h, step = 1000, 40, 10
    rects = "".join(
        f'<rect x="{i * step}" y="0" width="{step + 0.5}" height="{h}" '
        f'fill="{STRIPES[int((min(max(v, lo), hi) - lo) / (hi - lo) * (len(STRIPES) - 1))]}"/>'
        for i, v in enumerate(year))
    (OUT / "stripes_100.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
                                         f'preserveAspectRatio="none">{rects}</svg>', encoding="utf-8")
    print("stripes 100 years:", year.index.min(), year.index.max(), round(year.min(), 2), round(year.max(), 2))


def share_years(year: pd.Series) -> None:
    p = pd.read_csv(ROOT / "data" / "processed" / "panel_monthly.csv")
    a = p[p["group_type"] == "all"].copy()
    a["year"] = a["month"].str[:4].astype(int)
    y = a.groupby("year")[["climate", "sentences"]].sum()
    share = 100 * y["climate"] / y["sentences"]

    fig, ax = plt.subplots(figsize=(11.5, 4.4))
    fig.subplots_adjust(left=0.07, right=0.98, top=0.95, bottom=0.27)
    ax.plot(share.index, share.values, color=BUNDESTAG, lw=3.2, zorder=3)
    ax.scatter(share.index, share.values, s=26, color=BUNDESTAG, zorder=4)
    for yr in (2006, 2025):
        ax.annotate(f"{share[yr]:.2f} %".replace(".", ","), (yr, share[yr]), xytext=(0, 14 if yr == 2025 else -26),
                    textcoords="offset points", ha="center", fontsize=17, fontweight=600, color=INK)
    ax.set_ylim(0, share.max() * 1.25)
    ax.set_yticks([0, 1, 2])
    ax.set_yticklabels(["0 %", "1 %", "2 %"], fontsize=14)
    ax.yaxis.grid(True, color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(year.index.min() - 0.5, year.index.max() + 0.5)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    # the warming stripes as the time axis
    for yr, v in year.items():
        ax.add_patch(plt.Rectangle((yr - 0.5, -0.16 * ax.get_ylim()[1]), 1, 0.1 * ax.get_ylim()[1],
                                   color=stripe_color(v), clip_on=False, lw=0))
    for yr in (2004, 2010, 2016, 2022, 2026):
        ax.text(yr, -0.2 * ax.get_ylim()[1], str(yr), ha="center", va="top", fontsize=14, color=INK_2)
    fig.savefig(OUT / "fig_share_years.svg", transparent=True)
    plt.close(fig)
    print("share per year:", share.round(2).to_dict())


def series_rows() -> None:
    p = pd.read_csv(ROOT / "data" / "processed" / "panel_monthly.csv")
    a = p[p["group_type"] == "all"].copy()
    a["t"] = pd.to_datetime(a["month"])
    rows = [("share", "Bundestag: Anteil der Klima-Sätze", BUNDESTAG, "line"),
            ("anomaly_global", "Temperatur weltweit (GISTEMP)", "#d7301f", "line"),
            ("anomaly_de", "Temperatur Deutschland (DWD)", "#8f1d12", "line"),
            ("events_global", "Wetterkatastrophen weltweit (EM-DAT)", "#1b9e77", "bar"),
            ("Klimawandel", "Google-Suchen „Klimawandel“", "#d99a00", "line")]
    fig, axes = plt.subplots(len(rows), 1, figsize=(7.6, 4.3), sharex=True)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.08, hspace=0.75)
    for ax, (col, label, color, kind) in zip(axes, rows):
        y = a[col]
        if kind == "bar":
            ax.bar(a["t"], y, width=25, color=color, lw=0)
        else:
            ax.plot(a["t"], y, color=color, lw=1.6)
        ax.set_yticks([])
        for side in ("left", "bottom"):
            ax.spines[side].set_visible(False)
        ax.tick_params(axis="x", length=0)
        ax.set_title(label, loc="left", fontsize=13, color=INK, pad=2)
    axes[-1].xaxis.set_major_locator(matplotlib.dates.YearLocator(4, month=1))
    axes[-1].xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
    axes[-1].tick_params(axis="x", labelsize=13)
    fig.savefig(OUT / "fig_series.svg", transparent=True)
    plt.close(fig)
    print("series months:", len(a))


def trends_spike() -> None:
    p = pd.read_csv(ROOT / "data" / "processed" / "panel_monthly.csv")
    a = p[p["group_type"] == "all"].copy()
    a["t"] = pd.to_datetime(a["month"])
    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.14)
    ax.plot(a["t"], a["Klimawandel"], color="#d99a00", lw=1.6)
    s = a[a["month"] == "2022-04"].iloc[0]
    ax.annotate("April 2022", (s["t"], s["Klimawandel"]), xytext=(-10, -4), textcoords="offset points",
                ha="right", va="top", fontsize=13, fontweight=600, color=INK)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="x", labelsize=12, length=0)
    ax.xaxis.set_major_locator(matplotlib.dates.YearLocator(6, month=1))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
    fig.savefig(OUT / "fig_trends_spike.svg", transparent=True)
    plt.close(fig)


def pro_share() -> None:
    p = pd.read_csv(ROOT / "data" / "processed" / "panel_monthly.csv")
    a = p[p["group_type"] == "all"].copy()
    a["t"] = pd.to_datetime(a["month"])
    a = a.set_index("t").sort_index()
    roll = a["llm_pro"].rolling(12, min_periods=6).sum() / a["llm_windows"].rolling(12, min_periods=6).sum()
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    fig.subplots_adjust(left=0.07, right=0.86, top=0.97, bottom=0.1)
    q = p[p["group_type"] == "party"].copy()
    q["t"] = pd.to_datetime(q["month"]).dt.to_period("Q").dt.start_time
    for g in ["CDU/CSU", "SPD", "GRÜNE", "DIE LINKE", "FDP", "AfD"]:
        d = q[q["group"] == g].groupby("t")[["llm_pro", "llm_windows"]].sum()
        d = d[d["llm_windows"] >= 10]
        r = d["llm_pro"] / d["llm_windows"]
        col = "#b2182b" if g == "AfD" else "#c8c8c8"
        ax.plot(r.index, r.values, color=col, lw=1.1)
        if g == "AfD":
            ax.annotate("AfD", (r.index[-1], r.values[-1]), xytext=(6, 0), textcoords="offset points",
                        va="center", fontsize=11, color=col)
    ax.plot(roll.index, roll.values, color=INK, lw=2.6)
    ax.axvline(pd.Timestamp("2017-10-24"), color=INK, lw=1, ls=(0, (3, 3)))
    ax.text(pd.Timestamp("2017-12-01"), 0.4, "AfD im Bundestag\nab Oktober 2017", fontsize=11, color=INK, va="center")
    ax.text(pd.Timestamp("2026-12-01"), 0.88, "übrige\nFraktionen", fontsize=11, color="#8a8a8a", va="center")
    ax.text(pd.Timestamp("2026-12-01"), roll.dropna().iloc[-1] - 0.06, "alle", fontsize=11, color=INK, va="center", fontweight=600)
    ax.set_ylim(0, 1.02)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1])
    ax.set_yticklabels(["0", "25", "50", "75", "100 %"])
    ax.tick_params(labelsize=11, length=0)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    ax.spines[["left"]].set_visible(False)
    fig.savefig(OUT / "fig_pro_share.svg", transparent=True)
    plt.close(fig)


def month_tiles(first: int) -> int:
    """German monthly anomaly 1991-2020 (DWD) as a grid: one row per year, one tile per month.
    Returns the number of months above the baseline."""
    t = pd.read_csv(ROOT / "data" / "processed" / "temperature_monthly.csv").set_index("month")["anomaly_de"]
    size, gap = 40, 4
    rects, warm = [], 0
    for r, yr in enumerate(range(first, first + 5)):
        for m in range(12):
            v = t.get(f"{yr}-{m + 1:02d}")
            if v is None or pd.isna(v):
                fill = "#f4f4f4"
            else:
                warm += v > 0
                k = int((min(max(v, -3.0), 3.0) + 3.0) / 6.0 * (len(STRIPES) - 1))
                fill = STRIPES[k]
            rects.append(f'<rect x="{m * (size + gap)}" y="{r * (size + gap)}" width="{size}" height="{size}" fill="{fill}"/>')
    w, h = 12 * (size + gap) - gap, 5 * (size + gap) - gap
    (OUT / f"months_{first}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">'
                                             + "".join(rects) + "</svg>", encoding="utf-8")
    return warm


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    year = yearly_anomaly()
    stripes_svg(year)
    stripes_century_svg()
    share_years(year)
    series_rows()
    trends_spike()
    pro_share()
    print("months above baseline:", {y: month_tiles(y) for y in (2004, 2022)})


if __name__ == "__main__":
    main()
