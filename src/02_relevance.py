"""Flag climate-relevant sentences with config/keywords_de.yaml (attention_unit in settings.yaml).
Also flags speeches with climate as main topic (main_topic_threshold, main_topic_min_hits).

Matching: text lowercased, "co 2" / "co₂" -> "co2", then substring match of the core terms, so
compounds match (klimaschutz -> Klimaschutzgesetz); terms in whole_word only as whole words.
Every word starting with "klima" also counts (klima_prefix, minus its exclude list, plus its also
list). The bare word "Klima"/"Klimas" and "Klima- und ..." count unless the sentence has a phrase
from klima_plain.exclude. Energy terms and sceptic markers are flags only, not relevant on their own.

Input : data/interim/sentences.parquet
Output: data/interim/sentences_relevant.parquet  (all sentences + flags + speech-level columns)
        results/3_data_preparation/tables/02_counts_month_party.csv
        results/3_data_preparation/tables/02_keyword_hits.csv
        results/3_data_preparation/tables/02_klima_words.csv    (every word containing "klima", with counts)
        annotation/02_relevance_check_2.csv  (second check sample, only with --sample or if missing;
                                             the first one, 02_relevance_check.csv, comes from commit e94dcf3)
        annotation/02_relevance_check_2_blind.csv  (blind view for the human annotator, only with --blind)

python src/02_relevance.py                # flag and write the tables
python src/02_relevance.py --sample       # also (re)write the second check sample
python src/02_relevance.py --blind        # blind view of the second check sample (id, text, is_climate)
python src/02_relevance.py --summarise    # precision/recall from a marked check sample (default round 1;
python src/02_relevance.py --summarise 2  #   round 2: human labels from the blind file, plus kappa vs. is_climate_claude
                                          #   and the recall estimate, 02_relevance_check_2_recall.csv)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd
import yaml
from statsmodels.stats.proportion import proportion_confint

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data" / "interim" / "sentences.parquet"
OUT = ROOT / "data" / "interim" / "sentences_relevant.parquet"
TABLES = ROOT / "results" / "3_data_preparation" / "tables"
CHECKS = {"1": ROOT / "annotation" / "02_relevance_check.csv", "2": ROOT / "annotation" / "02_relevance_check_2.csv"}
BLIND = ROOT / "annotation" / "02_relevance_check_2_blind.csv"
SETTINGS = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))
KEYWORDS = yaml.safe_load((ROOT / "config" / "keywords_de.yaml").read_text(encoding="utf-8"))

KLIMA_PLAIN = re.compile(r"\bklimas?\b|\bklima-\s")
KLIMA_WORD = re.compile(r"\b[\w-]*klima[\w-]*")
BARE = {"klima", "klimas"}
PREFIX_EXCLUDE = tuple(KEYWORDS["klima_prefix"]["exclude"])
RECALL_KINDS = ("nonhit", "recall")  # kind prefixes of check-sample rows that are not flagged


def any_of(terms: list[str]) -> re.Pattern:
    return re.compile("|".join(re.escape(t) for t in terms))


def term_pattern(term: str) -> str:
    return rf"\b{re.escape(term)}\b" if term in KEYWORDS["whole_word"] else re.escape(term)


CORE = re.compile("|".join(term_pattern(t) for t in KEYWORDS["core"]))


def normalise(text: pd.Series) -> pd.Series:
    return text.str.lower().str.replace(r"\bco\s?[2₂]", "co2", regex=True)


def word_rule(word: str) -> str:
    """How the klima rules treat one word that contains "klima" (parts of hyphenated words count
    as words: eu-klimafonds -> klimafonds). Words with a core term are flagged through core anyway."""
    w = word.strip("-")
    if w in BARE:
        return "bare (klima_plain rule)"
    if CORE.search(w):
        return "core"
    parts = [p for p in w.split("-") if p.startswith("klima") and p not in BARE]
    if parts:
        return "prefix" if any(not p.startswith(PREFIX_EXCLUDE) for p in parts) else "excluded prefix"
    if any(a in w for a in KEYWORDS["klima_prefix"]["also"]):
        return "also"
    # klima-cop, eu-klima: the part "klima" is a bare word, so the sentence-level plain rule applies
    return "bare (klima_plain rule)" if any(p in BARE for p in w.split("-")) else "not counted"


def flag(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    norm = normalise(df["text"])
    words = norm[norm.str.contains("klima", regex=False)].str.findall(KLIMA_WORD)
    prefix_words = words.map(lambda ws: sorted({w.strip("-") for w in ws if word_rule(w) == "prefix"}))
    prefix = (prefix_words.str.len() > 0).reindex(df.index, fill_value=False)
    prefix |= norm.str.contains(any_of(KEYWORDS["klima_prefix"]["also"]))
    core = norm.str.contains(CORE)
    plain = (norm.str.contains(KLIMA_PLAIN)
             & ~norm.str.contains(any_of(KEYWORDS["klima_plain"]["exclude"])))
    df["relevant"] = core | prefix | plain
    df["hit_klima_prefix"] = prefix & ~core
    df["hit_klima_plain"] = plain & ~core & ~prefix
    df["energy"] = norm.str.contains(any_of(KEYWORDS["energy"]))
    df["sceptic"] = norm.str.contains(any_of(KEYWORDS["sceptic_markers"]))
    df["matched"] = None
    df.loc[core, "matched"] = norm[core].str.findall(CORE).map(lambda m: ";".join(sorted(set(m))))
    pre = df.index[df["hit_klima_prefix"]]
    df.loc[pre, "matched"] = [";".join(prefix_words.get(i, [])) or "klima_prefix.also" for i in pre]
    df.loc[df["hit_klima_plain"], "matched"] = "klima"

    speech = df.groupby("speech_id")["relevant"].agg(speech_n="size", speech_hits="sum")
    speech["speech_share"] = speech["speech_hits"] / speech["speech_n"]
    speech["main_topic"] = ((speech["speech_share"] >= SETTINGS["main_topic_threshold"])
                            & (speech["speech_hits"] >= SETTINGS["main_topic_min_hits"]))
    return df.join(speech, on="speech_id"), norm, words


def tables(df: pd.DataFrame, norm: pd.Series, words: pd.Series) -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    speeches = df.drop_duplicates("speech_id")
    counts = df.groupby(["month", "party"], dropna=False).agg(
        n_sentences=("relevant", "size"), n_relevant=("relevant", "sum"))
    counts["share"] = (counts["n_relevant"] / counts["n_sentences"]).round(5)
    counts = counts.join(speeches.groupby(["month", "party"], dropna=False).agg(
        n_speeches=("speech_id", "size"), n_main_topic=("main_topic", "sum")))
    counts.reset_index().to_csv(TABLES / "02_counts_month_party.csv", index=False)

    rows = [{"group": g, "term": t, "n_sentences": int(norm.str.contains(term_pattern(t)).sum())}
            for g in ("core", "energy", "sceptic_markers") for t in KEYWORDS[g]]
    rows.append({"group": "klima_prefix", "term": "klima*", "n_sentences": int(df["hit_klima_prefix"].sum())})
    rows.append({"group": "klima_plain", "term": "klima", "n_sentences": int(df["hit_klima_plain"].sum())})
    pd.DataFrame(rows).to_csv(TABLES / "02_keyword_hits.csv", index=False)

    # sentences per word (a sentence counts once per word), for the word list on the slides
    per_word = words.map(lambda ws: {w.strip("-") for w in ws}).explode().dropna().value_counts()
    klima_words = per_word.rename_axis("word").reset_index(name="n_sentences")
    klima_words["rule"] = klima_words["word"].map(word_rule)
    klima_words.to_csv(TABLES / "02_klima_words.csv", index=False)


def recall_pools(df: pd.DataFrame, norm: pd.Series) -> dict[str, pd.Series]:
    """Unflagged sentences in the recall groups of the second check sample, where missed climate
    sentences are likely. The groups are disjoint: the first one in settings order wins."""
    groups = {"left_out": norm.str.contains(any_of(KEYWORDS["left_out"])),
              "energy": df["energy"], "main_topic": df["main_topic"]}
    taken, pools = pd.Series(False, index=df.index), {}
    for name in SETTINGS["relevance_sample2_recall_per_lp"]:
        pools[name] = ~df["relevant"] & groups[name] & ~taken
        taken |= groups[name]
    return pools


def check_sample(df: pd.DataFrame, norm: pd.Series) -> None:
    """Second check sample, the same number of sentences per Bundestag term: precision of all current
    rules (random relevant sentences; kind = the rule that flagged them) and recall in groups of
    unflagged sentences where missed climate sentences are likely."""
    seed, s = SETTINGS["relevance_sample2_seed"], SETTINGS
    rule = pd.Series("flagged: core", index=df.index)
    rule[df["hit_klima_prefix"]] = "flagged: klima_prefix"
    rule[df["hit_klima_plain"]] = "flagged: klima_plain"
    pools = recall_pools(df, norm)
    parts = []
    for _, d in df.groupby("lp"):
        hits = d[d["relevant"]].sample(s["relevance_sample2_flagged_per_lp"], random_state=seed)
        parts.append(hits.assign(kind=rule[hits.index]))
        for name, n in s["relevance_sample2_recall_per_lp"].items():
            pool = d[pools[name][d.index]]
            parts.append(pool.sample(min(n, len(pool)), random_state=seed).assign(kind=f"recall: {name}"))
    sample = pd.concat(parts).sample(frac=1, random_state=seed)  # mixed, so kind is not obvious
    sample["id"] = sample["speech_id"].astype(str) + "_" + sample["seq_no"].astype(str)
    sample["is_climate"] = ""
    sample[["id", "lp", "kind", "matched", "text", "is_climate"]].to_csv(CHECKS["2"], index=False)
    print(f"wrote {CHECKS['2'].relative_to(ROOT)}: {len(sample)} sentences "
          f"({sample['kind'].value_counts().to_dict()})")


def blind() -> None:
    """Blind view of the second check sample: kind, matched and lp hidden, same (shuffled) order."""
    s = pd.read_csv(CHECKS["2"])
    s[["id", "text"]].assign(is_climate="").to_csv(BLIND, index=False)
    print(f"wrote {BLIND.relative_to(ROOT)}: {len(s)} sentences, mark is_climate with 1 or 0")


def agreement(s: pd.DataFrame) -> None:
    """Cohen's kappa between the human labels (is_climate) and the Claude labels (is_climate_claude)."""
    if s["is_climate_claude"].isna().any():
        sys.exit(f"{s['is_climate_claude'].isna().sum()} rows have no Claude label yet")
    h, c = s["is_climate"].astype(int), s["is_climate_claude"].astype(int)
    p_o = (h == c).mean()
    p_e = h.mean() * c.mean() + (1 - h.mean()) * (1 - c.mean())
    out = pd.DataFrame({"n": [len(s)], "agreement": [p_o], "kappa": [(p_o - p_e) / (1 - p_e)],
                        "both_1": [((h == 1) & (c == 1)).sum()], "both_0": [((h == 0) & (c == 0)).sum()],
                        "human_1_claude_0": [(h > c).sum()], "human_0_claude_1": [(h < c).sum()]}).round(3)
    out.to_csv(TABLES / "02_relevance_check_2_agreement.csv", index=False)
    print("\n" + out.to_string(index=False))
    print("\ndisagreements:\n" + s.loc[h != c, ["id", "kind", "is_climate", "is_climate_claude", "text"]]
          .to_string(index=False))


