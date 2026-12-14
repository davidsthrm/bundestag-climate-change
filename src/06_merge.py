"""Monthly panel: Bundestag attention per group, joined with temperature, Trends, disasters and heat deaths (#8).

Input : data/interim/sentences_relevant.parquet   (src/02_relevance.py)
        data/processed/temperature_monthly.csv    (src/04_temperature.py)
        data/processed/trends_monthly.csv         (src/05_trends.py)
        data/processed/disasters_monthly.csv      (src/04b_disasters.py)
        data/processed/heat_mortality_monthly.csv (src/04c_heat_mortality.py)
        data/interim/windows_stance.parquet       (src/03_stance.py)
        data/processed/predictions/<method>.csv   (for each method in panel_stance_methods that exists)
Output: data/processed/panel_monthly.csv
        one row per month x group (long): group_type all / party / side, group = all, a party in
        dashboard_parties, or Government parties / Opposition (party_in_government on the speech date)

Rules
- Attention (a) share = climate sentences / sentences (#3). energy / sceptic = sentences with the step-2
  flags (dashboard, robustness variant core + energy in #14).
- Attention (b) main_share = main-topic speeches / speeches (#3, PR #18); speech_share = speeches with
  at least one climate sentence / speeches, as on the dashboard (#8).
- Every month from start_date to end_date is present for every group. Months without sittings, and
  months in which a party has no speech, have empty counts and shares, not 0 (PR #19).
- Exogenous series are the same on every row of a month. heat_deaths_de starts in 2016-01.
- trends_break = 1 from trends_break_month on, spike = 1 in spike_months (config/settings.yaml).
- Stance per method in panel_stance_methods (H1b): <method>_windows = windows with a valid label,
  <method>_pro / _neutral / _contra = windows per label, <method>_pro_share = pro / windows. Windows are
  counted in the month and group of their speech; a month or group without windows stays empty.

python src/06_merge.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
SENTENCES = ROOT / "data" / "interim" / "sentences_relevant.parquet"
WINDOWS = ROOT / "data" / "interim" / "windows_stance.parquet"
PROCESSED = ROOT / "data" / "processed"
OUT = PROCESSED / "panel_monthly.csv"
SETTINGS = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))
COUNTS = ["sentences", "climate", "energy", "sceptic", "speeches", "climate_speeches", "main_topic"]


def need(name: str) -> Path:
    path = PROCESSED / name
    if not path.exists():
        raise SystemExit(f"{path.relative_to(ROOT)} missing. Run the step that writes it (see docstring).")
    return path


def attention(df: pd.DataFrame, speech: pd.DataFrame, key: str | None) -> pd.DataFrame:
    """Counts and shares per month (and key) from the sentence and the speech table."""
    by = ["month"] + ([key] if key else [])
    s = df.groupby(by).agg(sentences=("relevant", "size"), climate=("relevant", "sum"),
                           energy=("energy", "sum"), sceptic=("sceptic", "sum"))
    p = speech.groupby(by).agg(speeches=("climate", "size"), climate_speeches=("climate", "sum"),
                               main_topic=("main_topic", "sum"))
    return s.join(p)


def stance(panel: pd.DataFrame) -> pd.DataFrame:
    """Label counts and pro share per month x group for each method in panel_stance_methods."""
    win = pd.read_parquet(WINDOWS, columns=["window_id", "month", "party", "party_in_government"])
    win["side"] = win.party_in_government.map({True: "Government parties", False: "Opposition"})
    for m in SETTINGS["panel_stance_methods"]:
        f = PROCESSED / "predictions" / f"{m}.csv"
        if not f.exists():
            print(f"{f.relative_to(ROOT)} missing: no {m} columns")
            continue
        w = win.merge(pd.read_csv(f, usecols=["window_id", "label"]), on="window_id", how="left")
        w = w[w["label"].isin(["pro", "neutral", "contra"])]
        parts = [w.assign(group="all")] + [w.assign(group=w[k]) for k in ("party", "side")]
        c = (pd.concat(parts).dropna(subset=["group"]).groupby(["month", "group"])["label"].value_counts()
             .unstack(fill_value=0).reindex(columns=["pro", "neutral", "contra"], fill_value=0))
        c = c.add_prefix(f"{m}_").assign(**{f"{m}_windows": c.sum(axis=1)})
        c[f"{m}_pro_share"] = c[f"{m}_pro"] / c[f"{m}_windows"]
        panel = panel.merge(c.reset_index(), on=["month", "group"], how="left")
        for col in c.columns.drop(f"{m}_pro_share"):
            panel[col] = panel[col].astype("Int64")
    return panel


def main() -> None:
    cols = ["speech_id", "month", "party", "party_in_government", "relevant", "energy", "sceptic", "main_topic"]
    df = pd.read_parquet(SENTENCES, columns=cols)
    df["side"] = df.party_in_government.map({True: "Government parties", False: "Opposition"})
    speech = df.groupby("speech_id").agg(month=("month", "first"), party=("party", "first"),
                                         side=("side", "first"), climate=("relevant", "any"),
                                         main_topic=("main_topic", "first"))
    parties = SETTINGS["dashboard_parties"]

    start, end = SETTINGS["start_date"][:7], (SETTINGS["end_date"] or "9999-12")[:7]
    months = pd.period_range(start, end, freq="M").strftime("%Y-%m")
    parts = []
    for group_type, key, groups in (("all", None, ["all"]), ("party", "party", parties),
                                    ("side", "side", ["Government parties", "Opposition"])):
        a = attention(df, speech, key)
        if key is None:
            a = pd.concat({"all": a}, names=["group"]).swaplevel()
        grid = pd.MultiIndex.from_product([months, groups], names=["month", "group"])
        a = a.rename_axis(["month", "group"]).reindex(grid).reset_index()
        a.insert(1, "group_type", group_type)
        parts.append(a)
    panel = pd.concat(parts, ignore_index=True)
    panel[COUNTS] = panel[COUNTS].astype("Int64")
    panel["share"] = panel.climate / panel.sentences
    panel["main_share"] = panel.main_topic / panel.speeches
    panel["speech_share"] = panel.climate_speeches / panel.speeches

    temp = pd.read_csv(need("temperature_monthly.csv"))[["month", "temp_de", "anomaly_de", "anomaly_global"]]
    trends = pd.read_csv(need("trends_monthly.csv")).pivot_table(index="month", columns="term", values="index")
    disasters = pd.read_csv(need("disasters_monthly.csv"))
    heat = pd.read_csv(need("heat_mortality_monthly.csv"))[["month", "heat_deaths_de"]]
    exo = pd.DataFrame({"month": months})
    for frame in (temp, trends.reset_index(), disasters, heat):
        exo = exo.merge(frame, on="month", how="left")
    exo["trends_break"] = (exo.month >= SETTINGS["trends_break_month"]).astype(int)
    exo["spike"] = exo.month.isin(SETTINGS["spike_months"]).astype(int)

    panel = stance(panel.merge(exo, on="month", how="left")).sort_values(["month", "group_type", "group"])
    panel.to_csv(OUT, index=False)
    a = panel[panel.group_type == "all"]
    print(f"wrote {OUT.relative_to(ROOT)}: {len(panel)} rows ({len(months)} months x "
          f"{panel.group.nunique()} groups), {a.sentences.isna().sum()} months without sittings")


if __name__ == "__main__":
    main()
