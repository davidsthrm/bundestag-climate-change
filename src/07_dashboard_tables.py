"""Aggregate tables for the dashboard (viz/ and the GitHub Pages site, #31), from steps 2, 4 and 5.

Climate relevance, energy and sceptic flags are the ones of src/02_relevance.py (provisional, see
results/3_data_preparation/README.md). Aggregates only: no sentence text, no speaker names, no EM-DAT.

Input : data/interim/sentences_relevant.parquet   (src/02_relevance.py)
        data/processed/temperature_monthly.csv    (src/04_temperature.py)
        data/processed/trends_monthly.csv         (src/05_trends.py)
Output: results/2_data_understanding/tables/07_monthly.csv, 07_correlations.csv, 07_party_year.csv,
        07_party_total.csv, 07_gov_year.csv, 07_lp.csv, 07_role.csv, 07_keywords_year.csv

python src/07_dashboard_tables.py
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
rel = importlib.import_module("02_relevance")  # normalise(), any_of(), SETTINGS, KEYWORDS

SENTENCES = ROOT / "data" / "interim" / "sentences_relevant.parquet"
TEMP = ROOT / "data" / "processed" / "temperature_monthly.csv"
TRENDS = ROOT / "data" / "processed" / "trends_monthly.csv"
TABLES = ROOT / "results" / "2_data_understanding" / "tables"
S, KEYWORDS = rel.SETTINGS, rel.KEYWORDS
WIN, WIN_MIN = S["dashboard_rolling_months"], S["dashboard_rolling_min"]
GROUPS = ("core", "energy", "sceptic_markers")


def share(df: pd.DataFrame) -> pd.DataFrame:
    df["share"] = df["climate"] / df["sentences"]
    return df


def save(df: pd.DataFrame, name: str) -> None:
    path = TABLES / f"07_{name}.csv"
    df.round(5).to_csv(path, index=False)
    print(f"wrote {path.relative_to(ROOT)} ({len(df)} rows)")


def main() -> None:
    cols = ["speech_id", "month", "lp", "role", "party", "party_in_government",
            "relevant", "energy", "sceptic", "main_topic"]
    df = pd.read_parquet(SENTENCES, columns=cols).rename(columns={"relevant": "climate"})
    df["year"] = df["month"].str[:4].astype(int)
    print(f"{len(df):,} sentences, {df.climate.sum():,} climate, {df.energy.sum():,} energy, "
          f"{df.sceptic.sum():,} sceptic")

    # ---- monthly Bundestag series (months without sittings stay empty)
    start, end = S["start_date"][:7], (S["end_date"] or "9999-12")[:7]
    months = pd.period_range(start, end, freq="M").strftime("%Y-%m")
    m = df.groupby("month").agg(sentences=("climate", "size"), climate=("climate", "sum"),
                                energy=("energy", "sum"), sceptic=("sceptic", "sum"),
                                speeches=("speech_id", "nunique"))
    speech = df.groupby(["month", "speech_id"]).agg(climate=("climate", "any"), main=("main_topic", "first"))
    m = m.join(speech.groupby("month").agg(climate_speeches=("climate", "sum"), main_topic=("main", "sum")))
    m = m.reindex(months)
    m["share"] = m.climate / m.sentences
    m["speech_share"] = m.climate_speeches / m.speeches
    roll = m[["climate", "sentences"]].fillna(0).rolling(WIN, min_periods=WIN_MIN).sum()
    m["share_12m"] = roll.climate / roll.sentences.replace(0, np.nan)

    temp = pd.read_csv(TEMP).set_index("month").reindex(months)
    trends = pd.read_csv(TRENDS).pivot_table(index="month", columns="term", values="index").reindex(months)
    for frame, columns in ((temp, ["anomaly_de", "anomaly_global"]), (trends, list(trends.columns))):
        for c in columns:
            frame[c + "_12m"] = frame[c].rolling(WIN, min_periods=WIN_MIN).mean()
    monthly = pd.concat([m, temp, trends], axis=1).rename_axis("month").reset_index()
    for c in ["sentences", "climate", "energy", "sceptic", "speeches", "climate_speeches", "main_topic"]:
        monthly[c] = monthly[c].astype("Int64")
    save(monthly, "monthly")

    # ---- correlations (monthly values; months without sittings drop out)
    sig = monthly.set_index("month")
    targets = {"Climate sentence share": "share", "Climate speech share": "speech_share"}
    drivers = {f"Trends: {t}": t for t in ["Klimawandel", "Klimaschutz", "Klima", "Hitzewelle"]}
    drivers |= {"Temp. anomaly DE": "anomaly_de", "Temp. anomaly global": "anomaly_global"}
    corr = []
    for tname, t in targets.items():
        for dname, d in drivers.items():
            row = {"target": tname, "driver": dname}
            for lag in S["dashboard_corr_lags"]:
                row[f"lag{lag}"] = sig[t].astype(float).corr(sig[d].shift(lag))
            # smoothed series: rolling windows overlap, so this r looks stronger than it is
            row["lag0_12m"] = sig["share_12m"].corr(sig[d + "_12m"]) if t == "share" else None
            corr.append(row)
    save(pd.DataFrame(corr), "correlations")

    # ---- parties, government/opposition, Bundestag terms, roles
    parties = S["dashboard_parties"]
    pdf = df[df.party.isin(parties)]
    party_year = share(pdf.groupby(["party", "year"]).agg(
        sentences=("climate", "size"), climate=("climate", "sum"), sceptic=("sceptic", "sum")).reset_index())
    save(party_year[party_year.sentences >= S["dashboard_min_party_year_sentences"]], "party_year")
    party_total = share(pdf.groupby("party").agg(
        sentences=("climate", "size"), climate=("climate", "sum"), sceptic=("sceptic", "sum"),
        speeches=("speech_id", "nunique")).reindex(parties).reset_index())
    party_total["sceptic_per_1000_climate"] = 1000 * party_total.sceptic / party_total.climate
    save(party_total, "party_total")

    gov = df.dropna(subset=["party_in_government"])
    side = np.where(gov.party_in_government.astype(bool), "Government parties", "Opposition")
    save(share(gov.groupby([side, "year"]).agg(sentences=("climate", "size"), climate=("climate", "sum"))
               .rename_axis(["side", "year"]).reset_index()), "gov_year")
    save(share(df.groupby("lp").agg(sentences=("climate", "size"), climate=("climate", "sum"),
                                    speeches=("speech_id", "nunique"), first=("month", "min"),
                                    last=("month", "max")).reset_index()), "lp")
    save(share(df.groupby("role").agg(sentences=("climate", "size"), climate=("climate", "sum"))
               .reset_index()), "role")

    # ---- keyword hits per year (sentence counts; one sentence can contain several terms).
    # A term hit implies one of the three flags, so only flagged sentences need their text.
    all_years = range(df.year.min(), df.year.max() + 1)
    del df
    flags = [[(c, "==", True)] for c in ("relevant", "energy", "sceptic")]  # OR of the three
    hits = pd.read_parquet(SENTENCES, columns=["month", "text"], filters=flags)
    norm, years = rel.normalise(hits["text"]), hits["month"].str[:4].astype(int)
    kw = []
    for group in GROUPS:  # every term x year, zeros included, so the term lists can be read back
        for term in KEYWORDS[group]:
            n = years[norm.str.contains(term.lower(), regex=False)].value_counts()
            kw += [{"term": term, "group": group, "year": y, "n": int(n.get(y, 0))} for y in all_years]
    save(pd.DataFrame(kw), "keywords_year")


if __name__ == "__main__":
    main()
