"""Measure Job Detective against the EMSCAD fake job postings dataset.

EMSCAD (Employment Scam Aegean Dataset, University of the Aegean) holds
17,880 job ads posted through Workable in 2012-2014, 866 of them labelled
fraudulent. The Kaggle and Hugging Face copies are released under CC0.

The dataset is not stored in this repository. The script downloads it once
into a cache folder, or reads a copy you already have:

    python scripts/benchmark_emscad.py
    python scripts/benchmark_emscad.py --csv path/to/fake_job_postings.csv

A posting counts as flagged when Job Detective raises a high or moderate
scam warning sign on the text a job seeker sees (title, company profile,
description, requirements and benefits). Workplace concerns such as
commission-only pay are reported separately: they are worth clarifying but
appear on many genuine jobs, so they are not counted as scam detections.
"""

import argparse
import collections
import csv
import os
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from jobcat.detective_rules import DETECTIVE_RULES, RULES_VERSION  # noqa: E402
from jobcat.job_detective import analyze_job  # noqa: E402

# Fixed https URLs only, so the urlopen call below cannot be pointed elsewhere.
SOURCES = (
    "https://huggingface.co/datasets/victor/real-or-fake-fake-jobposting-prediction/resolve/main/fake_job_postings.csv",
    "https://raw.githubusercontent.com/abbylmm/fake_job_posting/main/data/fake_job_postings.csv",
)
TEXT_FIELDS = ("title", "company_profile", "description", "requirements", "benefits")
REQUIRED = set(TEXT_FIELDS) | {"job_id", "fraudulent"}
EXPECTED_ROWS = 17880


def cache_path():
    base = os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache"
    return Path(base) / "jobcat" / "fake_job_postings.csv"


def download(target):
    target.parent.mkdir(parents=True, exist_ok=True)
    for url in SOURCES:
        try:
            print(f"Downloading EMSCAD from {url.split('/')[2]} ...", file=sys.stderr)
            with urllib.request.urlopen(url, timeout=60) as response:  # nosec B310
                with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as part:
                    while chunk := response.read(1 << 20):
                        part.write(chunk)
            Path(part.name).replace(target)
            return target
        except OSError as error:
            print(f"  failed: {error}", file=sys.stderr)
    raise SystemExit("Could not download the dataset. Pass --csv with a local copy.")


def load(path):
    csv.field_size_limit(10**8)
    with open(path, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED - set(reader.fieldnames or ())
        if missing:
            raise SystemExit(f"{path} is not EMSCAD: missing columns {sorted(missing)}")
        rows = list(reader)
    if len(rows) != EXPECTED_ROWS:
        print(f"Warning: expected {EXPECTED_ROWS} rows, found {len(rows)}.", file=sys.stderr)
    return rows


def evaluate(rows):
    counts = {"fake": 0, "real": 0}
    flagged = {"fake": 0, "real": 0}
    workplace = {"fake": 0, "real": 0}
    by_rule = {"fake": collections.Counter(), "real": collections.Counter()}
    for row in rows:
        label = "fake" if row["fraudulent"] == "1" else "real"
        counts[label] += 1
        text = "\n\n".join(row[field] for field in TEXT_FIELDS if row[field])
        findings = analyze_job(text)["findings"] if text.strip() else []
        serious = [f for f in findings if f["severity"] in ("high", "moderate")]
        if any(f["kind"] == "scam" for f in serious):
            flagged[label] += 1
        if any(f["kind"] == "workplace" for f in serious):
            workplace[label] += 1
        for finding in findings:
            by_rule[label][finding["rule_id"]] += 1
    return counts, flagged, workplace, by_rule


def pct(part, whole, digits=1):
    return f"{part / whole:.{digits}%}" if whole else "n/a"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--csv", type=Path, help="local copy of fake_job_postings.csv")
    args = parser.parse_args()

    path = args.csv or cache_path()
    if not path.exists():
        if args.csv:
            raise SystemExit(f"{path} not found.")
        download(path)

    counts, flagged, workplace, by_rule = evaluate(load(path))
    caught, false_alarms = flagged["fake"], flagged["real"]

    print(f"Job Detective rules {RULES_VERSION} on EMSCAD ({counts['fake'] + counts['real']} postings)\n")
    print("| Measure | Result |")
    print("| --- | --- |")
    print(f"| Fake postings with a scam warning | {caught} of {counts['fake']} ({pct(caught, counts['fake'])}) |")
    print(f"| Real postings with a scam warning | {false_alarms} of {counts['real']} ({pct(false_alarms, counts['real'], 2)}) |")
    print(f"| Scam warnings that were on fake postings (precision) | {pct(caught, caught + false_alarms)} |")
    print(f"| Real postings with a workplace concern | {workplace['real']} of {counts['real']} ({pct(workplace['real'], counts['real'], 2)}) |")
    kinds = {rule["id"]: rule["kind"] for rule in DETECTIVE_RULES}
    print("\n| Rule | Kind | Fake postings | Real postings |")
    print("| --- | --- | --- | --- |")
    rules = set(by_rule["fake"]) | set(by_rule["real"])
    for rule in sorted(rules, key=lambda r: (-by_rule["fake"][r], by_rule["real"][r])):
        print(f"| {rule} | {kinds[rule]} | {by_rule['fake'][rule]} | {by_rule['real'][rule]} |")


if __name__ == "__main__":
    main()
