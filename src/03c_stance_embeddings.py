"""Stance method 2 (#10): sentence embeddings + logistic regression.

Models, prompts and classifier settings: stance_embeddings in config/settings.yaml. The models are
chosen before any result (rule in docs/context/methods.md); the first one is the main method, the
others are a sensitivity check. The classifier is fit on the gold train split only, nothing is tuned.
Party is never an input: the 200 gold windows are embedded a second time with the party words removed
(party_words in config/keywords_de.yaml) and the classifier is refit on those (<model>_masked).

Input : data/interim/windows_stance.parquet, annotation/03_gold_final.csv
Output: data/interim/embeddings/<model>.npy, <model>_masked.npy, <model>.json (runtime) (--embed)
        data/processed/predictions/embeddings.csv (main model; window_id, method, label; all windows)
        results/4_modeling/tables/03c_f1_test.csv (F1 per class and macro-F1 on the test split, per model)
        results/4_modeling/tables/03c_runtime.csv (embedding runtime per model)

python src/03c_stance_embeddings.py --embed   # embed all windows with every model (long; skips models already done)
python src/03c_stance_embeddings.py           # classifier, predictions and tables from the stored embeddings
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = ROOT / "data" / "interim" / "windows_stance.parquet"
GOLD = ROOT / "annotation" / "03_gold_final.csv"
EMB = ROOT / "data" / "interim" / "embeddings"
PRED = ROOT / "data" / "processed" / "predictions"
TABLES = ROOT / "results" / "4_modeling" / "tables"
LABELS = ["pro", "neutral", "contra"]
KEYWORDS = yaml.safe_load((ROOT / "config" / "keywords_de.yaml").read_text(encoding="utf-8"))
S = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))["stance_embeddings"]
PARTY = re.compile("|".join(map(re.escape, sorted(KEYWORDS["party_words"], key=len, reverse=True))), re.IGNORECASE)


def slug(model: str) -> str:
    return model.split("/")[-1]


def windows() -> tuple[pd.DataFrame, pd.DataFrame]:
    win = pd.read_parquet(WINDOWS, columns=["window_id", "text"])
    gold = pd.read_csv(GOLD).merge(win, on="window_id", how="left", validate="1:1")
    assert gold["text"].notna().all(), "gold windows missing in windows_stance.parquet"
    return win, gold


def embed() -> None:
    import torch
    from sentence_transformers import SentenceTransformer
    win, gold = windows()
    EMB.mkdir(parents=True, exist_ok=True)
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    for m in reversed(S["models"]):  # smallest last in the config, so it runs first
        out = EMB / f"{slug(m['name'])}.npy"
        if out.exists():
            print(f"skip {m['name']}: {out.relative_to(ROOT)} exists")
            continue
        t0 = time.time()
        model = SentenceTransformer(m["name"], device=device, model_kwargs={"torch_dtype": torch.float16})
        model.max_seq_length = S["max_seq_length"]
        enc = dict(prompt=m["prompt"], batch_size=m["batch_size"], normalize_embeddings=True,
                   convert_to_numpy=True, show_progress_bar=True)
        x = model.encode(win["text"].tolist(), **enc).astype(np.float32)
        seconds = time.time() - t0
        masked = model.encode(gold["text"].str.replace(PARTY, " ", regex=True).tolist(), **enc).astype(np.float32)
        np.save(EMB / f"{slug(m['name'])}_masked.npy", masked)
        np.save(out, x)  # written last: its presence marks the model as done
        (EMB / f"{slug(m['name'])}.json").write_text(json.dumps(
            {"model": m["name"], "device": device, "n_windows": len(win), "seconds": round(seconds)}))
        print(f"{m['name']}: {len(win):,} windows in {seconds / 60:.1f} min on {device}", flush=True)
        del model
        if device == "mps":
            torch.mps.empty_cache()


def classifier() -> LogisticRegression:
    return LogisticRegression(C=S["C"], class_weight=S["class_weight"], max_iter=5000)


def evaluate() -> None:
    win, gold = windows()
    pos = pd.Series(np.arange(len(win)), index=win["window_id"])
    tr, te = (gold["split"] == "train").to_numpy(), (gold["split"] == "test").to_numpy()
    rows, runtime, main = [], [], None
    for m in S["models"]:
        name = slug(m["name"])
        if not (EMB / f"{name}.npy").exists():
            print(f"missing embeddings for {m['name']}: run --embed first")
            continue
        x = np.load(EMB / f"{name}.npy")
        xg = x[pos.loc[gold["window_id"]].to_numpy()]
        clf = classifier().fit(xg[tr], gold["label"][tr])
        masked = np.load(EMB / f"{name}_masked.npy")
        clf_masked = classifier().fit(masked[tr], gold["label"][tr])
        for method, y in [(name, clf.predict(xg[te])), (f"{name}_masked", clf_masked.predict(masked[te]))]:
            f1 = f1_score(gold["label"][te], y, labels=LABELS, average=None, zero_division=0)
            rows += [{"model": method, "class": c, "f1": round(f, 3), "n_test": int((gold["label"][te] == c).sum())}
                     for c, f in zip(LABELS, f1)]
            rows.append({"model": method, "class": "macro", "f1": round(f1.mean(), 3), "n_test": int(te.sum())})
        runtime.append(json.loads((EMB / f"{name}.json").read_text()))
        if main is None:  # main model = first in the config with embeddings: predictions for all windows
            main = m["name"]
            PRED.mkdir(parents=True, exist_ok=True)
            label = clf.predict(x)
            win[["window_id"]].assign(method="embeddings", label=label).to_csv(PRED / "embeddings.csv", index=False)
            print(f"wrote {(PRED / 'embeddings.csv').relative_to(ROOT)} ({m['name']}):",
                  pd.Series(label).value_counts().to_dict())
    TABLES.mkdir(parents=True, exist_ok=True)
    f1 = pd.DataFrame(rows)
    f1.to_csv(TABLES / "03c_f1_test.csv", index=False)
    pd.DataFrame(runtime).to_csv(TABLES / "03c_runtime.csv", index=False)
    print(f1.to_string(index=False))


if __name__ == "__main__":
    embed() if "--embed" in sys.argv else evaluate()
