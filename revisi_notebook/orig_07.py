# ---- modul uas/balance.py ----
import numpy as np
import pandas as pd


def _allocate(counts, n):
    """Jatah per bulan proporsional, largest remainder, tiap bulan >0 dapat >=1, total tepat n."""
    counts = counts.astype(int)
    if counts.sum() <= n:
        return counts.copy()
    q = counts * n / counts.sum()
    base = np.floor(q).astype(int)
    base = base.where(base >= 1, 1).where(base <= counts, counts)
    frac = (q - np.floor(q)).sort_values(ascending=False, kind="mergesort")
    diff = n - int(base.sum())
    guard = 0
    while diff != 0 and guard < 10 * len(counts) + n:
        guard += 1
        if diff > 0:
            for m in frac.index:
                if diff and base[m] < counts[m]:
                    base[m] += 1; diff -= 1
        else:
            for m in frac.index[::-1]:
                if diff and base[m] > 1:
                    base[m] -= 1; diff += 1
    return base


def stratified_subsample(corpus, seed=42):
    """Subsampel tiap portal ke N = jumlah dokumen portal terkecil, berstrata per bulan."""
    n = int(corpus.groupby("portal").size().min())
    parts = []
    for portal, g in corpus.groupby("portal", sort=True):
        alloc = _allocate(g.groupby("month").size(), n)
        for month, k in alloc.items():
            parts.append(g[g["month"] == month].sample(n=int(k), random_state=seed))
    out = pd.concat(parts).sort_values(["portal", "date", "doc_id"]).reset_index(drop=True)
    return out, n