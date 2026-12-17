"""Figures with axes and axis titles for the talk deck slides/presentation_fd.md (copy of presentation_ds.md).

Run from the repo root: python slides/make_figures_fd.py
Input, colours and helpers as in slides/make_figures.py (imported, not changed).
Output: slides/img/fd/fig_share_years.svg, fig_series.svg, fig_trends_spike.svg, fig_pro_share.svg
The pro-share figure needs stance columns that panel_monthly.csv does not have on every machine, so
fig_pro_share.svg is a copy of img/fig_pro_share.svg with the font fallback only; the deck adds its axis titles in HTML.
SVGs embedded as <img> cannot use the page's fonts: without IBM Plex Sans installed the browser fell back to a
serif font, so every SVG gets a sans-serif fallback list.
The figures in slides/img/ for presentation_ds.md stay unchanged.
"""
from make_figures import BUNDESTAG, GRID, INK, INK_2, ROOT, stripe_color, yearly_anomaly  # sets Agg and rcParams

import re  # noqa: E402

import matplotlib.dates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402
import pandas as pd  # noqa: E402

OUT = ROOT / "slides" / "img" / "fd"
PLEX = "font-family: 'IBM Plex Sans'"
FONTS = "font-family: 'IBM Plex Sans', 'Helvetica Neue', Arial, sans-serif"


def save(fig, name: str) -> None:
    fig.savefig(OUT / name, transparent=True)
    plt.close(fig)
    path = OUT / name
    path.write_text(path.read_text(encoding="utf-8").replace(PLEX, FONTS), encoding="utf-8")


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
    save(fig, "fig_share_years.svg")
    print("share per year:", share.round(2).to_dict())


def series_rows() -> None:
    p, a = panel_all()
    # (column, title with unit, colour, kind, factor, y ticks)
    rows = [("share", "Bundestag: Klima-Sätze an allen Sätzen, in %", BUNDESTAG, "line", 100, (0, 2, 4)),
            ("anomaly_global", "Temperatur weltweit: Abweichung in °C (GISTEMP)", "#d7301f", "line", 1, (0, 0.5, 1)),
            ("anomaly_de", "Temperatur Deutschland: Abweichung in °C (DWD)", "#8f1d12", "line", 1, (-5, 0, 5)),
            ("events_global", "Wetterkatastrophen weltweit: Anzahl je Monat (EM-DAT)", "#1b9e77", "bar", 1, (0, 25, 50)),
            ("Klimawandel", "Google-Suchen „Klimawandel“: Index 0–100", "#d99a00", "line", 1, (0, 50, 100))]
    fig, axes = plt.subplots(len(rows), 1, figsize=(7.6, 4.6), sharex=True)
    fig.subplots_adjust(left=0.07, right=0.99, top=0.95, bottom=0.11, hspace=0.85)
    for ax, (col, label, color, kind, factor, ticks) in zip(axes, rows):
        y = a[col] * factor
        if kind == "bar":
            ax.bar(a["t"], y, width=25, color=color, lw=0)
        else:
            ax.plot(a["t"], y, color=color, lw=1.6)
        ax.set_yticks(ticks)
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
    save(fig, "fig_series.svg")
    print("series months:", len(a))


def trends_spike() -> None:
    p, a = panel_all()
    fig, ax = plt.subplots(figsize=(4.6, 2.7))
    fig.subplots_adjust(left=0.19, right=0.98, top=0.92, bottom=0.25)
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
    save(fig, "fig_trends_spike.svg")


# Party colours for the pro-share lines; the plot order in make_figures.pro_share() is
# CDU/CSU, SPD, GRÜNE, DIE LINKE, FDP, AfD (line2d_17 .. line2d_22), then all parties (line2d_23).
PARTY_LINES = {"line2d_17": "#111111", "line2d_18": "#e3000f", "line2d_19": "#46962b",
               "line2d_20": "#be3075", "line2d_21": "#d4b000", "line2d_22": "#009ee0"}
ALL_PARTIES = "#5b4bc4"
FADED = 0.35  # opacity of the party lines except AfD


def pro_share_copy() -> None:
    """Copy of img/fig_pro_share.svg with the font fallback and party colours instead of grey / red;
    all parties but AfD are faded.
    The thick line of all parties becomes Bundestag purple, so it does not clash with CDU/CSU black;
    the label "übrige Fraktionen" is dropped (the slide has a colour legend)."""
    svg =(ROOT / "slides" / "img" / "fig_pro_share.svg").read_text(encoding="utf-8").replace(PLEX, FONTS)
    for gid, colour in PARTY_LINES.items():
        fade = "" if gid == "line2d_22" else f"stroke-opacity: {FADED}; "  # AfD stays strong
        svg, n = re.subn(rf'(<g id="{gid}">.*?)stroke: #[0-9a-f]{{6}}', rf'\g<1>{fade}stroke: {colour}', svg, count=1, flags=re.S)
        assert n == 1, gid
    svg, n = re.subn(r'(<g id="line2d_23">.*?stroke: )#111111', rf'\g<1>{ALL_PARTIES}', svg, count=1, flags=re.S)
    assert n == 1
    svg, n = re.subn(r'(<g id="text_12">.*?fill: )#b2182b', r'\g<1>#009ee0', svg, count=1, flags=re.S)  # "AfD"
    assert n == 1
    svg, n = re.subn(r'(<g id="text_15">.*?fill: )#111111', rf'\g<1>{ALL_PARTIES}', svg, count=1, flags=re.S)  # "alle"
    assert n == 1
    svg, n = re.subn(r'\s*<g id="text_14">.*?</g>', '', svg, count=1, flags=re.S)  # "übrige Fraktionen"
    assert n == 1
    (OUT / "fig_pro_share.svg").write_text(svg, encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    share_years(yearly_anomaly())
    series_rows()
    trends_spike()
    pro_share_copy()


if __name__ == "__main__":
    main()
