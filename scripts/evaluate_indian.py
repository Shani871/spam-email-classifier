"""Scores the checker on data/indian_evaluation_set.json (held out; synthetic).

A scam counts as caught when the verdict is "High risk" or "Needs verification"; "High risk" alone is
reported too. A genuine message counts as a false alarm when it gets "High risk", and as a caution when
it gets "Needs verification". Usage: .venv/bin/python scripts/evaluate_indian.py [--json out.json] [--misses]
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.scam_assistant import check_message  # noqa: E402

EVAL_PATH = ROOT / "data" / "indian_evaluation_set.json"


def evaluate(items):
    rows = []
    for item in items:
        result = check_message(item["text"], category=item.get("category", "General message"), sender=item.get("sender", ""))
        rows.append({"id": item["id"], "language": item["language"], "truth": item["ground_truth"],
                     "type": item["scam_type"], "assessment": result["assessment"], "score": result["score"]})
    summary = {}
    for language in ("English", "Hindi", "Hinglish", "All"):
        part = [r for r in rows if language == "All" or r["language"] == language]
        scams = [r for r in part if r["truth"] == "scam"]
        legit = [r for r in part if r["truth"] == "legitimate"]
        summary[language] = {
            "scams": len(scams),
            "caught": sum(r["assessment"] in {"High risk", "Needs verification"} for r in scams),
            "high_risk": sum(r["assessment"] == "High risk" for r in scams),
            "missed_unable": sum(r["assessment"] == "Unable to assess" for r in scams),
            "genuine": len(legit),
            "false_alarms": sum(r["assessment"] == "High risk" for r in legit),
            "cautions": sum(r["assessment"] == "Needs verification" for r in legit),
            "cleared": sum(r["assessment"] == "No strong warning found" for r in legit),
        }
    by_type = defaultdict(lambda: [0, 0])
    for r in rows:
        if r["truth"] == "scam":
            by_type[r["type"]][0] += 1
            by_type[r["type"]][1] += r["assessment"] == "High risk"
    return {"summary": summary, "high_risk_by_scam_type": {k: f"{v[1]}/{v[0]}" for k, v in sorted(by_type.items())}, "rows": rows}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json")
    parser.add_argument("--misses", action="store_true")
    args = parser.parse_args()
    report = evaluate(json.loads(EVAL_PATH.read_text(encoding="utf-8")))
    print(f"{'':10}{'scams':>6}{'caught':>8}{'high':>6}{'unable':>8}{'genuine':>9}{'false':>7}{'caution':>9}{'cleared':>9}")
    for language, s in report["summary"].items():
        print(f"{language:10}{s['scams']:>6}{s['caught']:>8}{s['high_risk']:>6}{s['missed_unable']:>8}{s['genuine']:>9}"
              f"{s['false_alarms']:>7}{s['cautions']:>9}{s['cleared']:>9}")
    print("High risk by scam type:", report["high_risk_by_scam_type"])
    if args.misses:
        for r in report["rows"]:
            wrong = (r["truth"] == "scam" and r["assessment"] != "High risk") or (r["truth"] == "legitimate" and r["assessment"] != "No strong warning found")
            if wrong:
                print(f"  {r['id']:22} {r['type']:24} {r['assessment']:24} {r['score']}")
    if args.json:
        Path(args.json).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
