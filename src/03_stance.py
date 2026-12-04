"""Stance per window: pro climate action / neutral / contra.

Part 1 (#32): build the windows. Part 2 (classification) comes later; every method writes
data/processed/predictions/<method>.csv (window_id, method, label), see docs/context/data.md.

Window rules (docs/context/decisions.md, "Units of analysis"; values in config/settings.yaml):
- hit sentence ± stance_context_window sentences of the same speech. Positions count speech
  sentences only, ordered by seq_no (interjections are not in sentences.parquet).
- Windows are merged only if they share a sentence; adjacent windows stay apart.
- Merged windows longer than stance_max_window are split into ceil(n / max) chunks of nearly
  equal length, larger first (9 -> 5 + 4, not 7 + 2), so every chunk keeps a hit sentence.
- window_id = <speech_id>_<seq_no of the first sentence>.

Input : data/interim/sentences_relevant.parquet
Output: data/interim/windows_stance.parquet
        results/3_data_preparation/tables/03_windows_party_lp.csv

python src/03_stance.py
"""
from __future__ import annotations

import math
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data" / "interim" / "sentences_relevant.parquet"
OUT = ROOT / "data" / "interim" / "windows_stance.parquet"
TABLES = ROOT / "results" / "3_data_preparation" / "tables"
SETTINGS = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))
CONTEXT, MAX = SETTINGS["stance_context_window"], SETTINGS["stance_max_window"]
SPEECH = ["speech_id", "date", "month", "lp", "party", "party_in_government", "role", "main_topic"]
COLS = SPEECH + ["seq_no", "text", "relevant", "matched", "energy", "sceptic"]


def spans(hits: list[int], n: int) -> list[tuple[int, int]]:
    """(first, last) positions of the windows of one speech with n sentences and sorted hit positions."""
    merged: list[list[int]] = []
    for p in hits:
        a, b = max(0, p - CONTEXT), min(n - 1, p + CONTEXT)
        if merged and a <= merged[-1][1]:  # shares a sentence with the previous window
            merged[-1][1] = b
        else:
            merged.append([a, b])
    out = []
    for a, b in merged:
        k = math.ceil((b - a + 1) / MAX)
        base, extra = divmod(b - a + 1, k)
        for i in range(k):  # the first `extra` chunks get one sentence more
            size = base + (i < extra)
            out.append((a, a + size - 1))
            a += size
    return out


def build(df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["speech_hits"] > 0].sort_values(["speech_id", "seq_no"])
    rows = []
    for sid, s in df.groupby("speech_id", sort=False):
        head = s.iloc[0]
        hits = [i for i, r in enumerate(s["relevant"].to_numpy()) if r]
        for a, b in spans(hits, len(s)):
            w = s.iloc[a:b + 1]
            h = w[w["relevant"]]
            assert len(h), f"window without hit sentence: {sid}, positions {a}-{b}"
            rows.append({
                "window_id": f"{sid}_{w['seq_no'].iloc[0]}",
                **{c: head[c] for c in SPEECH if c != "main_topic"},
                "seq_from": w["seq_no"].iloc[0], "seq_to": w["seq_no"].iloc[-1],
                "n_sentences": len(w), "n_hits": len(h),
                "hit_seq": ";".join(map(str, h["seq_no"])),
                "text": " ".join(w["text"]),
                "matched": ";".join(sorted({t for m in h["matched"] for t in m.split(";")})),
                "energy": bool(w["energy"].any()), "sceptic": bool(w["sceptic"].any()),
                "main_topic": bool(head["main_topic"]),
            })
    win = pd.DataFrame(rows)
    assert win["window_id"].is_unique
    assert win["n_hits"].sum() == df["relevant"].sum(), "every hit sentence is in exactly one window"
    assert win["n_sentences"].max() <= MAX
    return win


def table(win: pd.DataFrame) -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    t = (win.groupby(["party", "lp"], dropna=False)
         .agg(n_windows=("window_id", "size"), n_hits=("n_hits", "sum"),
              mean_sentences=("n_sentences", "mean"), n_sceptic=("sceptic", "sum"))
         .round(2).reset_index())
    t.to_csv(TABLES / "03_windows_party_lp.csv", index=False)


def main() -> None:
    df = pd.read_parquet(IN, columns=COLS + ["speech_hits"])
    print(f"read {IN.relative_to(ROOT)}: {len(df):,} sentences, {df['relevant'].sum():,} relevant")
    win = build(df)
    win.to_parquet(OUT, index=False)
    table(win)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(win):,} windows in {win['speech_id'].nunique():,} speeches, "
          f"{win['n_sentences'].sum():,} sentences")
    print("sentences per window:", win["n_sentences"].value_counts().sort_index().to_dict())
    print("windows per lp:", win.groupby("lp").size().to_dict())


if __name__ == "__main__":
    main()
