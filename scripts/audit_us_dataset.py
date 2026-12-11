"""Offline US-labeled EMSCAD dataset audit. No download, row text or personal data output."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

FIELDS = ("title","company_profile","description","requirements","benefits")
MAX_BYTES = 128 * 1024 * 1024
US = re.compile(r"^(?:US|USA|United States)(?:$|,)",re.I)

def audit(path):
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("CSV exceeds 128 MiB")
    counts=Counter()
    groups={}
    with path.open(encoding="utf-8-sig",newline="") as handle:
        reader=csv.DictReader(handle)
        if not set((*FIELDS,"location","fraudulent")) <= set(reader.fieldnames or ()):
            raise ValueError("Expected raw EMSCAD columns, including explicit location")
        for row in reader:
            counts["rows"]+=1
            if not US.match((row["location"] or "").strip()):
                counts["outside_or_unknown_scope"]+=1
                continue
            label=row["fraudulent"]
            if label not in ("0","1"):
                counts["invalid_label"]+=1
                continue
            text=" ".join(" ".join(row[field] or "" for field in FIELDS).lower().split())
            if not text:
                counts["empty_text"]+=1
                continue
            key=hashlib.sha256(text.encode()).hexdigest()
            entry=groups.setdefault(key,Counter())
            entry[label]+=1
            counts["us_labeled_rows"]+=1
    for group in groups.values():
        counts["exact_duplicate_rows"]+=sum(group.values())-1
        if len(group)>1:
            counts["conflicting_label_groups"]+=1
            continue
        counts["unique_fraud" if "1" in group else "unique_legitimate"]+=1
    return dict(sorted(counts.items()))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv",type=Path)
    args=parser.parse_args()
    print(json.dumps(audit(args.csv),indent=2))
