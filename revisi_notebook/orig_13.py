# ---- modul uas/agenda.py ----
"""Kesesuaian agenda: pemetaan topik -> istilah Trends, porsi bulanan, Spearman rho (bagian 8 rencana)."""
import re

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

TERMS = [
    "ai", "kecerdasan buatan", "chatgpt", "iphone", "android",
    "samsung", "xiaomi", "laptop", "internet", "5g",
    "wifi", "data pribadi", "keamanan siber", "hacker", "judi online",
    "pinjol", "e-commerce", "shopee", "tokopedia", "gojek",
    "ojek online", "mobil listrik", "starlink", "satelit", "robot",
    "bitcoin", "kripto", "netflix", "whatsapp", "telegram",
]
MIN_MONTHS = 6
MIN_SCORE = 1.0


def _tokens(s):
    return re.findall(r"[a-z0-9]+", str(s).lower().replace("-", ""))


def map_topic(keywords, terms=TERMS, min_score=MIN_SCORE, top=10):
    """Skor istilah = sum_k |token(k) & token(istilah)| / |token(istilah)| atas 10 kata kunci teratas.

    Tertinggi menang; seri -> skor berbobot peringkat (ov/peringkat) -> urutan daftar.
    Skor < min_score -> tidak dipetakan (term=None).
    """
    kws = [k for k in keywords if str(k).strip()][:top]
    best = dict(term=None, score=0.0, wscore=0.0, matched="")
    best_key = (0.0, 0.0, -len(terms))
    for order, term in enumerate(terms):
        tt = set(_tokens(term))
        score = wscore = 0.0
        matched = []
        for rank, k in enumerate(kws, start=1):
            ov = len(tt & set(_tokens(k))) / len(tt)
            if ov > 0:
                score += ov; wscore += ov / rank; matched.append(k)
        key = (round(score, 9), round(wscore, 9), -order)
        if key > best_key:
            best_key = key
            best = dict(term=term, score=score, wscore=round(wscore, 4), matched="|".join(matched))
    if best["score"] < min_score:
        best["term"] = None
    return best


def monthly_share(doc_topics):
    """Porsi bulanan = dok topik t di bulan m / semua dok portal di bulan m (outlier ikut di penyebut)."""
    d = doc_topics.copy()
    d["month"] = pd.to_datetime(d["date"]).dt.to_period("M").astype(str)
    tot = d.groupby(["portal", "model", "month"]).size().rename("n_month").reset_index()
    cnt = d.groupby(["portal", "model", "topic", "month"]).size().rename("n_topic").reset_index()
    keys = d[["portal", "model", "topic"]].drop_duplicates()
    grid = keys.merge(tot, on=["portal", "model"])
    out = grid.merge(cnt, on=["portal", "model", "topic", "month"], how="left")
    out["n_topic"] = out["n_topic"].fillna(0).astype(int)
    out["share"] = out["n_topic"] / out["n_month"]
    return out[["portal", "model", "topic", "month", "n_topic", "n_month", "share"]].sort_values(
        ["portal", "model", "topic", "month"]).reset_index(drop=True)


def bh_qvalues(p):
    p = np.asarray(p, float)
    q = np.full_like(p, np.nan)
    ok = ~np.isnan(p)
    if ok.sum() == 0:
        return q
    pv = p[ok]
    order = np.argsort(pv)
    ranked = pv[order] * ok.sum() / (np.arange(ok.sum()) + 1)
    ranked = np.minimum.accumulate(ranked[::-1])[::-1].clip(max=1)
    tmp = np.empty_like(pv)
    tmp[order] = ranked
    q[ok] = tmp
    return q


def agenda_fit(topics, doc_topics, trends, min_months=MIN_MONTHS):
    """topics: portal,model,topic,keywords ('a | b'); doc_topics: portal,model,date,topic; trends: term,month,interest."""
    tp = topics[topics["topic"].astype(int) != -1].reset_index(drop=True).copy()
    maps = [map_topic([k.strip() for k in str(kw).split("|")]) for kw in tp["keywords"]]
    tp = pd.concat([tp, pd.DataFrame(maps)], axis=1)
    sh = monthly_share(doc_topics)
    tr = trends.set_index(["term", "month"])["interest"]
    terms_avail = set(tr.index.get_level_values(0))
    rows = []
    for r in tp.itertuples():
        s = sh[(sh.portal == r.portal) & (sh.model == r.model) & (sh.topic == r.topic)].set_index("month")["share"]
        rho = pval = np.nan
        n = 0
        if r.term is not None and r.term in terms_avail:
            x = tr.loc[r.term]
            common = s.index.intersection(x.index)
            n = len(common)
            if n >= min_months and s[common].nunique() > 1 and x[common].nunique() > 1:
                rho, pval = spearmanr(s[common], x[common])
        rows.append(dict(rho=rho, p=pval, n_months=n, mean_share=s.mean() if len(s) else np.nan))
    tp = pd.concat([tp, pd.DataFrame(rows)], axis=1)
    tp["q_bh"] = np.nan
    for _, idx in tp.groupby(["portal", "model"]).groups.items():
        tp.loc[idx, "q_bh"] = bh_qvalues(tp.loc[idx, "p"].values)
    return tp, sh


def summarize(fit):
    out = []
    for (p, m), g in fit.groupby(["portal", "model"]):
        v = g.dropna(subset=["rho"]).sort_values("rho", ascending=False)
        top3 = "; ".join(f"t{int(r.topic)}->{r.term} ({r.rho:.2f})" for r in v.head(3).itertuples())
        out.append(dict(portal=p, model=m, n_topics=len(g), n_mapped=int(g["term"].notna().sum()),
                        n_with_rho=len(v), rho_mean=v["rho"].mean(), rho_median=v["rho"].median(),
                        n_sig_q05=int((v["q_bh"] < 0.05).sum()), n_months=int(g["n_months"].max()),
                        top3=top3))
    return pd.DataFrame(out)