"""Speech analyzer (#23): climate attention and stance by period, party and method, and for every passage
how each of the four stance methods came to its label. Data side of web/static/analyzer.html, used by server.py.

Labels come from the prediction files; nothing is classified anew. The explanations refit the two trained
classifiers with the functions of src/03b and src/03c (100 train windows, under a second) and read the
decision off the fitted model:
- lexicon    the marker words found in the text
- tfidf      weight of every word in the margin "label minus second-best label"; the word weights and the
             intercept add up to that margin
- embeddings the logistic regression is a weighted sum of the similarities to the 100 train windows, so the
             train windows with the largest share in the margin are the reason for the label
- llm        only the prompt and the answer: the reasoning of the model was not stored
"""
from __future__ import annotations

import gzip
import importlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
METHODS = ["lexicon", "tfidf", "embeddings", "llm"]
LABELS = ["pro", "neutral", "contra"]
EVAL = ROOT / "results" / "5_evaluation" / "tables"
PUBLIC = ROOT / "web" / "analyzer_data"  # what the project page shows, copied by build_site.py
TOP_TERMS = 40       # keywords listed one by one, the rest is left out of the keyword table
SAME_NAME_GAP = 3    # years between two IDs with the same name that still count as one person
TOP_EXAMPLES = 3     # train windows shown per label in the embeddings explanation


def records(df: pd.DataFrame) -> dict:
    """Columns + rows, much smaller than a list of dicts."""
    return {"columns": list(df.columns), "rows": df.astype(object).where(df.notna(), None).values.tolist()}


def pdf_url(lp: int, session: int) -> str:
    return f"https://dserver.bundestag.de/btp/{lp}/{lp}{session:03d}.pdf"


def persons(sp: pd.DataFrame) -> pd.Series:
    """One number (from 1) per person for every speech. speaker_id alone is not enough: it is empty for some ministers and
    state politicians, five MPs have two IDs, and one ID covers two people. Units are (ID, name); two units are one
    person if they share the ID and also a party or a part of the name (marriage), or if they share the name and
    speak within SAME_NAME_GAP years (there are two Michael Müller, SPD, 13 years apart)."""
    u = (sp.assign(sid=sp["speaker_id"].fillna(0).astype("int64"), year=sp["date"].str[:4].astype(int))
         .groupby(["sid", "name"]).agg(first=("year", "min"), last=("year", "max"), party=("party", lambda p: set(p) - {""}))
         .reset_index())
    u["parts"] = [set(re.split(r"[\s-]+", n)) for n in u["name"]]
    root = list(range(len(u)))

    def find(i: int) -> int:
        while root[i] != i:
            i = root[i]
        return i

    for key in ("sid", "name"):
        for value, idx in u.groupby(key).groups.items():
            if key == "sid" and value == 0:
                continue
            for n, i in enumerate(idx):
                for j in idx[n + 1:]:
                    a, b = u.loc[i], u.loc[j]
                    if (key == "sid" and (a.party & b.party or a.parts & b.parts)) or (
                            key == "name" and max(a["first"], b["first"]) - min(a["last"], b["last"]) <= SAME_NAME_GAP):
                        root[find(j)] = find(i)
    number = {(r.sid, r.name_): find(i) + 1 for i, r in enumerate(u.rename(columns={"name": "name_"}).itertuples())}
    return pd.Series([number[k] for k in zip(sp["speaker_id"].fillna(0).astype("int64"), sp["name"])], index=sp.index)


def pack(content) -> bytes:
    """Same content, same bytes (mtime 0), so an unchanged export gives no diff."""
    return gzip.compress(json.dumps(content, ensure_ascii=False, separators=(",", ":")).encode(), 9, mtime=0)


