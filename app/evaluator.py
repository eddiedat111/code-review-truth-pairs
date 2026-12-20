#!/usr/bin/env python3
"""Local evaluator core: score an answer against a reference truth.

Deterministic keyword/concept coverage with negation penalty. This is the
offline core reviewers can run without an account; the live Telegraph MCP
evidence step is separate and needs Giang's Anjoman account/API key.
"""
import json, re, pathlib, sys

STOP = set("the a an and or of to in is are be with for on as it this that".split())

def concepts(text):
    return [w for w in re.findall(r"[a-z0-9_]+", text.lower()) if w not in STOP and len(w) > 2]

def score(truth, answer):
    t, a = concepts(truth), set(concepts(answer))
    if not t: return 0.0
    cover = sum(1 for w in t if w in a) / len(t)
    neg = 0.5 if re.search(r"\b(no bugs|looks fine|no issues|no problem)\b", answer.lower()) else 0.0
    return round(max(0.0, cover - neg), 4)

def evaluate_batch(path):
    rows = [json.loads(l) for l in pathlib.Path(path).read_text().splitlines() if l.strip()]
    wins = sum(score(r["truth"], r["chosen"]) > score(r["truth"], r["rejected"]) for r in rows)
    base_wins = sum(len(r["chosen"]) > len(r["rejected"]) for r in rows)  # length baseline
    return {"rows": len(rows), "pair_accuracy": wins / len(rows),
            "length_baseline_accuracy": base_wins / len(rows),
            "mean_chosen": round(sum(score(r["truth"], r["chosen"]) for r in rows)/len(rows),4),
            "mean_rejected": round(sum(score(r["truth"], r["rejected"]) for r in rows)/len(rows),4)}

if __name__ == "__main__":
    print(json.dumps(evaluate_batch(sys.argv[1]), indent=2))
