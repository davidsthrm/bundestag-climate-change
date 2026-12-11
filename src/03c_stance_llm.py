"""Stance method 3: LLM zero-shot (#11).

The model gets the stance guidelines of annotation/README.md (section "Stance guidelines", the single
source) as system prompt and one window as user message, and answers pro, neutral or contra.
It is called through an OpenAI-compatible chat API (vLLM, Ollama, llama.cpp server), so the model runs
locally on the NVIDIA DGX Spark (gpt-oss-120b on vLLM); address and model name in config/settings.yaml
(llm_*). Greedy decoding (temperature 0, fixed seed). The model may reason first; only the final answer
is parsed. If the token budget runs out, the request is repeated once with twice the budget; a window
still without a valid label gets an empty label (an error in the evaluation).
Few-shot (examples only from the training split) follows once #7 has the split.

Input : data/interim/windows_stance.parquet (src/03_stance.py)
        annotation/03_gold_sample.csv          (with --gold: only the gold-set windows)
Output: data/processed/predictions/llm.csv      (window_id, method, label; contract in docs/context/data.md)
        results/4_modeling/tables/03c_llm_runs.csv (one row per run: model, prompt version, counts, runtime)

The prediction file is appended to and windows already in it are skipped, so a run can be stopped and
resumed, and a --gold run is reused by the full run. A changed prompt or model needs a new file
(delete llm.csv by hand); the script refuses to mix prompt versions.

python src/03c_stance_llm.py --gold            # the 200 gold-set windows
python src/03c_stance_llm.py --gold --limit 5  # quick test
python src/03c_stance_llm.py                   # all windows
"""
from __future__ import annotations

import csv
import hashlib
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests
import yaml

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = ROOT / "data" / "interim" / "windows_stance.parquet"
GOLD = ROOT / "annotation" / "03_gold_sample.csv"
GUIDE = ROOT / "annotation" / "README.md"
OUT = ROOT / "data" / "processed" / "predictions" / "llm.csv"
RUNS = ROOT / "results" / "4_modeling" / "tables" / "03c_llm_runs.csv"
S = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))
LABELS = ("pro", "neutral", "contra")


def system_prompt() -> str:
    text = GUIDE.read_text(encoding="utf-8")
    m = re.search(r"^## Stance guidelines.*?$(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    if not m:
        raise SystemExit(f"no section '## Stance guidelines' in {GUIDE.relative_to(ROOT)}")
    rules = m.group(1)[m.group(1).find("Question:"):].strip()  # skip the file and tool instructions
    return ("You label the stance of passages from German Bundestag speeches toward climate action.\n"
            "Follow these guidelines exactly:\n" + rules + "\n\n"
            "Answer with exactly one word: pro, neutral or contra.")


def parse(answer: str) -> str:
    """The label in the answer; reasoning blocks (<think>...</think>) are ignored; '' if none."""
    answer = re.sub(r"<think>.*?</think>", "", answer, flags=re.S).lower()
    found = re.findall(r"\b(pro|neutral|contra)\b", answer)
    return found[-1] if found else ""


def request(system: str, text: str, max_tokens: int) -> tuple[str, str]:
    """Final answer and finish reason. Servers that separate the reasoning (vLLM with a reasoning
    parser) return it outside `content`, so only the final answer is parsed."""
    r = requests.post(f"{S['llm_base_url'].rstrip('/')}/chat/completions", timeout=S["llm_timeout"], json={
        "model": S["llm_model"], "temperature": S["llm_temperature"], "seed": S["llm_seed"],
        "max_tokens": max_tokens,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": text}]})
    r.raise_for_status()
    choice = r.json()["choices"][0]
    return choice["message"].get("content") or "", choice.get("finish_reason") or ""


def ask(system: str, text: str) -> tuple[str, bool]:
    """Label and whether the request was repeated: if the token budget runs out (finish reason
    "length"), the request is repeated once with twice the budget."""
    answer, reason = request(system, text, S["llm_max_tokens"])
    if reason != "length":
        return parse(answer), False
    answer, _ = request(system, text, 2 * S["llm_max_tokens"])
    return parse(answer), True


def main() -> None:
    win = pd.read_parquet(WINDOWS, columns=["window_id", "text"])
    if "--gold" in sys.argv:
        win = win[win["window_id"].isin(pd.read_csv(GOLD)["window_id"])]
    system = system_prompt()
    version = hashlib.sha256((S["llm_model"] + "\n" + system).encode()).hexdigest()[:12]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    done = pd.read_csv(OUT) if OUT.exists() else pd.DataFrame(columns=["window_id", "prompt_version"])
    if len(done) and set(done["prompt_version"]) != {version}:
        raise SystemExit(f"{OUT.relative_to(ROOT)} holds another prompt or model version; delete it to start over")
    todo = win[~win["window_id"].isin(done["window_id"])]
    if "--limit" in sys.argv:
        todo = todo.head(int(sys.argv[sys.argv.index("--limit") + 1]))
    print(f"model {S['llm_model']}, prompt version {version}: {len(todo)} of {len(win)} windows to label")
    start, invalid, retried = time.time(), 0, 0
    new = not OUT.exists()
    with OUT.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["window_id", "method", "label", "prompt_version"])
        for i, (wid, text) in enumerate(todo.itertuples(index=False), 1):
            label, again = ask(system, text)
            invalid += label == ""
            retried += again
            w.writerow([wid, "llm", label, version])
            if i % 50 == 0:
                f.flush()
                print(f"{i} / {len(todo)}, {(time.time() - start) / i:.1f} s per window")
    seconds = time.time() - start
    RUNS.parent.mkdir(parents=True, exist_ok=True)
    run = pd.DataFrame([{"time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                         "model": S["llm_model"], "prompt_version": version, "shots": 0,
                         "temperature": S["llm_temperature"], "subset": "gold" if "--gold" in sys.argv else "all",
                         "max_tokens": S["llm_max_tokens"], "n": len(todo), "retried": retried,
                         "invalid": invalid, "seconds": round(seconds)}])
    run.to_csv(RUNS, mode="a", header=not RUNS.exists(), index=False)
    print(f"wrote {len(todo)} labels ({retried} repeated with twice the budget, {invalid} without a valid label) to {OUT.relative_to(ROOT)} in {seconds:.0f} s")
    print(pd.read_csv(OUT)["label"].value_counts(dropna=False).to_dict())


if __name__ == "__main__":
    main()
