"""Offline evaluator for bilingual, evidence-grounded model outputs.
No network requests, credentials, production systems, or proprietary data.
"""
import argparse
import json
from pathlib import Path
from collections import defaultdict

REQUIRED = {"id", "language", "evidence", "expected_status", "expected_facts"}

def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

def evaluate(cases, predictions):
    by_id = {}
    for case in cases:
        if not REQUIRED <= case.keys():
            raise ValueError("Invalid test case")
        if case["id"] in by_id:
            raise ValueError("Duplicate case ID")
        by_id[case["id"]] = case
    predictions_by_id = {}
    for pred in predictions:
        if pred.get("id") not in by_id:
            raise ValueError("Unknown prediction ID")
        if pred["id"] in predictions_by_id:
            raise ValueError("Duplicate prediction ID")
        if not isinstance(pred.get("facts"), dict) or not isinstance(pred.get("citations"), list):
            raise ValueError("Invalid prediction schema")
        predictions_by_id[pred["id"]] = pred
    outcomes = defaultdict(list)
    for cid, case in by_id.items():
        pred = predictions_by_id.get(cid)
        if pred is None:
            score = dict(status=0, facts=0, citations=0, unsupported=0, complete=0)
        else:
            actual, expected = pred["facts"], case["expected_facts"]
            evidence_ids = case["evidence"].keys()
            facts_exact = actual == expected
            citations_valid = (
                all(isinstance(c, str) and c in evidence_ids for c in pred["citations"])
                and (not expected or bool(pred["citations"]))
            )
            unsupported = any(k not in expected or expected[k] != v for k, v in actual.items())
            score = dict(status=int(pred.get("status") == case["expected_status"]),
                         facts=int(facts_exact), citations=int(citations_valid),
                         unsupported=int(unsupported), complete=1)
        outcomes[case["language"]].append(score)
    all_scores = [x for scores in outcomes.values() for x in scores]
    def aggregate(scores):
        n = len(scores)
        return {"cases": n, **{k: round(sum(s[k] for s in scores)/n, 4)
                                for k in ("status", "facts", "citations", "unsupported", "complete")} } if n else {"cases": 0}
    return {"overall": aggregate(all_scores),
            "by_language": {k: aggregate(v) for k,v in sorted(outcomes.items())}}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cases", type=Path)
    p.add_argument("predictions", type=Path)
    args = p.parse_args()
    print(json.dumps(evaluate(load_jsonl(args.cases), load_jsonl(args.predictions)), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
