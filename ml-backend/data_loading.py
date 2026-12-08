import pandas as pd
from pathlib import Path
from preprocessing import clean_email_text

def load_modern(data_dir: Path, name: str) -> pd.DataFrame:
    for f in sorted((data_dir / "external3").rglob(name)):
        df = pd.read_csv(f)
        if "body" in df.columns:
            df["text"] = (df["subject"].fillna("") + " " + df["body"].fillna("")).apply(clean_email_text)
            df["group"] = (df["subject"].fillna("").str.lower()
                           .str.replace(r"[^a-z]+", " ", regex=True).str.strip())
            df = df[df["text"].str.len() >= 20].drop_duplicates(subset="text")
            return df[["text", "label", "group"]]
    raise FileNotFoundError(name)

def load_ceas(data_dir: Path) -> pd.DataFrame:
    df = pd.read_csv(data_dir / "external" / "CEAS_08.csv").dropna(subset=["label"])
    df["text"] = (df["subject"].fillna("") + " " + df["body"].fillna("")).apply(clean_email_text)
    df["label"] = df["label"].astype(int)
    df["group"] = (df["sender"].fillna("").str.extract(r"@([\w.-]+)")[0]
                   .fillna("unknown").str.lower())
    df["bulk_footer"] = df["text"].str.contains(
        r"unsubscribe|opt out|opt-out|manage your preferences", case=False, regex=True)
    return df[["text", "label", "group", "bulk_footer"]]