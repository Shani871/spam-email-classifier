# SpamGuard AI

An evidence-led message checker for everyday people, students, job seekers, and small businesses. It combines an English spam classifier with heuristic checks for deceptive links, recruitment payments, suspicious attachment metadata, and changed invoice details.

## Main journey

1. **Check a message** — paste text, upload an `.eml` email file, compare earlier and current thread messages, review extracted screenshot/QR text, or select an email from a connected inbox.
2. **Understand the warning** — read the assessment, highlighted source sentences, actual link destinations, conversation differences (payment handles, reply routing, sensitive requests), and coverage limits. Observed evidence is separated from interpretation.
3. **Take action** — get relevant next steps, save a correction with consent, or perform a reversible Gmail label action.

Technical tools live in **Advanced**: modern detection evaluation benchmark, model comparison, preprocessing inspection, batch CSV checks, reviewed feedback releases and rollback, and private inbox monitoring. **Settings** contains Google connections, optional app-password scanning, privacy, deletion, and sender rules.

## On a phone

`/m/` is a light page made for phones. After adding it to the home screen on Android, a person can press and hold a WhatsApp or SMS message, tap **Share** and pick **SpamGuard** to see the result. It also takes pasted text and screenshots. It works without JavaScript, follows the phone's language (English, Hindi or Hinglish) and stores nothing. Run it locally with `.venv/bin/python -m uvicorn mobile.app:app --port 8502`, then open http://localhost:8502/m/. Android shows it in the share menu only when it is served over HTTPS and installed. iPhones don't support web share targets, so there it is paste-only.

## Run locally

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

For screenshot/QR support, install `requirements-images.txt`. macOS can use Apple Vision locally; other platforms need Tesseract and desired language data. Existing baseline models are included. If missing, explicitly train with `.venv/bin/python src/train.py`.

## Privacy and reliability

- Message checks run on the app server; no external AI service receives message contents by default.
- Credentials and private runtime data are scoped to the session; saved data is stored in the database under a hash of a verified account or a random guest session.
- Optional saved summaries exclude message bodies; corrections require consent and review.
- Secure Google sign-in uses an OIDC callback. Gmail tokens never appear in page URLs.
- Monitoring recommends actions without claiming emails were moved. Demo/live feeds are distinguished.
- Gmail must confirm an action before it is recorded as successful. Undo restores previous inbox/spam labels.
- Trusted sender rules do not suppress strong warnings.
- Reviewed corrections actually enter candidate training; evaluation gates and an atomic version manifest protect existing models, with rollback available.

## Evaluation and limits

The included models were trained on 125,917 messages: 9 public spam, phishing and legitimate-mail corpora (Zenodo record 8339691, CC BY 4.0), SMS, written modern examples, and 1,175 synthetic Indian SMS and WhatsApp-style messages in English, Hindi and Hinglish ([docs/DATASET_INDIAN.md](docs/DATASET_INDIAN.md)). On a 25,184-message held-out set the SVM flags 0.52% of legitimate mail as spam and catches 93.6% of spam; its spam threshold was set to keep false alarms low rather than at 0.5. For inbox scans, the app also reads your mail provider's sender authentication (DMARC), so genuine bank alerts and receipts are not flagged just for their wording. The corpora are mostly from 1997–2008: on a sample of present-day inbox mail, pasted text without sender details can still get "Needs verification". Method, results and limits are in [docs/MODEL_CARD.md](docs/MODEL_CARD.md). To retrain, run `sh scripts/fetch_public_corpora.sh` and `sh scripts/fetch_indian_corpus.sh` first.

Assessments are **No strong warning found**, **Needs verification**, **High risk**, or **Unable to assess**. A score is an indicator, not the probability of fraud. Filename checks are not malware scanning. Header checks use declared provider evidence, not new cryptographic verification. Rules for current Indian scams (digital arrest, UPI PIN requests, APK and screen-sharing apps, parcel and e-challan fees, task jobs and more) work in English, Hindi and Hinglish. On a held-out set of 120 synthetic messages, 49 of 60 scams are High risk and no genuine message is; Hindi messages with no warning sign get "Unable to assess". These examples were written by the same project as the rules, so real-world accuracy is unknown. Invoice comparisons need supplied earlier/current text. Google authorization and real inbox actions require deployment configuration and live verification.

## Setup and testing

Read [deployment, authentication, OCR, storage, and release setup](docs/SETUP.md).

```sh
.venv/bin/python -m pytest tests -q
```

Tests use temporary private storage. They cover account separation, retention, feedback ingestion, release/rollback, failed Gmail actions, stable IMAP identifiers, preserved HTML links, job/invoice checks, and the three-step Streamlit journey.

## Deploy

A single-server Docker setup with HTTPS is included: copy `.env.example` to `.env`, set `DOMAIN`, and run `docker compose up -d --build`. Read [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) first, and [docs/PRODUCTION_READINESS.md](docs/PRODUCTION_READINESS.md) for what has and has not been verified. The image builds and starts in CI, but the full stack has not been run on a server; account data is stored in PostgreSQL (SQLite when running locally), and Google sign-in needs your own OAuth client and Google's verification.
