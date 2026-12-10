# ---- modul uas/evaluation.py ----
import numpy as np


def umass(top_words, X_bin, vocab_index):
    """u_mass (Mimno dkk., 2011): rata-rata log((D(wi,wj)+1)/D(wj)) untuk j < i, urutan peringkat."""
    idx = [vocab_index[w] for w in top_words if w in vocab_index]
    if len(idx) < 2:
        return float("nan")
    sub = X_bin[:, idx]
    sub = (sub > 0).astype(np.int64)
    co = np.asarray((sub.T @ sub).todense()) if hasattr(sub, "todense") else sub.T @ sub
    df = np.diag(co)
    vals = [np.log((co[i, j] + 1) / df[j]) for i in range(1, len(idx)) for j in range(i) if df[j] > 0]
    return float(np.mean(vals)) if vals else float("nan")


def diversity(keywords):
    words = [w for ws in keywords.values() for w in ws]
    return len(set(words)) / len(words) if words else float("nan")


def evaluate(portal, r):
    vocab_index = {w: i for i, w in enumerate(r.vocab)}
    scores = [umass(ws, r.X_count, vocab_index) for ws in r.keywords.values()]
    return dict(portal=portal, model=r.model, n_topics=len(r.keywords),
                umass_mean=float(np.nanmean(scores)) if scores else float("nan"),
                diversity=diversity(r.keywords),
                outlier_pct=float(100 * (np.asarray(r.doc_topic) == -1).mean()))