def summarise(round_: str) -> None:
    check = CHECKS[round_]
    s = pd.read_csv(check)
    if round_ == "2":  # human labels from the blind file; sep sniffed, German Excel writes ";"
        human = pd.read_csv(BLIND, sep=None, engine="python")[["id", "is_climate"]]
        s = s.drop(columns="is_climate").merge(human, on="id", how="left", validate="1:1")
    if s["is_climate"].isna().any():
        sys.exit(f"{s['is_climate'].isna().sum()} rows in {check.relative_to(ROOT)} are not marked yet (1/0)")
    # precision / recall from the adjudicated labels if there are any; kappa below uses the independent ones
    label = "is_climate_final" if "is_climate_final" in s else "is_climate"
    flagged = s[~s["kind"].str.startswith(RECALL_KINDS)]
    out = pd.concat([
        s.groupby("kind")[label].agg(n="size", climate_share="mean"),
        flagged.groupby("lp")[label].agg(n="size", climate_share="mean").rename(lambda lp: f"lp {lp}"),
        pd.DataFrame({"n": [len(flagged)], "climate_share": [flagged[label].mean()]}, index=["all flagged"]),
    ]).round(3)
    out.index.name = "subset"
    name = "02_relevance_check_summary.csv" if round_ == "1" else f"02_relevance_check_{round_}_summary.csv"
    out.to_csv(TABLES / name)
    print(out.to_string())
    print("\nprecision = climate_share of the flagged kinds / all flagged; for nonhit / recall: ..., "
          "climate_share = missed climate sentences among unflagged sentences")
    if round_ == "2":
        agreement(s)
        recall(s, label)


