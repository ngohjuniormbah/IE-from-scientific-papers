#!/usr/bin/env python3
"""
download_datasets.py
====================

Fetches the benchmark datasets referenced in:

    Nasar, Z., Jaffry, S. W., & Malik, M. K. (2018).
    "Information extraction from scientific articles: a survey." Scientometrics.

The survey splits information extraction into two tracks:

    * ME  - Metadata Extraction      (title/author/affiliation/citation fields)
    * KIE - Key-Insights Extraction   (sentence- and phrase-level scientific concepts)

This script handles the three real-world situations you hit in 2025+:

    AUTO     -> can be cloned / downloaded directly, no human in the loop
    REQUEST  -> author/maintainer gates access behind an email or form
    MANUAL   -> link moved, ambiguous, or never publicly mirrored

It auto-fetches everything in the first bucket and prints exact, copy-pasteable
instructions for the other two, then writes a single MANIFEST.json and a
human-readable download_report.md you can attach to a status update.

Usage
-----
    python download_datasets.py                 # fetch everything auto-fetchable
    python download_datasets.py --out ./data    # choose output root
    python download_datasets.py --only ME       # only metadata-extraction sets
    python download_datasets.py --only KIE      # only key-insights sets
    python download_datasets.py --list          # show the catalogue, download nothing
    python download_datasets.py --dry-run       # plan only, no network

Stdlib only (urllib + subprocess). Python 3.8+.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# --------------------------------------------------------------------------- #
# Dataset registry
# --------------------------------------------------------------------------- #
# method: "git"     -> git clone (shallow); falls back to HTTP/1.1 on RPC errors
#         "http"    -> direct file download with retries
#         "request" -> gated; we cannot fetch it, we tell you exactly who to ask
#         "manual"  -> link moved/ambiguous; we tell you exactly where to click


@dataclass
class Dataset:
    key: str
    name: str
    track: str                       # "ME" or "KIE"
    method: str                      # git | http | request | manual
    url: str
    note: str = ""
    contact: str = ""                # for "request"
    git_subpath: str = ""            # informational: where the data sits in a repo
    status: str = field(default="pending", init=False)
    detail: str = field(default="", init=False)


REGISTRY: list[Dataset] = [
    # ----------------------------- Metadata Extraction ----------------------------- #
    Dataset(
        key="parscit",
        name="ParsCit training data (contains CORA-Reference + CiteSeer in CRF++ format)",
        track="ME",
        method="git",
        url="https://github.com/knmnyn/ParsCit",
        git_subpath="crfpp/traindata",
        note=("This repo is the cleanest scriptable source of the CORA metadata-extraction "
              "set (the tagged 500-reference / header version the survey uses) plus the "
              "CiteSeer reference set from Councill et al. (2008). Do NOT confuse the survey's "
              "CORA with the famous 2708-node CORA graph dataset - they are different artifacts."),
    ),
    Dataset(
        key="arctic",
        name="ARCTIC - two-layer CRF metadata set (Souza et al. 2014)",
        track="ME",
        method="git",
        url="https://github.com/alansouzati/artic-poc",
        note="100-paper header-metadata corpus referenced in Table 26/33 of the survey.",
    ),
    Dataset(
        key="cora",
        name="CORA Header + Reference (original McCallum distribution)",
        track="ME",
        method="manual",
        url="https://people.cs.umass.edu/~mccallum/data.html",
        note=("Original home of CORA-Header (935 records, 15 fields) and CORA-Reference "
              "(500 refs, 13 fields). The page is alive but lists several 'CORA' variants - "
              "pick the bibliographic/citation version, not the classification graph. "
              "If the page is flaky, the ParsCit clone above already gives you CORA in CRF++ form."),
    ),
    Dataset(
        key="umass",
        name="UMass Citation Field Extraction (Anzaroot & McCallum 2013)",
        track="ME",
        method="manual",
        url="https://sites.google.com/a/iesl.cs.umass.edu/home/data/umasscitationfield",
        note=("The 2018 paper's URL (iesl.cs.umass.edu/data/data-umasscitationfield) now "
              "redirects here. ~1,829 hierarchically-labelled arXiv citation strings. "
              "Also bundled inside GROBID's training resources if this host is down."),
    ),
    Dataset(
        key="fluxcim",
        name="FLUX-CiM (CS / Health Sci / Social Sci citation sets, Cortez et al. 2007/2009)",
        track="ME",
        method="request",
        url="https://homepages.dcc.ufmg.br/~mirella/",  # lab page; dataset not openly mirrored
        contact="Cortez / Goncalves et al. (UFMG / UFAM) - request via the authors' lab pages",
        note=("Never released as a stable public download. CS=300 refs, HS=2000 refs, SS set. "
              "Treat as best-effort: email the authors or substitute CORA/UMass for the ME demo."),
    ),

    # --------------------------- Key-Insights Extraction --------------------------- #
    Dataset(
        key="sonal_gupta",
        name="Sonal-Gupta FTD dataset (focus / technique / domain, 462-475 ACL abstracts)",
        track="KIE",
        method="http",
        url="https://nlp.stanford.edu/pubs/FTDDataset_v1.txt",
        note="Single annotated text file. Table 44 entry. Stanford NLP host is live.",
    ),
    Dataset(
        key="acl_rd_tec_1",
        name="ACL-RD-TEC 1.0 (terminology, computational linguistics)",
        track="KIE",
        method="git",
        url="https://github.com/languagerecipes/the-acl-rd-tec",
        note="Table 44 link. Older v1 corpus of annotated CL terms.",
    ),
    Dataset(
        key="acl_rd_tec_2",
        name="ACL-RD-TEC 2.0 (QasemiZadeh & Schumann 2016, 300 annotated abstracts)",
        track="KIE",
        method="git",
        url="https://github.com/languagerecipes/acl-rd-tec-2.0",
        note="The version the survey's ACL-RD-TEC entity table (Table 36) is built on. Grab both v1 and v2.",
    ),
    Dataset(
        key="scienceie",
        name="ScienceIE / SemEval-2017 Task 10 (500 passages: Task/Process/Material)",
        track="KIE",
        method="git",
        url="https://github.com/UKPLab/semeval2017-scienceie",
        note=("Repo holds the eval scripts + references. The raw brat-format train/dev/test "
              "zips live on https://scienceie.github.io/resources.html - this script prints that "
              "link so you can drop the zips into the cloned data/ folder."),
    ),
    Dataset(
        key="ranis",
        name="Typed Entity & Relation Recognition - RANIS (Tateisi et al. 2016, EN 400 abstracts)",
        track="KIE",
        method="git",
        url="https://github.com/mynlp/ranis",
        git_subpath="EN/data",
        note="Table 44 'Typed Entity Recognition'. English data under EN/data (250 ACL + 150 SemEval-2010).",
    ),
    Dataset(
        key="dr_inventor",
        name="Dr. Inventor corpus (41 computer-graphics papers, sentence-level CoreSC-style)",
        track="KIE",
        method="request",
        url="http://sempub.taln.upf.edu/dricorpus",
        contact="TALN-UPF - on-demand download form on the dricorpus page",
        note="Table 44 marks this 'on demand'. Fill the request form on the TALN-UPF page.",
    ),
    Dataset(
        key="art_corpus",
        name="ART / CoreSC corpus (SAPIENTA, 225-265 chemistry+biochem papers)",
        track="KIE",
        method="request",
        url="https://research.aber.ac.uk/en/datasets/the-art-corpus/",
        contact="Maria Liakata - m.liakata@warwick.ac.uk (all 265 papers on request)",
        note=("Table 44 'ART project'. The Aberystwyth/SAPIENTA download moved behind an email "
              "request; you must contact the maintainer to receive the tarball."),
    ),
    Dataset(
        key="mazea",
        name="MAZEA - Multi-label Argumentative Zoning, English Abstracts (Dayrell et al. 2012)",
        track="KIE",
        method="manual",
        url="http://www.nilc.icmc.usp.br/mazea-web/",
        note=("645 PE + 690 LH abstracts, multi-label sentence scheme (Table 35). Hosted as a web "
              "tool at NILC-USP; check the site for the corpus link or contact NILC if the page is down."),
    ),
]


# --------------------------------------------------------------------------- #
# Fetch helpers
# --------------------------------------------------------------------------- #

def _run(cmd: list[str]) -> tuple[int, str]:
    """Run a command, return (returncode, combined-output)."""
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        return proc.returncode, (proc.stdout + proc.stderr).strip()
    except FileNotFoundError:
        return 127, f"command not found: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, "timed out after 600s"


def fetch_git(ds: Dataset, dest: Path) -> None:
    if shutil.which("git") is None:
        ds.status, ds.detail = "error", "git is not installed (apt-get install git / brew install git)"
        return
    target = dest / ds.key
    if target.exists() and any(target.iterdir()):
        ds.status, ds.detail = "skipped", f"already present at {target}"
        return
    target.mkdir(parents=True, exist_ok=True)

    # First attempt: normal shallow clone.
    rc, out = _run(["git", "clone", "--depth", "1", ds.url, str(target)])
    if rc != 0:
        # Known failure mode on some hosts/networks: HTTP/2 RPC errors. Retry over HTTP/1.1.
        shutil.rmtree(target, ignore_errors=True)
        target.mkdir(parents=True, exist_ok=True)
        rc, out = _run(["git", "-c", "http.version=HTTP/1.1", "clone", "--depth", "1", ds.url, str(target)])

    if rc == 0:
        ds.status = "ok"
        ds.detail = f"cloned to {target}"
        if ds.git_subpath:
            ds.detail += f" (data under {ds.key}/{ds.git_subpath})"
    else:
        ds.status, ds.detail = "error", out[-400:] or "git clone failed"


def fetch_http(ds: Dataset, dest: Path, retries: int = 3) -> None:
    target_dir = dest / ds.key
    target_dir.mkdir(parents=True, exist_ok=True)
    fname = ds.url.split("/")[-1] or f"{ds.key}.dat"
    target = target_dir / fname
    if target.exists() and target.stat().st_size > 0:
        ds.status, ds.detail = "skipped", f"already present at {target}"
        return

    req = urllib.request.Request(ds.url, headers={"User-Agent": "ie-survey-downloader/1.0"})
    last_err = ""
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=120) as resp, open(target, "wb") as fh:
                shutil.copyfileobj(resp, fh)
            size = target.stat().st_size
            if size == 0:
                raise IOError("downloaded 0 bytes")
            ds.status, ds.detail = "ok", f"saved {size:,} bytes to {target}"
            return
        except (urllib.error.URLError, IOError, TimeoutError) as exc:
            last_err = f"attempt {attempt}/{retries}: {exc}"
    ds.status, ds.detail = "error", last_err


def mark_manual(ds: Dataset) -> None:
    ds.status = "manual"
    bits = [f"open {ds.url}"]
    if ds.contact:
        bits.append(f"contact: {ds.contact}")
    ds.detail = " | ".join(bits)


# --------------------------------------------------------------------------- #
# Reporting
# --------------------------------------------------------------------------- #

def write_reports(datasets: list[Dataset], out: Path) -> None:
    manifest = {
        "source_paper": "Nasar, Jaffry & Malik (2018), Information extraction from scientific articles: a survey",
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "output_root": str(out.resolve()),
        "datasets": [asdict(d) | {"status": d.status, "detail": d.detail} for d in datasets],
    }
    (out / "MANIFEST.json").write_text(json.dumps(manifest, indent=2))

    order = {"ok": 0, "skipped": 1, "manual": 2, "request": 2, "error": 3, "pending": 4}
    rows = sorted(datasets, key=lambda d: (order.get(d.status, 9), d.track, d.key))
    lines = [
        "# IE-survey datasets - download report",
        "",
        f"_Generated {manifest['generated_utc']} - output root: `{out.resolve()}`_",
        "",
        "| Status | Track | Dataset | Where / next step |",
        "|---|---|---|---|",
    ]
    badge = {"ok": "DONE", "skipped": "DONE (cached)", "manual": "ACTION NEEDED",
             "request": "ACTION NEEDED", "error": "FAILED", "pending": "-"}
    for d in rows:
        step = d.detail.replace("|", "/")
        lines.append(f"| {badge.get(d.status, d.status)} | {d.track} | {d.name} | {step} |")
    lines += [
        "",
        "## What still needs a human",
        "",
        "- **ART / CoreSC corpus**: email m.liakata@warwick.ac.uk to receive the tarball.",
        "- **Dr. Inventor**: fill the request form at http://sempub.taln.upf.edu/dricorpus",
        "- **FLUX-CiM**: not publicly mirrored - request from the original authors, or substitute CORA/UMass.",
        "- **CORA / UMass / MAZEA**: direct-from-source pages (links above); CORA is also covered by the ParsCit clone.",
        "- **ScienceIE raw labels**: drop the brat zips from https://scienceie.github.io/resources.html into `scienceie/data/`.",
    ]
    (out / "download_report.md").write_text("\n".join(lines))


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #

def main() -> int:
    ap = argparse.ArgumentParser(description="Download datasets from the Nasar et al. 2018 IE survey.")
    ap.add_argument("--out", default="./ie_survey_datasets", help="output root directory")
    ap.add_argument("--only", choices=["ME", "KIE"], help="restrict to one track")
    ap.add_argument("--list", action="store_true", help="print the catalogue and exit")
    ap.add_argument("--dry-run", action="store_true", help="plan only, touch no network")
    args = ap.parse_args()

    datasets = [d for d in REGISTRY if not args.only or d.track == args.only]

    if args.list:
        print(f"{'KEY':<14}{'TRACK':<6}{'METHOD':<9}NAME")
        print("-" * 100)
        for d in datasets:
            print(f"{d.key:<14}{d.track:<6}{d.method:<9}{d.name}")
        auto = sum(d.method in ("git", "http") for d in datasets)
        print("-" * 100)
        print(f"{len(datasets)} datasets: {auto} auto-fetchable, {len(datasets) - auto} need a manual/request step.")
        return 0

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    print(f"Output root: {out.resolve()}\n")

    for d in datasets:
        if args.dry_run:
            d.status, d.detail = "pending", f"[dry-run] would use method '{d.method}' on {d.url}"
            print(f"  [plan] {d.key:<14} {d.method:<8} {d.url}")
            continue

        print(f"  -> {d.key:<14} ({d.method})")
        if d.method == "git":
            fetch_git(d, out)
        elif d.method == "http":
            fetch_http(d, out)
        elif d.method in ("manual", "request"):
            mark_manual(d)
        print(f"     {d.status.upper()}: {d.detail}")

    write_reports(datasets, out)
    ok = sum(d.status in ("ok", "skipped") for d in datasets)
    todo = sum(d.status in ("manual", "request") for d in datasets)
    err = sum(d.status == "error" for d in datasets)
    print(f"\nDone. {ok} fetched/cached, {todo} need a manual step, {err} errors.")
    print(f"See {out / 'download_report.md'} and {out / 'MANIFEST.json'}.")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
