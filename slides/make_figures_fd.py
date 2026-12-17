"""Figures with axes and axis titles for the talk deck slides/presentation_fd.md (copy of presentation_ds.md).

Run from the repo root: python slides/make_figures_fd.py
Input, colours and helpers as in slides/make_figures.py (imported, not changed).
Output: slides/img/fd/fig_share_years.svg, fig_series.svg, fig_trends_spike.svg, fig_pro_share.svg
The figures in slides/img/ for presentation_ds.md stay unchanged.
"""
from make_figures import BUNDESTAG, GRID, INK, INK_2, ROOT, stripe_color, yearly_anomaly  # sets Agg and rcParams

import matplotlib.dates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402
import pandas as pd  # noqa: E402

OUT = ROOT / "slides" / "img" / "fd"


def comma(v: float, _pos=None) -> str:
    return f"{v:g}".replace(".", ",").replace("-", "−")


def panel_all() -> tuple[pd.DataFrame, pd.DataFrame]:
    p = pd.read_csv(ROOT / "data" / "processed" / "panel_monthly.csv")
    a = p[p["group_type"] == "all"].copy()
    a["t"] = pd.to_datetime(a["month"])
    return p, a


def share_years(year: pd.Series) -> None:
    p, a = panel_all()
    a["year"] = a["month"].str[:4].astype(int)
    y = a.groupby("year")[["climate", "sentences"]].sum()
    share = 100 * y["climate"] / y["sentences"]

    fig, ax = plt.subplots(figsize=(11.5, 4.4))
    fig.subplots_adjust(left=0.09, right=0.98, top=0.95, bottom=0.32)
    ax.plot(share.index, share.values, color=BUNDESTAG, lw=3.2, zorder=3)
    ax.scatter(share.index, share.values, s=26, color=BUNDESTAG, zorder=4)
    for yr in (2006, 2025):
        ax.annotate(f"{share[yr]:.2f} %".replace(".", ","), (yr, share[yr]), xytext=(0, 14 if yr == 2025 else -26),
                    textcoords="offset points", ha="center", fontsize=17, fontweight=600, color=INK)
    ax.set_ylim(0, share.max() * 1.25)
    ax.set_yticks([0, 1, 2])
    ax.set_yticklabels(["0 %", "1 %", "2 %"], fontsize=14)
    ax.set_ylabel("Klima-Sätze an allen Sätzen", fontsize=14)
    ax.yaxis.grid(True, color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.set_xlim(year.index.min() - 0.5, year.index.max() + 0.5)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    # the warming stripes as the time axis
    for yr, v in year.items():
        ax.add_patch(plt.Rectangle((yr - 0.5, -0.16 * ax.get_ylim()[1]), 1, 0.1 * ax.get_ylim()[1],
                                   color=stripe_color(v), clip_on=False, lw=0))
    for yr in (2004, 2010, 2016, 2022, 2026):
        ax.text(yr, -0.2 * ax.get_ylim()[1], str(yr), ha="center", va="top", fontsize=14, color=INK_2)
    ax.text(0.5, -0.31, "Jahr (Farbe des Bands: globale Temperaturabweichung, blau kühler, rot wärmer)",
            transform=ax.transAxes, ha="center", va="top", fontsize=14, color=INK_2)
    fig.savefig(OUT / "fig_share_years.svg", transparent=True)
    plt.close(fig)
    print("share per year:", share.round(2).to_dict())


def series_rows() -> None:
    p, a = panel_all()
    # (column, title with unit, colour, kind, factor)
    rows = [("share", "Bundestag: Klima-Sätze an allen Sätzen, in %", BUNDESTAG, "line", 100),
            ("anomaly_global", "Temperatur weltweit: Abweichung in °C (GISTEMP)", "#d7301f", "line", 1),
            ("anomaly_de", "Temperatur Deutschland: Abweichung in °C (DWD)", "#8f1d12", "line", 1),
            ("events_global", "Wetterkatastrophen weltweit: Anzahl je Monat (EM-DAT)", "#1b9e77", "bar", 1),
            ("Klimawandel", "Google-Suchen „Klimawandel“: Index 0–100", "#d99a00", "line", 1)]
    fig, axes = plt.subplots(len(rows), 1, figsize=(7.6, 4.6), sharex=True)
    fig.subplots_adjust(left=0.07, right=0.99, top=0.95, bottom=0.11, hspace=0.85)
    for ax, (col, label, color, kind, factor) in zip(axes, rows):
        y = a[col] * factor
        if kind == "bar":
            ax.bar(a["t"], y, width=25, color=color, lw=0)
        else:
            ax.plot(a["t"], y, color=color, lw=1.6)
        ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(2))
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(comma))
        ax.tick_params(axis="y", labelsize=10, length=3)
        ax.tick_params(axis="x", length=0)
        ax.spines["bottom"].set_visible(False)
        ax.set_title(label, loc="left", fontsize=13, color=INK, pad=2)
        print(f"{col}: min {y.min():.2f}, max {y.max():.2f}")
    axes[-1].spines["bottom"].set_visible(True)
    axes[-1].tick_params(axis="x", length=3, labelsize=13)
    axes[-1].xaxis.set_major_locator(matplotlib.dates.YearLocator(4, month=1))
    axes[-1].xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
    axes[-1].set_xlabel("Jahr (Monatswerte)", fontsize=13)
    fig.savefig(OUT / "fig_series.svg", transparent=True)
    plt.close(fig)
    print("series months:", len(a))


def trends_spike() -> None:
    p, a = panel_all()
    fig, ax = plt.subplots(figsize=(6.2, 3.0))
    fig.subplots_adjust(left=0.15, right=0.98, top=0.92, bottom=0.22)
    ax.plot(a["t"], a["Klimawandel"], color="#d99a00", lw=1.6)
    s = a[a["month"] == "2022-04"].iloc[0]
    ax.annotate("April 2022", (s["t"], s["Klimawandel"]), xytext=(-10, -4), textcoords="offset points",
                ha="right", va="top", fontsize=13, fontweight=600, color=INK)
    ax.set_ylim(0, 105)
    ax.set_yticks([0, 50, 100])
    ax.set_ylabel("Suchindex\n(0–100)", fontsize=12)
    ax.set_xlabel("Jahr", fontsize=12)
    ax.tick_params(labelsize=12, length=3)
    ax.xaxis.set_major_locator(matplotlib.dates.YearLocator(6, month=1))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
    fig.savefig(OUT / "fig_trends_spike.svg", transparent=True)
    plt.close(fig)


def pro_share() -> None:
    p, a = panel_all()
    a = a.set_index("t").sort_index()
    roll = a["llm_pro"].rolling(12, min_periods=6).sum() / a["llm_windows"].rolling(12, min_periods=6).sum()
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    fig.subplots_adjust(left=0.12, right=0.86, top=0.97, bottom=0.15)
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
    ax.set_yticklabels(["0 %", "25 %", "50 %", "75 %", "100 %"])
    ax.set_ylabel("Ausschnitte mit Haltung pro", fontsize=11)
    ax.set_xlabel("Jahr", fontsize=11)
    ax.tick_params(labelsize=11, length=3)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    fig.savefig(OUT / "fig_pro_share.svg", transparent=True)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    share_years(yearly_anomaly())
    series_rows()
    trends_spike()
    pro_share()


if __name__ == "__main__":
    main()
