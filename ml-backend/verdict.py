import numpy as np

def verdicts(P, t_phish=0.85, t_promo=0.5, t_susp=0.5):
    """P has shape (n, 3): [safe, phishing, promotion] probabilities."""
    P = np.asarray(P)
    out = np.full(len(P), "safe", dtype=object)
    out[P[:, 1] >= t_susp] = "suspicious"
    out[P[:, 2] >= t_promo] = "promotion"
    out[P[:, 1] >= t_phish] = "phishing"
    return out