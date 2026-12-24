"""Development check: the Indian rules and the full checker on the Ridham115 audited synthetic set
(CC BY 4.0, written by other people with other models). Usage: score_rules_on_ridham.py <csv> [--show N]"""
import re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.india_rules import INDIA_RULES
from src.scam_assistant import check_message

NEG = r"\b(?:never|not|don't|do not|no need to|कभी नहीं|न करें|na karein|mat karein)\b"
frame = pd.read_csv(sys.argv[1])
frame = frame[frame.language.isin(["en", "hi", "hinglish"])]
show = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 0
hits = Counter()
fp_examples = []
for _, row in frame.iterrows():
    for title, pattern, _, _ in INDIA_RULES:
        m = re.search(pattern, row.text, re.I | re.S)
        if m and not re.search(NEG, row.text[max(0, m.start() - 35):m.start()], re.I):
            hits[(title, row.label)] += 1
            if row.label == "safe":
                fp_examples.append((title, m.group(0)[:50], row.text[:150]))
for title, *_ in INDIA_RULES:
    print(f"{title[:48]:50} scam {hits[(title, 'scam')]:4}  safe {hits[(title, 'safe')]:4}")
verdicts = Counter()
for _, row in frame.iterrows():
    verdicts[(row.language, row.label, check_message(row.text)["assessment"])] += 1
for language in ("en", "hi", "hinglish"):
    for label in ("scam", "safe"):
        part = {k[2]: v for k, v in verdicts.items() if k[0] == language and k[1] == label}
        print(language, label, dict(sorted(part.items())))
for e in fp_examples[:show]:
    print("  FP", e)
