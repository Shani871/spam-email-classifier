"""The Indian scam dataset: held-out evaluation set, training rows, rules and their translations."""
import json
import re
from difflib import SequenceMatcher
from pathlib import Path

import pandas as pd
import pytest

from src.india_rules import INDIA_RULES, INDIA_RULE_TITLES, LOCALIZATIONS
from src.multilingual import EVIDENCE_LOCALIZATIONS
from src.scam_assistant import check_message

ROOT = Path(__file__).resolve().parents[1]
EVAL = json.loads((ROOT / "data" / "indian_evaluation_set.json").read_text(encoding="utf-8"))
WRITTEN = pd.read_csv(ROOT / "dataset" / "indian" / "spamguard_written.csv")


def _items():
    return EVAL["items"] if isinstance(EVAL, dict) else EVAL


def test_evaluation_set_is_balanced_across_languages():
    items = _items()
    assert len(items) == 120
    for language in ("English", "Hindi", "Hinglish"):
        rows = [i for i in items if i["language"] == language]
        assert sum(i["ground_truth"] == "scam" for i in rows) == 20
        assert sum(i["ground_truth"] == "legitimate" for i in rows) == 20
    assert len({i["id"] for i in items}) == len(items)


def test_training_rows_are_not_copies_of_evaluation_messages():
    eval_texts = [i["text"].lower() for i in _items()]
    for text in WRITTEN["text"].str.lower():
        closest = max(SequenceMatcher(None, text, other).ratio() for other in eval_texts)
        assert closest < 0.8, text


def test_written_training_rows_are_well_formed():
    assert set(WRITTEN["label"]) == {"spam", "ham"}
    assert set(WRITTEN["language"]) <= {"English", "Hindi", "Hinglish"}
    assert not WRITTEN["text"].duplicated().any()


def test_every_rule_compiles_and_has_hindi_and_hinglish_text():
    assert set(LOCALIZATIONS) == INDIA_RULE_TITLES
    for title, pattern, weight, advice in INDIA_RULES:
        re.compile(pattern)
        assert 0 < weight <= 70 and advice
        for language in ("Hindi", "Hinglish"):
            assert EVIDENCE_LOCALIZATIONS[title][language]["title"]
            assert EVIDENCE_LOCALIZATIONS[title][language]["advice"]


@pytest.mark.parametrize("text", [
    "Accept the PhonePe request and enter your UPI PIN to receive Rs 2,000.",
    "This is CBI. You are under digital arrest. Stay on video call and transfer the amount.",
    "Install AnyDesk and tell me the code so I can process your refund.",
    "आपका पार्सल कस्टम पर रोका गया है, 450 रुपये शुल्क भरें।",
])
def test_rules_fire_on_any_category(text):
    titles = {e["title"] for e in check_message(text)["evidence"]}
    assert titles & INDIA_RULE_TITLES


def test_a_warning_against_sharing_does_not_trigger_the_rule():
    result = check_message("Kotak Bank: never share your UPI PIN to receive money. We will never ask for it.")
    assert "UPI PIN requested to receive money" not in {e["title"] for e in result["evidence"]}
