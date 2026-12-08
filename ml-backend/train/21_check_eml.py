"""Run the email model on .eml files. Usage: python 21_check_eml.py <folder or file>"""
import sys, re, html
import numpy as np
import joblib
from pathlib import Path
from email import policy
from email.parser import BytesParser

BASE = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE))
from preprocessing import clean_email_text
from verdict import verdicts
from blocklist import is_blocked

model = joblib.load(BASE / "models" / "email_model_v4.pkl")
vec = joblib.load(BASE / "models" / "tfidf_vectorizer_v4.pkl")
terms = np.array(vec.get_feature_names_out())

def visible_text(msg):
    body = msg.get_body(preferencelist=("html", "plain"))
    if body is None:
        return ""
    t = body.get_content()
    if body.get_content_type() == "text/html":
        t = re.sub(r"(?is)<(style|script).*?</\1>", " ", t)
        t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return t

target = Path(sys.argv[1])
files = sorted(target.glob("*.eml")) if target.is_dir() else [target]
for f in files:
    with open(f, "rb") as fh:
        msg = BytesParser(policy=policy.default).parse(fh)
    text = clean_email_text(f"{msg['subject'] or ''} {visible_text(msg)}")
    X = vec.transform([text])
    p = model.predict_proba(X)[0]
    v = "suspicious (sender blocked)" if is_blocked(str(msg["from"])) else verdicts(p.reshape(1, -1))[0]
    contrib = X.toarray().ravel() * model.coef_[1]
    top = [terms[j] for j in contrib.argsort()[::-1][:6] if contrib[j] > 0]
    print(f"\n{f.name[:60]}\n  safe={p[0]:.2f} phishing={p[1]:.2f} promotion={p[2]:.2f} -> {v}")
    print("  pushing toward phishing:", ", ".join(top))