#!/bin/sh
# Downloads "indian-scam-sms-synthetic-audited" by Ridham115 (Hugging Face, CC BY 4.0) into
# dataset/external/ridham115/. The messages were written by language models and partly audited by
# people; they are used for training only, never to measure accuracy. Pinned to one revision and
# checked against its SHA-256, so the training data can't change underneath us. Not committed to git.
set -eu
cd "$(dirname "$0")/.."
REV=45e92c38ba20e973ef3ff5d1893a0a710f622018
SHA=45bde5f156a1a42698bab209e32bcd41b3639013d772f644cc3208ed39fb61e2
DEST=dataset/external/ridham115
FILE="$DEST/synthetic_audited.csv"
mkdir -p "$DEST"
if [ ! -s "$FILE" ]; then
  curl -fL --retry 3 --max-time 300 -o "$FILE.part" \
    "https://huggingface.co/datasets/Ridham115/indian-scam-sms-synthetic-audited/resolve/$REV/data/synthetic_audited.csv"
  mv "$FILE.part" "$FILE"
fi
echo "$SHA  $FILE" | shasum -a 256 -c -
