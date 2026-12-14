"""H2, heat deaths: descriptive weekly event study, RKI heat weeks vs. parliamentary attention (#12, #26).

Descriptive only, not a predictor in any model (docs/dev.md, H2; PR #27).

Input : data/interim/sentences_relevant.parquet          (src/02_relevance.py)
        data/raw/heat/rki_hitzemortalitaet_weekly.csv    (RKI weekly report, summer weeks 15-40, 2016-2026)
Output: results/4_modeling/tables/08b_heat_events.csv     (one row per heat episode)
        results/4_modeling/tables/08b_attention_weekly.csv (attention per sitting week, 2016 on)
        results/4_modeling/figures/08b_heat_weekly.png

Rules (values in config/settings.yaml)
- Weekly attention = climate-relevant sentences / sentences per ISO week; weeks without sittings have
  no value.
- Heat week = week the RKI classifies as hot (Wochen_Einordnung "heiß"). Consecutive heat weeks form
  one episode. Heat deaths of an episode = RKI model "mit" minus "ohne Hitze", summed over the episode
  weeks and heat_event_lag_weeks weeks after it (heat kills with a delay, docs/context/data.md).
- Per episode: attention in the last heat_event_sitting_weeks sitting weeks before the episode and in
  the first heat_event_sitting_weeks sitting weeks after it, and the weeks until parliament sits again
  (heat weeks often fall into the summer recess).

python src/08b_heat_events.py
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
SENTENCES = ROOT / "data" / "interim" / "sentences_relevant.parquet"
RKI = ROOT / "data" / "raw" / "heat" / "rki_hitzemortalitaet_weekly.csv"
TABLES = ROOT / "results" / "4_modeling" / "tables"
FIGURES = ROOT / "results" / "4_modeling" / "figures"
S = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))
HOT = "heiß"  # RKI label of a hot week


def monday(year: int, week: int) -> pd.Timestamp:
    return pd.Timestamp(date.fromisocalendar(int(year), int(week), 1))


def weekly_attention(df: pd.DataFrame) -> pd.DataFrame:
    """Sentences and climate sentences per ISO week (only weeks with sittings)."""
    iso = pd.to_datetime(df["date"]).dt.isocalendar()
    w = df.assign(year=iso["year"], week=iso["week"]).groupby(["year", "week"]).agg(
        sentences=("relevant", "size"), climate=("relevant", "sum")).reset_index()
    w["share"] = w["climate"] / w["sentences"]
    w["monday"] = [monday(y, k) for y, k in zip(w["year"], w["week"])]
    return w.sort_values("monday").reset_index(drop=True)


def heat_weeks(raw: pd.DataFrame) -> pd.DataFrame:
    """One row per modelled week: heat deaths (mit - ohne Hitze) and whether the RKI calls it hot."""
    raw = raw.dropna(subset=["Modell_Punktschätzer"])
    w = raw.pivot_table(index=["Jahr", "Woche"], columns="Modell", values="Modell_Punktschätzer").reset_index()
    w["heat_deaths"] = w["Modell mit Hitze"] - w["Modell ohne Hitze"]
    hot = raw.groupby(["Jahr", "Woche"])["Wochen_Einordnung"].first().eq(HOT).rename("hot").reset_index()
    w = w.merge(hot, on=["Jahr", "Woche"])
    w["monday"] = [monday(y, k) for y, k in zip(w["Jahr"], w["Woche"])]
    return w.sort_values("monday").reset_index(drop=True)[["monday", "heat_deaths", "hot"]]


def episodes(heat: pd.DataFrame, att: pd.DataFrame) -> pd.DataFrame:
    k, lag = S["heat_event_sitting_weeks"], S["heat_event_lag_weeks"]
    week = pd.Timedelta(weeks=1)
    hot = heat[heat["hot"]].copy()
    hot["episode"] = (hot["monday"].diff() != week).cumsum()  # consecutive hot weeks = one episode
    rows = []
    for _, e in hot.groupby("episode"):
        start, end = e["monday"].min(), e["monday"].max()
        deaths = heat.loc[heat["monday"].between(start, end + lag * week), "heat_deaths"].sum()
        before = att[att["monday"] < start].tail(k)
        after = att[att["monday"] > end].head(k)
        share = lambda w: w["climate"].sum() / w["sentences"].sum() if len(w) else float("nan")
        rows.append({
            "start": start.date(), "iso_week": f"{start.isocalendar().year}-W{start.isocalendar().week:02d}",
            "hot_weeks": len(e), "heat_deaths": round(deaths), "share_before": share(before),
            "share_after": share(after), "change": share(after) - share(before),
            "weeks_until_sitting": (after["monday"].iloc[0] - end).days // 7 if len(after) else None})
    return pd.DataFrame(rows)


def figure(att: pd.DataFrame, heat: pd.DataFrame) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import plot_style as ps
    ps.apply()
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 3.5))
    ax.plot(att["monday"], att["share"] * 100, ".", ms=3, color=ps.C["bundestag"], label="climate share per sitting week (%)")
    for m in heat.loc[heat["hot"], "monday"]:
        ax.axvspan(m, m + pd.Timedelta(weeks=1), color=ps.C["temperature"], alpha=0.3, lw=0)
    ax.set_title("Climate share of Bundestag sentences per sitting week; RKI heat weeks in red", fontsize=9, loc="left")
    ax.tick_params(labelsize=8)
    fig.tight_layout()
    fig.savefig(FIGURES / "08b_heat_weekly.png", dpi=150)
    plt.close(fig)


def main() -> None:
    for path in (SENTENCES, RKI):
        if not path.exists():
            raise SystemExit(f"{path.relative_to(ROOT)} missing (see the docstring for the step that writes it).")
    heat = heat_weeks(pd.read_csv(RKI, sep=";", decimal=",", na_values="NA"))
    att = weekly_attention(pd.read_parquet(SENTENCES, columns=["date", "relevant"]))
    att = att[att["monday"] >= heat["monday"].min() - pd.Timedelta(weeks=26)].reset_index(drop=True)
    ev = episodes(heat, att)
    TABLES.mkdir(parents=True, exist_ok=True)
    att.drop(columns="monday").to_csv(TABLES / "08b_attention_weekly.csv", index=False)
    ev.to_csv(TABLES / "08b_heat_events.csv", index=False)
    figure(att, heat)
    print(ev.round(4).to_string(index=False))
    print(f"{len(ev)} heat episodes; wrote {TABLES.relative_to(ROOT)}/08b_*.csv and "
          f"{FIGURES.relative_to(ROOT)}/08b_heat_weekly.png")


if __name__ == "__main__":
    main()
