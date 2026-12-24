# Datasheet: Indian scam messages

What SpamGuard uses to learn and check present-day Indian SMS and WhatsApp scams, in English, Hindi (Devanagari) and Hinglish. Every message here is **synthetic**: written by people or by language models, not collected from real phones. No real, openly licensed corpus of modern Indian scam messages was found (December 2026). Numbers from these sets describe how the checker handles realistic examples. They are not real-world accuracy.

## The three parts

| Part | File | Rows | Used for | Written by |
|---|---|---|---|---|
| Held-out evaluation set | `data/indian_evaluation_set.json` (built by `scripts/indian_eval_source.py`) | 120: 20 scams and 20 genuine messages each in English, Hindi and Hinglish | Measuring the checker only, never training | This project |
| Project training rows | `dataset/indian/spamguard_written.csv` | 107: 61 scams, 46 genuine | Training the classifier | This project |
| Ridham115 corpus | `dataset/external/ridham115/synthetic_audited.csv` (downloaded by `scripts/fetch_indian_corpus.sh`, not committed) | 1,068 used (English 262, Hindi 167, Hinglish 639) of 1,580 | Training the classifier; checking the rules for false alarms | Others, with language models |

### Held-out evaluation set

18 scam types reported in public advisories (cybercrime.gov.in, CERT-In, RBI, PIB Fact Check, DoT): digital arrest, task and like-for-pay jobs, investment groups, UPI collect requests, bank KYC, electricity disconnection, e-challans, SIM and telecom threats, courier and customs holds, government schemes, credit card points, family emergencies on a new number, lotteries, loan fees, tax refunds, fake customer care, gas KYC and job fees. Each language has genuine counterparts for the same situations: real-looking UPI debit alerts, OTP messages that say not to share them, electricity bills, KYC reminders that send people to the branch, courier OTPs, e-challan receipts and family messages.

Phone numbers, account numbers and scam web addresses are invented. Genuine messages name real organisations and their real sites (for example bescom.co.in) because that is what real alerts look like.

### Project training rows

Written separately from the evaluation set, in different wording, to cover what the Ridham115 corpus lacks: digital arrest, remote-access apps, APK files, UPI PIN requests, family emergencies and task scams, plus genuine messages for the same situations. `tests/test_indian_dataset.py` checks that no row is a near copy (more than 80% similar) of an evaluation message.

### Ridham115 corpus

"indian-scam-sms-synthetic-audited" by Ridham115 on Hugging Face, licensed CC BY 4.0, pinned to revision `45e92c38ba20e973ef3ff5d1893a0a710f622018` and checked against SHA-256 `45bde5f1…fb61e2`. The messages were generated with Gemini and gpt-oss-120b and include hard negatives (genuine messages that look like scams). The authors audited part of it: 195 rows kept, 35 labels flipped, 1,350 not reviewed. SpamGuard uses the labels as published, English, Hindi and Hinglish rows only. Other languages in the corpus are left out because the app has no rules or translations for them yet.

Attribution: *Ridham115, indian-scam-sms-synthetic-audited, Hugging Face, CC BY 4.0.*

Rejected sources: CloveAI/india-spam-sms (templated rows that don't read like real messages), sidzzz07/scamshield-dataset (wrong labels, for example a bank phishing message marked genuine), GCT-100K (unclear origin, tabular), and sets with no licence.

## Results

The checker is the rules in `src/india_rules.py` and `src/scam_assistant.py` plus the classifier. "Caught" means "High risk" or "Needs verification". A false alarm is a genuine message shown as "High risk".

Held-out evaluation set, `.venv/bin/python scripts/evaluate_indian.py`:

| | Scams caught | Scams shown High risk | Scams Unable to assess | Genuine shown High risk | Genuine with a caution | Genuine cleared |
|---|---|---|---|---|---|---|
| Before (18 November classifier, earlier rules) | 20 of 60 | 2 | 19 | 1 | 3 | 36 |
| New rules, old classifier | 58 | 38 | 2 | 1 | 5 | 35 |
| New rules and retrained classifier | 58 | 49 | 2 | 0 | 5 | 36 |

By language with the new rules and classifier: English 19 of 20 scams High risk, Hinglish 19, Hindi 11. Hindi genuine messages are still all "Unable to assess" (one has a caution): the checker gives that answer for Devanagari text with no warning signs, instead of clearing it. Removing that rule would also show 2 Hindi scams as "No strong warning found", so it stays.

Classifier only, on the 20% test split of the Indian training rows (235 messages written by the same people and models as the training rows, so close to the training data): 3 of 115 genuine messages flagged, 30 of 120 scams missed.

## Why these numbers are optimistic

- The evaluation set, the training rows and the rules were all written by the same project, with the same idea of what scams look like.
- The rules were written after seeing which evaluation messages the old checker missed. They target scam types, not those exact messages, but the result on this set flatters them.
- The Ridham115 corpus was used to remove rules that fired on genuine messages. It is also in the training data, so it can't be used to measure the classifier.
- 120 messages is small: one message is close to 2 points in any per-language figure.

A fair test needs real messages that this project has never seen, labelled by someone else.

## Changing the data

- Don't add messages to the evaluation set after looking at results; write new ones in a separate file.
- Rebuild the evaluation file with `.venv/bin/python scripts/indian_eval_source.py`.
- Retrain with `sh scripts/fetch_indian_corpus.sh` (and the public corpora, see `MODEL_CARD.md`), then `.venv/bin/python src/train.py`.
- `scripts/score_rules_on_ridham.py <csv> --show 30` prints how often each rule fires on scam and genuine Ridham115 rows, with examples of false alarms.
