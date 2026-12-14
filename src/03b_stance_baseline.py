"""Stance method 1 (#9): lexicon rule and TF-IDF + logistic regression, the baselines for #10, #11 and #13.

lexicon: contra if the window has a sceptic marker, else pro if it has a pro marker, else neutral
         (sceptic_markers, pro_markers in config/keywords_de.yaml; lowercased substring match).
tfidf  : TF-IDF of word and char n-grams + logistic regression, fit on the gold train split only;
         settings fixed in advance (stance_tfidf in config/settings.yaml), nothing tuned on the test split.
Party is never an input. Two checks for a party shortcut (party_words in config/keywords_de.yaml):
the top coefficients per class with a party-word flag, and the same model refit on texts with the
party words removed (tfidf_masked in the F1 table; no prediction file).

Input : data/interim/windows_stance.parquet, annotation/03_gold_final.csv
Output: data/processed/predictions/lexicon.csv, tfidf.csv (window_id, method, label; all windows)
        results/4_modeling/tables/03b_f1_test.csv (F1 per class and macro-F1 on the test split, incl. tfidf_masked)
        results/4_modeling/tables/03b_tfidf_top_features.csv (top coefficients per class, party-word flag)

python src/03b_stance_baseline.py
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import yaml
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.pipeline import FeatureUnion, Pipeline

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = ROOT / "data" / "interim" / "windows_stance.parquet"
GOLD = ROOT / "annotation" / "03_gold_final.csv"
PRED = ROOT / "data" / "processed" / "predictions"
TABLES = ROOT / "results" / "4_modeling" / "tables"
LABELS = ["pro", "neutral", "contra"]
KEYWORDS = yaml.safe_load((ROOT / "config" / "keywords_de.yaml").read_text(encoding="utf-8"))
S = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))["stance_tfidf"]
PARTY = re.compile("|".join(map(re.escape, sorted(KEYWORDS["party_words"], key=len, reverse=True))), re.IGNORECASE)


def has_any(text: pd.Series, terms: list[str]) -> pd.Series:
    return text.apply(lambda t: any(x in t for x in terms))


def lexicon(text: pd.Series) -> pd.Series:
    t = text.str.lower()
    label = pd.Series("neutral", index=text.index)
    label[has_any(t, KEYWORDS["pro_markers"])] = "pro"
    label[has_any(t, KEYWORDS["sceptic_markers"])] = "contra"  # a sceptic marker wins
    return label


def model() -> Pipeline:
    vec = dict(min_df=S["min_df"], sublinear_tf=True)
    features = FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=tuple(S["word_ngrams"]), **vec)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=tuple(S["char_ngrams"]), **vec)),
    ])
    clf = LogisticRegression(C=S["C"], class_weight=S["class_weight"], max_iter=2000)
    return Pipeline([("tfidf", features), ("clf", clf)])


def top_features(pipe: Pipeline) -> pd.DataFrame:
    """The top_features largest coefficients per class; party_word = the feature contains a party word."""
    names, coef = pipe["tfidf"].get_feature_names_out(), pipe["clf"].coef_
    rows = []
    for i, label in enumerate(pipe["clf"].classes_):
        for rank, j in enumerate(coef[i].argsort()[::-1][:S["top_features"]], 1):
            kind, feature = names[j].split("__", 1)
            rows.append({"label": label, "rank": rank, "kind": kind, "feature": feature,
                         "coef": round(coef[i, j], 4),
                         "party_word": any(p in feature for p in KEYWORDS["party_words"])})
    return pd.DataFrame(rows)


def main() -> None:
    win = pd.read_parquet(WINDOWS, columns=["window_id", "text"])
    gold = pd.read_csv(GOLD).merge(win, on="window_id", how="left", validate="1:1")
    assert gold["text"].notna().all(), "gold windows missing in windows_stance.parquet"
    train, test = gold[gold["split"] == "train"], gold[gold["split"] == "test"]
    pipe = model().fit(train["text"], train["label"])
    pred = {"lexicon": lexicon(win["text"]), "tfidf": pd.Series(pipe.predict(win["text"]), index=win.index)}
    masked = model().fit(train["text"].str.replace(PARTY, " ", regex=True), train["label"])
    y_masked = pd.Series(masked.predict(test["text"].str.replace(PARTY, " ", regex=True)), index=test["window_id"])

    PRED.mkdir(parents=True, exist_ok=True)
    TABLES.mkdir(parents=True, exist_ok=True)
    rows = []
    for method, label in {**pred, "tfidf_masked": None}.items():
        if label is None:  # party-shortcut check: test split only
            y = y_masked
        else:
            win[["window_id"]].assign(method=method, label=label).to_csv(PRED / f"{method}.csv", index=False)
            print(f"wrote {(PRED / f'{method}.csv').relative_to(ROOT)}:", label.value_counts().to_dict())
            y = label.set_axis(win["window_id"]).loc[test["window_id"]]
        f1 = f1_score(test["label"], y, labels=LABELS, average=None, zero_division=0)
        rows += [{"method": method, "class": c, "f1": round(f, 3), "n_test": int((test["label"] == c).sum())}
                 for c, f in zip(LABELS, f1)]
        rows.append({"method": method, "class": "macro", "f1": round(f1.mean(), 3), "n_test": len(test)})
    f1 = pd.DataFrame(rows)
    f1.to_csv(TABLES / "03b_f1_test.csv", index=False)
    top = top_features(pipe)
    top.to_csv(TABLES / "03b_tfidf_top_features.csv", index=False)
    print(f"train {len(train)}, test {len(test)} windows\n" + f1.to_string(index=False))
    print("party words among the top features:", top[top["party_word"]][["label", "rank", "feature"]].to_dict("records"))


if __name__ == "__main__":
    main()