def recall(s: pd.DataFrame, label: str) -> None:
    """Recall of the filter from the round-2 recall groups, shares pooled over the terms.
    Missed climate sentences = unflagged sentences in a group x climate share in its sample; climate
    sentences among the flagged = flagged sentences x precision. Worst case: one-sided 95 % upper bound
    (Clopper-Pearson) of the share in every group. Unflagged sentences outside the groups are assumed
    to hold no climate sentences."""
    df = pd.read_parquet(OUT, columns=["text", "relevant", "energy", "main_topic"])
    pools = recall_pools(df, normalise(df["text"]))
    flagged = s[~s["kind"].str.startswith(RECALL_KINDS)][label]
    hits = df["relevant"].sum() * flagged.mean()
    rows = [("flagged sentences", df["relevant"].sum()), ("precision", flagged.mean()),
            ("climate sentences among flagged", round(hits))]
    missed = missed_worst = 0.0
    for name, pool in pools.items():
        g = s.loc[s["kind"] == f"recall: {name}", label]
        share, upper = g.mean(), proportion_confint(g.sum(), len(g), alpha=0.10, method="beta")[1]
        missed, missed_worst = missed + pool.sum() * share, missed_worst + pool.sum() * upper
        rows += [(f"unflagged {name}: sentences", pool.sum()),
                 (f"unflagged {name}: climate share ({g.sum()} of {len(g)})", share),
                 (f"unflagged {name}: share, one-sided 95 % upper bound", upper)]
    rows += [("missed climate sentences", round(missed)),
             ("missed climate sentences, worst case", round(missed_worst)),
             ("recall", hits / (hits + missed)), ("recall, worst case", hits / (hits + missed_worst))]
    out = pd.DataFrame(rows, columns=["quantity", "value"]).round(3)
    out.to_csv(TABLES / "02_relevance_check_2_recall.csv", index=False, float_format="%g")
    print("\n" + out.to_string(index=False))


def main() -> None:
    if "--blind" in sys.argv:
        return blind()
    if "--summarise" in sys.argv:
        rest = sys.argv[sys.argv.index("--summarise") + 1:]
        return summarise(rest[0] if rest else "1")
    df = pd.read_parquet(IN)
    df, norm, words = flag(df)
    df.to_parquet(OUT, index=False)
    tables(df, norm, words)
    if "--sample" in sys.argv or not CHECKS["2"].exists():
        check_sample(df, norm)

    speeches = df.drop_duplicates("speech_id")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(df):,} sentences, {df['relevant'].sum():,} relevant "
          f"({df['relevant'].mean():.2%}), of these {df['hit_klima_prefix'].sum():,} only via the klima prefix, "
          f"{df['hit_klima_plain'].sum():,} only via 'klima'")
    print(f"main-topic speeches: {speeches['main_topic'].sum():,} of {len(speeches):,}")
    print("relevant share per term:", df.groupby("lp")["relevant"].mean().round(4).to_dict())
    months = df.groupby("month")["relevant"].sum()
    print("months without hits:", list(months[months == 0].index))


if __name__ == "__main__":
    main()
