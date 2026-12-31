"""Build the static project page for GitHub Pages (#31): overview, board, results and the climate explorer.

The pages in web/static/ switch to static mode (const SITE in common.js), repository files are copied
next to them (the SERVABLE list of web/server.py without annotation/), and the server API answers that
pages need are written as api/<name>.json. The speech analyzer reads the files in
web/analyzer_data/. The speech explorer needs data/, the slides are for the talk and
the hub shows the local pipeline; these three stay local.

Run from the repository root, after `npm run build` in viz/:
    python web/build_site.py --out _site --viz viz/dist
Preview locally (the site lives under /bundestag-climate-change/ on Pages):
    python web/build_site.py --out _site/bundestag-climate-change --viz viz/dist
    python -m http.server 8001 --directory _site      # http://localhost:8001/bundestag-climate-change/
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

WEB = Path(__file__).resolve().parent
sys.path.insert(0, str(WEB))
import server  # noqa: E402  (ROOT, SERVABLE, api_results, api_slides; importing loads no data)

ROOT = server.ROOT
LOCAL_ONLY_PAGES = {"explorer.html", "slides.html", "hub.html"}  # speech texts need data/interim; the talk stays off
# the page; the hub (pipeline status) is a working tool, the public start page is index.html
LOCAL_ONLY_FILES = ("annotation/", "slides/")  # working files of the annotation; the talk
MARKER = ".site-build"                        # --out is only wiped if it holds this file


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout


def site_info() -> dict:
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not repo:
        repo = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", git("remote", "get-url", "origin").strip())[1]
    commit = os.environ.get("GITHUB_SHA", "")[:7] or git("rev-parse", "--short", "HEAD").strip()
    return {"repo": repo, "commit": commit, "built": time.strftime("%Y-%m-%d")}


def repo_files() -> list[str]:
    """Files in git (tracked, plus new untracked ones that are not ignored, for a local preview)."""
    prefixes = [p for p in server.SERVABLE if not p.startswith(LOCAL_ONLY_FILES)]
    out = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *prefixes)
    return sorted({f for f in out.split("\0") if f and not f.endswith(".gitkeep") and (ROOT / f).is_file()})


def check(out: Path, files: list[str]) -> None:
    problems = [f"{f}: from data/" for f in files if f.startswith("data/")]
    problems += [f"{f}: local-only file" for f in files if f.startswith(LOCAL_ONLY_FILES)]
    for f in files:
        if f.endswith(".csv"):
            with open(ROOT / f, encoding="utf-8", newline="") as fh:
                header = next(csv.reader(fh), [])
            if any(h.startswith("DisNo") for h in header):
                problems.append(f"{f}: EM-DAT event rows (licence forbids redistribution)")
            if "text" in header:
                problems.append(f"{f}: has a text column")
    for page in ["index.html", "board.html", "results.html", "analyzer.html", "analyzer/index.json.gz", "viz/index.html"]:
        if not (out / page).exists():
            problems.append(f"{page}: missing")
    problems += [f"{p}: local-only page" for p in LOCAL_ONLY_PAGES if (out / p).exists()]
    if problems:
        sys.exit("site check failed:\n  " + "\n  ".join(problems))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--viz", type=Path, help="built explorer (viz/dist), copied to <out>/viz/")
    a = ap.parse_args()
    out = a.out.resolve()

    if out.exists():
        if not (out / MARKER).exists():
            sys.exit(f"{out} exists and was not made by this script; remove it or pick another --out")
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / MARKER).touch()

    for p in (WEB / "static").iterdir():
        if p.is_file() and p.name not in LOCAL_ONLY_PAGES:
            shutil.copy2(p, out / p.name)
    js = out / "common.js"
    text, n = re.subn(r"^const SITE = null;$", f"const SITE = {json.dumps(site_info())};",
                      js.read_text(encoding="utf-8"), flags=re.M)
    if n != 1:
        sys.exit("common.js: line 'const SITE = null;' not found exactly once")
    js.write_text(text, encoding="utf-8")

    shutil.copytree(WEB / "analyzer_data", out / "analyzer")  # passages without speaker names (server.py --export)

    files = repo_files()
    for f in files:
        (out / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / f, out / f)

    copied = set(files)
    results = server.api_results({})
    for ph in results["phases"]:
        ph["files"] = [f for f in ph["files"] if f in copied]
    results["annotation"] = []
    (out / "api").mkdir()
    (out / "api" / "results.json").write_text(json.dumps(results, ensure_ascii=False), encoding="utf-8")

    if a.viz:
        if not (a.viz / "index.html").exists():
            sys.exit(f"{a.viz}/index.html missing: run `npm run build` in viz/ first")
        shutil.copytree(a.viz, out / "viz")

    check(out, files)
    all_files = [p for p in out.rglob("*") if p.is_file()]
    print(f"wrote {out}: {len(all_files)} files, {sum(p.stat().st_size for p in all_files) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
