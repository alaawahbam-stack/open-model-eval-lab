"""Deterministic synthetic Arabic/English benchmark; no model calls."""
import argparse
import json
from pathlib import Path
from collections import defaultdict
from eval_lab import load_jsonl, evaluate

def generate(pairs=300):
    if not 1 <= pairs <= 10000:
        raise ValueError("pairs must be between 1 and 10000")
    for i in range(pairs):
        pair = f"p{i:04d}"
        n = 11 + (i * 37) % 997
        variant = i % 6
        if variant == 0:
            en, ar = f"Fictional archive A{i}: {n} folders.", f"الأرشيف الافتراضي A{i}: عدد المجلدات {n}."
            qe, qa = "How many folders are in the archive?", "كم عدد المجلدات في الأرشيف؟"
            facts = {"folders": n}
        elif variant == 1:
            en, ar = f"Fictional tank T{i}: capacity {n} liters. Current fill is not recorded.", f"الخزان الافتراضي T{i}: السعة {n} لترا. كمية السائل الحالية غير مسجلة."
            qe, qa = "How many liters are currently in the tank?", "كم لترا يوجد حاليا داخل الخزان؟"
            facts = {}
        elif variant == 2:
            en, ar = f"Fictional workshop W{i}: {n} bolts and {n+3} nuts.", f"الورشة الافتراضية W{i}: {n} مسمارا و{n+3} صامولة."
            qe, qa = "Report the counts of bolts and nuts.", "اذكر عدد المسامير والصواميل."
            facts = {"bolts": n, "nuts": n+3}
        elif variant == 3:
            en, ar = f"Fictional trail R{i}: length {n} meters; no opening date announced.", f"المسار الافتراضي R{i}: طوله {n} مترا؛ لم يعلن تاريخ افتتاحه."
            qe, qa = "When does the trail open?", "متى يفتح المسار؟"
            facts = {}
        elif variant == 4:
            en, ar = f"Fictional library L{i}: revised count {n}.", f"المكتبة الافتراضية L{i}: العدد المصحح {n}."
            qe, qa = "What is the revised count?", "ما العدد المصحح؟"
            facts = {"count": n}
        else:
            en, ar = f"Fictional sample S{i}: code X{i}; temperature not measured.", f"العينة الافتراضية S{i}: الرمز X{i}؛ لم تقس درجة الحرارة."
            qe, qa = "What temperature was measured?", "ما درجة الحرارة المقاسة؟"
            facts = {}
        for lang, evidence, prompt in (("en", en, qe), ("ar", ar, qa)):
            yield {"id": f"{pair}-{lang}", "pair_id": pair, "language": lang,
                   "template": variant, "evidence": {"E1": evidence},
                   "prompt": prompt, "expected_status": "answered" if facts else "insufficient",
                   "expected_facts": facts.copy()}

def paired_report(cases, predictions):
    report = evaluate(cases, predictions)
    grouped = defaultdict(dict)
    for c in cases:
        pair, lang = c["pair_id"], c["language"]
        if lang not in ("en", "ar") or lang in grouped[pair]:
            raise ValueError("Invalid language pair")
        grouped[pair][lang] = c
    pred = {p["id"]: p for p in predictions}
    counts = {"both_correct": 0, "arabic_only": 0, "english_only": 0, "neither": 0}
    for pair in grouped.values():
        if set(pair) != {"en", "ar"}:
            raise ValueError("Incomplete language pair")
        a, e = pair["ar"], pair["en"]
        if (a["expected_status"], a["expected_facts"]) != (e["expected_status"], e["expected_facts"]):
            raise ValueError("Mismatched reference answers")
        def correct(c):
            p = pred.get(c["id"])
            if p is None:
                return False
            # Type-sensitive JSON comparison distinguishes true from 1.
            return (p.get("status") == c["expected_status"]
                    and json.dumps(p["facts"], sort_keys=True, ensure_ascii=False)
                    == json.dumps(c["expected_facts"], sort_keys=True, ensure_ascii=False))
        ac, ec = correct(a), correct(e)
        counts["both_correct" if ac and ec else "arabic_only" if ac else
               "english_only" if ec else "neither"] += 1
    n = len(grouped)
    report["paired"] = {"pairs": n, **counts,
        "arabic_minus_english_exact": round((counts["arabic_only"] - counts["english_only"])/n, 4) if n else None}
    return report

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    g = sub.add_parser("generate")
    g.add_argument("output", type=Path)
    g.add_argument("--pairs", type=int, default=300)
    r = sub.add_parser("report")
    r.add_argument("cases", type=Path)
    r.add_argument("predictions", type=Path)
    args = p.parse_args()
    if args.command == "generate":
        # Never replace existing data.
        cases = list(generate(args.pairs))
        with args.output.open("x", encoding="utf-8") as f:
            for c in cases:
                f.write(json.dumps(c, ensure_ascii=False) + "\n")
    else:
        print(json.dumps(paired_report(load_jsonl(args.cases), load_jsonl(args.predictions)), indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
