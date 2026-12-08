from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS

GIVEAWAY_WORDS |= {"python", "dev", "mailing", "commands", "additional", "paliourg"}

CALENDAR_WORDS = {"jan", "feb", "mar", "apr", "jun", "jul", "aug", "sep", "sept", "oct",
                  "nov", "dec", "january", "february", "march", "april", "june", "july",
                  "august", "september", "october", "november", "december",
                  "mon", "tue", "wed", "thu", "fri", "sat", "sun", "monday", "tuesday",
                  "wednesday", "thursday", "friday", "saturday", "sunday"}

STOP_WORDS = list(ENGLISH_STOP_WORDS.union(GIVEAWAY_WORDS, CALENDAR_WORDS))

def make_vectorizer():
    return TfidfVectorizer(
        max_features=50_000, ngram_range=(1, 2), min_df=3, max_df=0.9,
        sublinear_tf=True, stop_words=STOP_WORDS,
        token_pattern=r"(?u)\b[a-zA-Z]{2,}\b",
    )