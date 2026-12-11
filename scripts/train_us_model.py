"""Offline experimental US recruitment classifier. Standard library only.

Train a binary-feature multinomial Naive Bayes baseline on raw EMSCAD.
No network, pickle, location features, or production activation.
"""
import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from audit_us_dataset import FIELDS, MAX_BYTES, US

VERSION = "us-text-nb-v1"
LIMIT = 20000
VOCAB_LIMIT = 5000
SEED = "jobcat-us-baseline-v1"
TOKEN = re.compile(r"[a-z][a-z0-9]{1,39}", re.ASCII)
# Remove contact/URL strings before tokenization; never export their values.
CONTACT = re.compile(r"https?://\S+|www\.\S+|\S+@\S+|\b(?:\+?1[ .-]?)?(?:\(\d{3}\)|\d{3})[ .-]?\d{3}[ .-]?\d{4}\b", re.I)

def normalize(value):
    return " ".join(value.lower().split())

def tokens(text):
    return set(TOKEN.findall(CONTACT.sub(" ",text[:LIMIT]).lower()))

def load_rows(path):
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("CSV exceeds 128 MiB")
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not set((*FIELDS,"location","fraudulent")) <= set(reader.fieldnames or ()):
            raise ValueError("Expected raw EMSCAD columns")
        for row in reader:
            if not US.match((row["location"] or "").strip()) or row["fraudulent"] not in ("0","1"):
                continue
            text = "\n".join(row[field] or "" for field in FIELDS)
            if not text.strip():
                continue
            key = hashlib.sha256(normalize(text).encode()).hexdigest()
            # Company profile is a grouping proxy, not a verified employer ID.
            profile = normalize(row["company_profile"] or "")
            group = "profile:" + hashlib.sha256(profile.encode()).hexdigest() if profile else "text:" + key
            groups[key].append((text,int(row["fraudulent"]),group))
    result=[]
    for key, rows in sorted(groups.items()):
        if len({r[1] for r in rows}) != 1:
            continue
        # Identical normalized text implies the same normalized profile in ordinary EMSCAD.
        # Exclude ambiguous group assignments rather than allow cross-fold duplication.
        if len({r[2] for r in rows}) != 1:
            continue
        result.append(rows[0])
    return result

def split(rows):
    folds = {"train":[],"validation":[],"test":[]}
    for row in rows:
        bucket = int(hashlib.sha256((SEED+row[2]).encode()).hexdigest()[:8],16)%10
        folds["train" if bucket < 6 else "validation" if bucket < 8 else "test"].append(row)
    for name, fold in folds.items():
        if {row[1] for row in fold} != {0,1}:
            raise ValueError("Both labels required in each split: "+name)
    return folds

def train(rows):
    classes = Counter()
    counts = [Counter(),Counter()]
    frequency = Counter()
    for text,label,_ in rows:
        terms=tokens(text)
        counts[label].update(terms)
        frequency.update(terms)
        classes[label]+=1
    vocab = [word for word,count in sorted(frequency.items(),key=lambda x:(-x[1],x[0])) if count>=3][:VOCAB_LIMIT]
    if not vocab or min(classes[0],classes[1])==0:
        raise ValueError("Insufficient training data")
    totals=[sum(counts[i][w] for w in vocab)+len(vocab) for i in (0,1)]
    weights={w:round(math.log((counts[1][w]+1)/totals[1])-math.log((counts[0][w]+1)/totals[0]),8) for w in vocab}
    return {"schema":VERSION,"bias":math.log(classes[1]/classes[0]),"weights":weights}

def score(model,text):
    value=model["bias"]+sum(model["weights"].get(w,0) for w in sorted(tokens(text)))
    return 1/(1+math.exp(-max(-60,min(60,value))))

def metrics(labels,flags):
    tp=fp=tn=fn=0
    for y,flag in zip(labels,flags,strict=True):
        if y and flag: tp+=1
        elif flag: fp+=1
        elif y: fn+=1
        else: tn+=1
    ratio=lambda a,b: round(a/b,6) if b else None
    return {"tp":tp,"fp":fp,"tn":tn,"fn":fn,"precision":ratio(tp,tp+fp),"recall":ratio(tp,tp+fn),"false_positive_rate":ratio(fp,fp+tn),"f1":ratio(2*tp,2*tp+fp+fn)}

def run(path):
    folds=split(load_rows(path))
    model=train(folds["train"])
    val=folds["validation"]
    labels=[r[1] for r in val]
    scores=[score(model,r[0]) for r in val]
    # Select on validation only; prefer higher threshold on ties.
    candidates=[i/20 for i in range(1,20)]
    threshold=max(candidates,key=lambda t:(metrics(labels,[s>=t for s in scores])["f1"] or 0,t))
    test=folds["test"]
    from jobcat.job_detective import analyze_job
    flags=[any(f["kind"]=="scam" and f["severity"] in ("high","moderate") for f in analyze_job(r[0][:LIMIT])["findings"]) for r in test]
    predictions=[score(model,r[0])>=threshold for r in test]
    ys=[r[1] for r in test]
    return {"schema":VERSION,"split_seed":SEED,"rows":{k:len(v) for k,v in folds.items()},
            "vocabulary_size":len(model["weights"]),"validation_threshold":threshold,
            "heldout":{"rules":metrics(ys,flags),"model":metrics(ys,predictions),
                       "either":metrics(ys,[a or b for a,b in zip(flags,predictions,strict=True)])},
            "notice":"Historical dataset only; scores not calibrated probabilities. No model artifact exported."}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv",type=Path)
    args=parser.parse_args()
    print(json.dumps(run(args.csv),indent=2))
