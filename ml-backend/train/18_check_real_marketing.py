"""
Check v3 on real legitimate marketing mail: CEAS label-0 emails with an
unsubscribe-style footer. Test only; nothing is trained here.
"""
import sys
import pandas as pd
import joblib
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE))
from preprocessing import clean_email_text
from verdict import verdicts

model = joblib.load(BASE / "models" / "email_model_v3.pkl")
vec = joblib.load(BASE / "models" / "tfidf_vectorizer_v3.pkl")

ceas = pd.read_csv(BASE / "data" / "external" / "CEAS_08.csv").dropna(subset=["label"])
ceas = ceas[ceas["label"].astype(int) == 0].copy()          # legitimate only
ceas["text"] = (ceas["subject"].fillna("") + " " + ceas["body"].fillna("")).apply(clean_email_text)
ceas["verdict"] = verdicts(model.predict_proba(vec.transform(ceas["text"])))

footer = ceas["text"].str.contains(r"unsubscribe|opt out|opt-out|manage your preferences",
                                   case=False, regex=True)
print(f"CEAS legit emails: {len(ceas)} | with an unsubscribe-style footer: {footer.sum()}")
print("\nVerdicts for legit mail WITH an unsubscribe footer (want: not phishing):")
print((ceas[footer]["verdict"].value_counts(normalize=True) * 100).round(1))
print("\nVerdicts for legit mail WITHOUT one:")
print((ceas[~footer]["verdict"].value_counts(normalize=True) * 100).round(1))

bad = ceas[ceas["verdict"] == "phishing"]
print(f"\nLegit emails given a red phishing verdict: {len(bad)}. Most common subjects:")
print(bad["subject"].fillna("").str[:80].value_counts().head(15).to_string())