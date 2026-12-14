"""Stance method 3: LLM zero-shot (#11).

The model gets the stance guidelines of annotation/README.md (section "Stance guidelines", the single
source) as system prompt and one window as user message, and answers pro, neutral or contra.
It is called through an OpenAI-compatible chat API (vLLM, Ollama, llama.cpp server), so the model runs
on our own hardware (gpt-oss-120b on vLLM, RTX 6000 server; tested on a DGX Spark too); model name and
settings in config/settings.yaml (llm_*). The server address is not in git (the repository is public):
set LLM_BASE_URL in the uncommitted file .env (LLM_BASE_URL=http://<server>:8000/v1) or in the shell. Greedy decoding (temperature 0, fixed seed). The model may reason first; only the final answer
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
import os
import re
import subprocess
import sys
import time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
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

def env_file() -> dict[str, str]:
    """KEY=value lines of the uncommitted .env in the repository root (empty if there is none)."""
    path = ROOT / ".env"
    if not path.exists():
        return {}
    pairs = (line.split("=", 1) for line in path.read_text(encoding="utf-8").splitlines()
             if "=" in line and not line.lstrip().startswith("#"))
    return {k.strip(): v.strip().strip('"') for k, v in pairs}


# server address stays out of git: shell variable first, then .env, then the placeholder in settings.yaml
S["llm_base_url"] = os.environ.get("LLM_BASE_URL") or env_file().get("LLM_BASE_URL") or S["llm_base_url"]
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
    parser) return it outside `content`, so only the final answer is parsed. A timeout is retried once."""
    for attempt in (1, 2):
        try:
            r = requests.post(f"{S['llm_base_url'].rstrip('/')}/chat/completions", timeout=S["llm_timeout"], json={
                "model": S["llm_model"], "temperature": S["llm_temperature"], "seed": S["llm_seed"],
                "max_tokens": max_tokens,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": text}]})
            break
        except requests.Timeout:
            if attempt == 2:
                raise
            print("request timed out, retrying once", flush=True)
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


def spark_celsius() -> float | None:
    """Hottest thermal zone of the model server over SSH; None if unreadable.
    Same reading as evaluation/app/thermal.py of the citation-evaluation project."""
    try:
        r = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", S["llm_thermal_host"],
                            "cat /sys/class/thermal/thermal_zone*/temp"], capture_output=True, text=True, timeout=30)
    except subprocess.SubprocessError:
        return None
    values = [float(x) / 1000 for x in r.stdout.split() if x.lstrip("-").isdigit()]
    return max(values) if r.returncode == 0 and values else None


def wait_until_cool(state: dict) -> None:
    """Heat guard: no new requests from llm_thermal_pause_at until the server is below llm_thermal_resume_at.
    Three unreadable measurements in a row count as hot. Off if llm_thermal_host is empty."""
    if not S["llm_thermal_host"] or time.time() - state["checked"] < S["llm_thermal_interval"]:
        return
    while True:
        state["checked"] = time.time()
        t = spark_celsius()
        state["failures"] = 0 if t is not None else state["failures"] + 1
        hot = state["failures"] >= 3 or (t is not None and t >= (S["llm_thermal_resume_at"] if state["paused"]
                                                                  else S["llm_thermal_pause_at"]))
        if hot != state["paused"]:
            print(f"[thermal] {'PAUSE' if hot else 'RESUME'} at {t if t is None else round(t, 1)} °C", flush=True)
            state["paused"] = hot
        if not hot:
            return
        time.sleep(S["llm_thermal_interval"])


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
        rows, pending, i = todo.itertuples(index=False), set(), 0
        heat = {"checked": 0.0, "failures": 0, "paused": False}
        with ThreadPoolExecutor(S["llm_workers"]) as pool:  # several requests at once; vLLM batches them
            while True:
                while len(pending) < S["llm_workers"] and (row := next(rows, None)) is not None:
                    wait_until_cool(heat)
                    pending.add(pool.submit(lambda wid, text: (wid, *ask(system, text)), *row))
                if not pending:
                    break
                finished, pending = wait(pending, return_when=FIRST_COMPLETED)
                for job in finished:
                    wid, label, again = job.result()
                    invalid += label == ""
                    retried += again
                    w.writerow([wid, "llm", label, version])
                    i += 1
                    if i % 50 == 0:
                        f.flush()
                        print(f"{i} / {len(todo)}, {(time.time() - start) / i:.1f} s per window", flush=True)
    seconds = time.time() - start
    RUNS.parent.mkdir(parents=True, exist_ok=True)
    run = pd.DataFrame([{"time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                         "model": S["llm_model"], "prompt_version": version, "shots": 0,
                         "temperature": S["llm_temperature"], "subset": "gold" if "--gold" in sys.argv else "all",
                         "max_tokens": S["llm_max_tokens"], "n": len(todo), "retried": retried,
                         "invalid": invalid, "seconds": round(seconds)}])
    if RUNS.exists():  # older runs lack max_tokens / retried: keep them, columns aligned
        run = pd.concat([pd.read_csv(RUNS), run], ignore_index=True)[run.columns]
    run.to_csv(RUNS, index=False)
    print(f"wrote {len(todo)} labels ({retried} repeated with twice the budget, {invalid} without a valid label) to {OUT.relative_to(ROOT)} in {seconds:.0f} s")
    print(pd.read_csv(OUT)["label"].value_counts(dropna=False).to_dict())


if __name__ == "__main__":
    main()