class Analyzer:
    def __init__(self, corpus, data: Path) -> None:
        self.corpus = corpus
        base = importlib.import_module("03b_stance_baseline")
        emb = importlib.import_module("03c_stance_embeddings")
        llm = importlib.import_module("03c_stance_llm")

        win = pd.read_parquet(data / "interim" / "windows_stance.parquet")
        for m in METHODS:
            pred = pd.read_csv(data / "processed" / "predictions" / f"{m}.csv", usecols=["window_id", "label"])
            win[m] = win["window_id"].map(pred.set_index("window_id")["label"]).fillna("")
        gold = pd.read_csv(base.GOLD).set_index("window_id")
        win["gold"] = win["window_id"].map(gold["label"]).fillna("")
        win["split"] = win["window_id"].map(gold["split"]).fillna("")
        win["party"] = win["party"].fillna("")
        self.speeches = corpus.speeches.assign(person=persons(corpus.speeches))
        speeches = self.speeches.set_index("speech_id")[["name", "person", "sessionno", "row_start", "row_end"]]
        self.win = win = win.join(speeches, on="speech_id")
        self.pos = pd.Series(np.arange(len(win)), index=win["window_id"])
        self.speech_rows = win.sort_values("seq_from").groupby("speech_id", sort=False).groups  # row numbers of win

        # the two trained classifiers, refit exactly as in the pipeline; train windows in the order of the gold file
        self.train = win.loc[self.pos[gold.index[gold["split"] == "train"]]]
        y = self.train["gold"].to_numpy(dtype=object)
        self.markers = {"pro": base.KEYWORDS["pro_markers"], "contra": base.KEYWORDS["sceptic_markers"]}
        self.tfidf = base.model().fit(self.train["text"], y)
        parts = dict(self.tfidf["tfidf"].transformer_list)
        self.word_grams, self.char_grams = parts["word"].build_analyzer(), parts["char"].build_analyzer()
        self.feature = {f: i for i, f in enumerate(self.tfidf["tfidf"].get_feature_names_out())}
        self.vectors = np.load(data / "interim" / "embeddings" / f"{emb.slug(emb.S['models'][0]['name'])}.npy", mmap_mode="r")
        assert len(self.vectors) == len(win), "embeddings and windows_stance.parquet do not match"
        self.train_x = np.asarray(self.vectors[self.train.index])
        self.emb = emb.classifier().fit(self.train_x, y)
        self.pull = self._train_weights(self.emb, self.train_x, y)
        self.counts = self._counts()
        self.terms = self._terms(data)
        self.info = self._info(base, emb, llm, gold)
        self.speakers = self._speakers()

    # ------------------------------------------------------------ tables for the page
    @staticmethod
    def _train_weights(clf, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Weight of every train window per class. At the optimum of the L2-regularised logistic regression
        coef[k] = sum_i pull[i, k] * x[i], with pull = C * class weight * (is class k - predicted probability)."""
        onehot = (y[:, None] == clf.classes_[None, :]).astype(float)
        balanced = len(y) / (len(clf.classes_) * onehot.sum(0))
        return clf.C * (onehot @ balanced)[:, None] * (onehot - clf.predict_proba(x))

    def _counts(self) -> dict:
        """One row per month x Bundestag term x party x side: sentences, speeches and labels per method."""
        key = ["month", "lp", "party", "gov"]
        sp = self.corpus.speeches.rename(columns={"party_in_government": "gov"})
        sp["gov"] = sp["gov"].map({True: 1, False: 0}).fillna(-1).astype(int)
        c = sp.groupby(key).agg(sentences=("speech_n", "sum"), relevant=("speech_hits", "sum"),
                                speeches=("speech_id", "size"), main=("main_topic", "sum"))
        w = self.win.assign(gov=self.win["party_in_government"].map({True: 1, False: 0}).fillna(-1).astype(int))
        for m in METHODS:
            n = w[w[m] != ""].groupby(key)[m].value_counts().unstack(fill_value=0).reindex(columns=LABELS, fill_value=0)
            c = c.join(n.add_prefix(f"{m}_"))
        return records(c.fillna(0).astype(int).reset_index())

    def _speakers(self) -> dict:
        """One row per person with at least one climate passage; name and party of the last speech."""
        s = self.speeches.sort_values("date", kind="stable").groupby("person").agg(
            name=("name", "last"), party=("party", "last"), first=("date", "min"), last=("date", "max"),
            speeches=("speech_id", "size"), sentences=("speech_n", "sum"), relevant=("speech_hits", "sum"))
        s = s.join(self.win.groupby("person").agg(climate_speeches=("speech_id", "nunique"), passages=("window_id", "size")),
                   how="inner")
        s["first"], s["last"] = s["first"].str[:4].astype(int), s["last"].str[:4].astype(int)
        return records(s.reset_index().sort_values("passages", ascending=False))

    def _terms(self, data: Path) -> dict:
        """Climate sentences per keyword, month and party (a sentence counts once per keyword it has)."""
        s = pd.read_parquet(data / "interim" / "sentences_relevant.parquet", columns=["month", "party", "matched"],
                            filters=[("relevant", "==", True)])
        s = s.assign(party=s["party"].fillna(""), term=s["matched"].str.split(";")).explode("term")
        top = s["term"].value_counts().index[:TOP_TERMS]
        return records(s[s["term"].isin(top)].groupby(["month", "party", "term"]).size().rename("n").reset_index())

    def _info(self, base, emb, llm, gold: pd.DataFrame) -> dict:
        """What the page says about the methods: test scores, right / given labels, settings, prompt."""
        scores = pd.read_csv(EVAL / "03d_scores.csv").query("weighting == 'weighted'")
        test = self.win[self.win["split"] == "test"]
        out = {}
        for m in METHODS:
            s = scores[scores["method"] == m].set_index("class")
            hits = {}
            for label in LABELS:
                given = test[test[m] == label]
                afd = given["party"] == "AfD"
                right = given["gold"] == label
                hits[label] = {"n": len(given), "right": int(right.sum()), "n_afd": int(afd.sum()),
                               "right_afd": int((right & afd).sum())}
            out[m] = {"macro": s.loc["macro", ["f1", "f1_ci_low", "f1_ci_high"]].astype(float).tolist(),
                      "f1": s["f1"].reindex(LABELS).astype(float).tolist(), "test": hits,
                      "all": self.win[m].value_counts().reindex(LABELS, fill_value=0).tolist()}
        out["lexicon"]["markers"] = self.markers
        out["tfidf"]["features"] = len(self.feature)
        out["embeddings"]["model"] = emb.S["models"][0]["name"]
        out["embeddings"]["prompt"] = emb.S["models"][0]["prompt"]
        out["llm"]["model"], out["llm"]["prompt"] = llm.S["llm_model"], llm.system_prompt()
        return {"methods": out, "n_test": len(test), "n_test_contra": int((test["gold"] == "contra").sum()),
                "n_test_contra_afd": int(((test["gold"] == "contra") & (test["party"] == "AfD")).sum()),
                "n_windows": len(self.win), "min_windows": importlib.import_module("03_stance").SETTINGS["h1b_min_windows"],
                "agree": float((self.win["llm"] == self.win["embeddings"]).mean())}

    # ------------------------------------------------------------ API
    def api_counts(self, _q: dict) -> dict:
        return {"counts": self.counts, "terms": self.terms, "info": self.info, "speakers": self.speakers}

    def _passages(self, rows) -> list[dict]:
        return [{"id": r.window_id, "gold": r.gold, "labels": {m: getattr(r, m) for m in METHODS}}
                for r in self.win.iloc[rows].itertuples(index=False)]

    def api_passages(self, q: dict) -> dict:
        w = self.win
        keep = pd.Series(True, index=w.index)
        if q.get("method") in METHODS and q.get("label") in LABELS:
            keep &= w[q["method"]] == q["label"]
        if q.get("person"):
            keep &= w["person"] == int(q["person"])
        if q.get("party"):
            keep &= w["party"].isin(q["party"].split("|"))
        if q.get("gov") in ("0", "1"):
            keep &= w["party_in_government"] == (q["gov"] == "1")
        if q.get("lp"):  # two terms can share a month (March 2025)
            keep &= w["lp"] == int(q["lp"])
        if q.get("from"):
            keep &= w["month"] >= q["from"]
        if q.get("to"):
            keep &= w["month"] <= q["to"]
        if q.get("only") == "disagree":
            keep &= w["llm"] != w["embeddings"]
        elif q.get("only") == "gold":
            keep &= w["gold"] != ""
        found = w[keep].groupby("speech_id").agg(date=("date", "first"), n=("window_id", "size")).reset_index()
        by, asc = {"old": (["date", "speech_id"], [True, True]),
                   "most": (["n", "date", "speech_id"], [False, False, True])}.get(q.get("sort"), (["date", "speech_id"], [False, True]))
        found = found.sort_values(by, ascending=asc)
        off, lim = int(q.get("offset", 0)), min(int(q.get("limit", 30)), 100)
        items = []
        for sid in found["speech_id"].iloc[off:off + lim]:
            rows = [i for i in self.speech_rows[sid] if keep.iat[i]]
            r = w.iloc[rows[0]]
            items.append({"speech": sid, "date": r["date"], "name": r["name"], "party": r["party"], "text": r["text"],
                          "passages": self._passages(rows)})
        return {"total": int(keep.sum()), "speeches": len(found), "offset": off, "items": items}

    def api_speaker(self, q: dict) -> dict:
        """All speeches of a person with a climate passage, oldest first, with the labels of every method."""
        sp = self.speeches[(self.speeches["person"] == int(q.get("person", -1))) & (self.speeches["speech_hits"] > 0)]
        return {"speeches": [{"speech": r.speech_id, "date": r.date, "party": r.party, "topic": r.topic, "n": int(r.speech_n),
                              "hits": int(r.speech_hits), "passages": self._passages(self.speech_rows[r.speech_id])}
                             for r in sp.sort_values("date", kind="stable").itertuples()]}

    def api_explain(self, q: dict) -> dict:
        if q.get("id") not in self.pos.index:
            return {"error": "unknown passage id"}
        i = int(self.pos[q["id"]])
        r = next(self.win.iloc[[i]].itertuples(index=False))
        sent = self.corpus.rows(int(r.row_start), int(r.row_end)).to_pylist()
        return {"id": r.window_id, "date": r.date, "name": r.name, "person": int(r.person), "party": r.party, "gold": r.gold,
                "split": r.split, "labels": {m: getattr(r, m) for m in METHODS},
                "speech": r.speech_id, "seq": int(r.hit_seq.split(";")[0]), "in_speech": self._passages(self.speech_rows[r.speech_id]),
                "lp": int(r.lp), "session": int(r.sessionno), "pdf": pdf_url(int(r.lp), int(r.sessionno)),
                "matched": r.matched.split(";"),
                "sentences": [{"text": s["text"], "relevant": bool(s["relevant"])}
                              for s in sent if r.seq_from <= s["seq_no"] <= r.seq_to],
                "lexicon": self._why_lexicon(r.text), "tfidf": self._why_tfidf(r.text), "embeddings": self._why_embeddings(i)}

    # ------------------------------------------------------------ files for the project page
    def public_index(self) -> dict:
        """Everything but the texts, for analyzer_static.js. No speaker names and no speech_id."""
        code = {x: str(i) for i, x in enumerate(LABELS)} | {"": "-"}
        first = self.win.groupby("speech_id").first().reset_index().sort_values(["date", "speech_id"], ascending=[False, True])
        parties = sorted(first["party"].unique())
        speeches = [[r.date, int(r.lp), int(r.sessionno), parties.index(r.party), self._gov(r.party_in_government)]
                    for r in first.itertuples()]
        number = {s: n for n, s in enumerate(first["speech_id"])}
        rows = self.win.loc[np.concatenate([self.speech_rows[s] for s in first["speech_id"]])]
        passages = [[r.window_id, number[r.speech_id], "".join(code[getattr(r, c)] for c in [*METHODS, "gold"])]
                    for r in rows.itertuples()]
        train = [{"gold": t.gold, "id": t.window_id, "date": t.date, "party": t.party, "text": t.text} for t in self.train.itertuples()]
        return {"labels": LABELS, "methods": METHODS, "parties": parties, "speeches": speeches, "passages": passages, "train": train,
                "page": {"counts": self.counts, "terms": self.terms, "info": self.info, "speakers": {"columns": [], "rows": []}}}

    @staticmethod
    def _gov(v) -> int:
        return -1 if pd.isna(v) else int(v)

    def _public_passage(self, i: int, texts, train: dict[str, int]) -> dict:
        r = self.win.iloc[i]
        speech = texts.slice(int(r["row_start"]), int(r["row_end"] - r["row_start"])).to_pylist()
        sent = [s for s in speech if r["seq_from"] <= s["seq_no"] <= r["seq_to"]]
        t, e = self._why_tfidf(r["text"]), self._why_embeddings(i)
        unit = max(abs(s) for _, s in t["words"]) / 99 or 1

        def decision(d: dict) -> list[int]:
            return [LABELS.index(d["label"]), LABELS.index(d["second"]), *(round(d["proba"][k] * 1e4) for k in LABELS)]
        return {"s": [s["text"] for s in sent], "r": "".join(str(int(s["relevant"])) for s in sent),
                "m": r["matched"].split(";"), "l": self._why_lexicon(r["text"]), "t": decision(t), "u": float(f"{unit:.3g}"),
                "w": [round(s / unit) for _, s in t["words"]], "e": decision(e), "a": e["mean_similarity"],
                "x": [[LABELS.index(k["toward"]), train[k["id"]], k["similarity"]] for k in e["examples"]]}

    def export(self) -> None:
        """Takes about 3 minutes: the explanations of all passages are computed one by one."""
        index = self.public_index()
        train = {t["id"]: n for n, t in enumerate(index["train"])}
        months: dict[str, list[int]] = {}
        for wid, n, _ in index["passages"]:
            months.setdefault(index["speeches"][n][0][:7], []).append(int(self.pos[wid]))
        texts = self.corpus.cache.read(columns=["seq_no", "text", "relevant"])  # one read instead of one per passage
        PUBLIC.mkdir(exist_ok=True)
        for old in PUBLIC.glob("*.json.gz"):
            old.unlink()
        (PUBLIC / "index.json.gz").write_bytes(pack(index))
        for month, rows in months.items():
            (PUBLIC / f"{month}.json.gz").write_bytes(pack([self._public_passage(i, texts, train) for i in rows]))
        size = sum(p.stat().st_size for p in PUBLIC.iterdir())
        print(f"wrote {PUBLIC.relative_to(ROOT)}: {len(months) + 1} files, {size / 1e6:.1f} MB")

    # ------------------------------------------------------------ explanations
    def _why_lexicon(self, text: str) -> dict:
        low = text.lower()
        return {k: [m for m in terms if m in low] for k, terms in self.markers.items()}

    @staticmethod
    def _decision(clf, x) -> tuple[dict, int, int]:
        """Probabilities and the class indices of the label and of the second-best label."""
        p = clf.predict_proba(x)[0]
        second, first = np.argsort(p)[-2:]
        return ({"proba": dict(zip(clf.classes_, p.round(4).tolist())), "label": clf.classes_[first],
                 "second": clf.classes_[second]}, int(first), int(second))

    def _why_tfidf(self, text: str) -> dict:
        """Share of every word in the margin label - second label. The value of a feature is spread evenly over
        its occurrences: a character n-gram belongs to one word, a word pair counts half for each word."""
        clf, x = self.tfidf["clf"], self.tfidf["tfidf"].transform([text])
        out, a, b = self._decision(clf, x)
        value = dict(zip(x.indices.tolist(), (x.data * (clf.coef_[a] - clf.coef_[b])[x.indices]).tolist()))
        words = text.split()
        where: dict[int, list[tuple[int, ...]]] = {}  # feature -> words of each occurrence
        tokens = []                                   # (token of the word analyzer, position of its word)
        for k, word in enumerate(words):
            for g in self.char_grams(word):
                if (j := self.feature.get(f"char__{g}")) in value:
                    where.setdefault(j, []).append((k,))
            tokens += [(t, k) for t in re.findall(r"\b\w\w+\b", word.lower())]
        for n, (t, k) in enumerate(tokens):
            if (j := self.feature.get(f"word__{t}")) in value:
                where.setdefault(j, []).append((k,))
            if n and (j := self.feature.get(f"word__{tokens[n - 1][0]} {t}")) in value:
                where.setdefault(j, []).append((tokens[n - 1][1], k))
        score = np.zeros(len(words))
        for j, places in where.items():
            for place in places:
                for k in place:
                    score[k] += value[j] / len(places) / len(place)
        base = float(clf.intercept_[a] - clf.intercept_[b])
        return {**out, "words": [[w, round(float(s), 4)] for w, s in zip(words, score)], "base": round(base, 4),
                "margin": round(base + sum(value.values()), 4)}

    def _why_embeddings(self, i: int) -> dict:
        """The train windows that pull most toward the label and toward the second-best label. The weights of all
        train windows add up to 0 per class, so similarities can be read relative to their mean."""
        x = np.asarray(self.vectors[[i]])
        out, a, b = self._decision(self.emb, x)
        sim = self.train_x @ x[0]
        part = (self.pull[:, a] - self.pull[:, b]) * (sim - sim.mean())
        near = sim > sim.mean()
        examples = []
        for sign, label in ((1, out["label"]), (-1, out["second"])):
            order = [k for k in np.argsort(-sign * part) if near[k] and sign * part[k] > 0][:TOP_EXAMPLES]
            for k in order:
                t = self.train.iloc[k]
                examples.append({"toward": label, "gold": t["gold"], "id": t["window_id"], "date": t["date"],
                                 "party": t["party"], "text": t["text"], "similarity": round(float(sim[k]), 3),
                                 "part": round(float(abs(part[k])), 4), "self": bool(t.name == i)})
        return {**out, "examples": examples, "mean_similarity": round(float(sim.mean()), 3)}


def selfcheck(a: Analyzer) -> None:
    """The explanations must reproduce the stored labels, the counts the published tables (#23)."""
    c = pd.DataFrame(a.counts["rows"], columns=a.counts["columns"])
    assert c["sentences"].sum() == a.corpus.n_sentences, "sentences lost in the counts"
    shares = pd.read_csv(ROOT / "results/4_modeling/tables/10_stance_shares.csv").query("grouping == 'group'")
    c["group"] = c["party"].where(c["party"].isin(set(shares["group"])), "other")
    for m in METHODS:
        n = c.groupby("group")[[f"{m}_{x}" for x in LABELS]].sum()
        for r in shares[shares["method"] == m].itertuples():
            assert n.loc[r.group].sum() == r.windows, f"{m} {r.group}: windows differ from 10_stance_shares.csv"
            assert abs(n.loc[r.group, f"{m}_{r.label}"] / r.windows - r.share) < 1e-9, f"{m} {r.group} {r.label}"
    known = a.speeches.groupby("name")["person"].nunique()
    assert known["Michael Müller"] == 2 and known["Clara Bünger"] == 1, "same name, different people"
    assert a.speeches.loc[a.speeches["name"].isin(["Agnes Malczak", "Agnieszka Brugger"]), "person"].nunique() == 1
    assert a.speeches.loc[a.speeches["name"].isin(["Alexander Föhr", "Dirk-Ulrich Mende"]), "person"].nunique() == 2
    people = pd.DataFrame(a.speakers["rows"], columns=a.speakers["columns"])
    assert set(a.speeches.loc[a.speeches["speech_hits"] > 0, "speech_id"]) == set(a.speech_rows), "climate speech without passage"
    assert all((a.win["speech_id"].to_numpy()[rows] == s).all() for s, rows in a.speech_rows.items()), "passage in the wrong speech"
    assert people["passages"].sum() == len(a.win), "passages without a speaker"
    sample = a.win.sample(500, random_state=23)
    for r in sample.itertuples():
        found = a._why_lexicon(r.text)
        assert r.lexicon == ("contra" if found["contra"] else "pro" if found["pro"] else "neutral"), r.window_id
        t = a._why_tfidf(r.text)
        assert t["label"] == r.tfidf, r.window_id
        assert abs(t["base"] + sum(s for _, s in t["words"]) - t["margin"]) < 0.02, f"{r.window_id}: word weights"
        e = a._why_embeddings(r.Index)
        assert e["label"] == r.embeddings, r.window_id
    x = np.asarray(a.vectors[sample.index])
    err = np.abs(x @ (a.pull.T @ a.train_x).T - x @ a.emb.coef_.T).max()
    assert err < 0.02, f"train-window weights do not add up to the embeddings classifier ({err:.4f})"
    index = PUBLIC / "index.json.gz"
    assert index.exists() and json.loads(gzip.decompress(index.read_bytes())) == json.loads(json.dumps(a.public_index())), (
        "web/analyzer_data does not match the data: run python web/server.py --export")
    print(f"selfcheck passed: {len(a.win):,} passages, counts match 10_stance_shares.csv, "
          f"500 explanations give the stored labels (embedding scores within {err:.4f})")
