# ---- modul uas/corpus.py ----
import re
from urllib.parse import urlsplit

import pandas as pd



def article_id(url):
    """URL kanonik: tanpa skema, query, fragment, '/' akhir, dan 'www.'; huruf kecil."""
    s = urlsplit(str(url).strip())
    host = s.netloc.lower()
    host = host[4:] if host.startswith("www.") else host
    return host + s.path.lower().rstrip("/")


def norm_title(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", str(t).lower())).strip()


def build_corpus(data):
    """Bersihkan, buang duplikat, filter panjang & jendela waktu.

    Return (corpus, funnel, dropped). Urutan: dup_id -> dup_title -> short -> out_window.
    Jendela = irisan rentang tanggal semua portal, dipotong ke WINDOW.
    """
    if not data:
        raise ValueError("Tidak ada portal yang dimuat")
    staged, funnel, dropped = {}, {}, []

    def _drop(df, portal, reason):
        if len(df):
            dropped.append(pd.DataFrame(dict(portal=portal, link=df["link"].values,
                                             title=df["title"].values, reason=reason)))

    for portal, df in data.items():
        d = df.sort_values(["date", "link"], na_position="last").reset_index(drop=True).copy()
        d["text_clean"] = [clean_text(t, portal) for t in d["text"]]
        d["_aid"] = d["link"].map(article_id)
        d["_nt"] = d["title"].map(norm_title)
        f = dict(portal=portal, raw=len(d))
        m = d["_aid"].duplicated()
        _drop(d[m], portal, "dup_id"); f["dup_id"] = int(m.sum()); d = d[~m]
        m = d["_nt"].duplicated() & (d["_nt"] != "")
        _drop(d[m], portal, "dup_title"); f["dup_title"] = int(m.sum()); d = d[~m]
        m = d["text_clean"].str.len() < MIN_CHARS
        _drop(d[m], portal, "short"); f["short"] = int(m.sum()); d = d[~m]
        staged[portal], funnel[portal] = d, f

    spans = [(d["date"].min(), d["date"].max()) for d in staged.values() if d["date"].notna().any()]
    lo = max([pd.Timestamp(WINDOW[0])] + [a for a, _ in spans])
    hi = min([pd.Timestamp(WINDOW[1])] + [b for _, b in spans])

    parts = []
    for portal, d in staged.items():
        m = d["date"].isna() | (d["date"] < lo) | (d["date"] > hi)
        _drop(d[m], portal, "out_window")
        funnel[portal]["out_window"] = int(m.sum())
        d = d[~m].reset_index(drop=True)
        funnel[portal]["clean"] = len(d)
        d["doc_id"] = [f"{portal}-{i:05d}" for i in range(len(d))]
        d["portal"] = portal
        d["month"] = d["date"].dt.to_period("M").astype(str)
        parts.append(d[["doc_id", "portal", "date", "month", "link", "title", "text_clean"]])

    corpus = pd.concat(parts, ignore_index=True)
    corpus.attrs["window"] = (lo.strftime("%Y-%m-%d"), hi.strftime("%Y-%m-%d"))
    cols = ["portal", "raw", "dup_id", "dup_title", "short", "out_window", "clean"]
    funnel_df = pd.DataFrame([funnel[p] for p in staged])[cols]
    dropped_df = (pd.concat(dropped, ignore_index=True) if dropped
                  else pd.DataFrame(columns=["portal", "link", "title", "reason"]))
    return corpus, funnel_df, dropped_df