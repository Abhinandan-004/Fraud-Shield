"""
Step 2: build a manageable sample from the 365k-row dataset, clean it
the same way as before, and check for overlap with our other data.
"""
import sys
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE))
from preprocessing import clean_email_text

DATA = BASE / "data"
FRACTIONS = {0: 0.24, 1: 1.0, 2: 0.26}   # keep ALL phishing, sample the rest
NAMES = {0: "HAM", 1: "PHISH", 2: "SPAM"}

# 1. Read in chunks, sampling each class as we go
parts, text_col = [], None
for chunk in pd.read_csv(DATA / "external2" / "df.csv", chunksize=50_000):
    if text_col is None:
        text_col = next(c for c in chunk.columns
                        if c.lower() in ("text", "email", "body", "message"))
        print("Text column:", text_col)
    chunk = chunk[[text_col, "label"]].rename(columns={text_col: "text"}).dropna()
    for lab, frac in FRACTIONS.items():
        parts.append(chunk[chunk["label"] == lab].sample(frac=frac, random_state=42))
df = pd.concat(parts, ignore_index=True)
print("Sampled:", df.shape)

# 2. Clean exactly like the earlier model's data
df["text"] = df["text"].astype(str).apply(clean_email_text)
df = df[df["text"].str.len() >= 20].drop_duplicates(subset="text")
print("After cleaning + dedupe:", df.shape)

# 3. Overlap with our own train/test and with CEAS (built like script 07)
own = set(pd.read_csv(DATA / "train.csv")["text"]) | set(pd.read_csv(DATA / "test.csv")["text"])
ceas = pd.read_csv(DATA / "external" / "CEAS_08.csv")
ceas_text = set((ceas["subject"].fillna("") + " " + ceas["body"].fillna("")).apply(clean_email_text))

in_own, in_ceas = df["text"].isin(own), df["text"].isin(ceas_text)
print(f"\nOverlap with our train/test: {in_own.sum()}  | with CEAS: {in_ceas.sum()}")
print("CEAS overlap by class:\n", df[in_ceas]["label"].value_counts())
df = df[~in_own & ~in_ceas]

# 4. What did we get?
print("\nFinal class counts:\n", df["label"].value_counts().sort_index())
print("\nMedian length by class:\n", df.groupby("label")["text"].apply(lambda s: s.str.len().median()))
print("\nMentions 'enron' by class (old-corpus fingerprint):")
print(df.assign(e=df["text"].str.lower().str.contains("enron")).groupby("label")["e"].sum())

for lab, name in NAMES.items():
    print(f"\n--- 3 random {name} emails ---")
    for t in df[df["label"] == lab].sample(3, random_state=1)["text"]:
        print("*", t[:300], "\n")

df.to_csv(DATA / "big_sample.csv", index=False)
print("Saved data/big_sample.csv")