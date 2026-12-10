# ---- modul uas/evaluation.py + uas/tuning.py ----
"""Metrik kualitas topik dan grid search.

Semua metrik dihitung terhadap matriks Count acuan portal yang SAMA untuk 7 model, sehingga
sebanding antarmodel di dalam satu portal.
- u_mass (Mimno dkk., 2011)
- NPMI tingkat dokumen (Bouma, 2009; Lau, Newman & Baldwin, 2014): rentang [-1, 1], makin tinggi makin koheren
- diversity (Dieng dkk., 2020): proporsi kata unik di 10 kata kunci semua topik
- TQ = NPMI x diversity (Dieng dkk., 2020) -> kriteria pemilihan konfigurasi saat tuning
Kata kunci yang dievaluasi sudah bebas tumpang tindih token (dedup_keywords); NPMI versi mentah (npmi_raw)
tetap dilaporkan untuk menunjukkan besar penggelembungannya.
"""
import itertools
import json

import numpy as np


def _cooc(top_words, X_bin, vocab_index):
    idx = [vocab_index[w] for w in top_words if w in vocab_index]
    if len(idx) < 2:
        return None
    sub = X_bin[:, idx]
    co = np.asarray((sub.T @ sub).todense(), dtype=float)
    return co


def umass(top_words, X_bin, vocab_index):
    """rata-rata log((D(wi,wj)+1)/D(wj)) untuk j < i, urutan peringkat."""
    co = _cooc(top_words, X_bin, vocab_index)
    if co is None:
        return float("nan")
    df = np.diag(co)
    vals = [np.log((co[i, j] + 1) / df[j]) for i in range(1, len(co)) for j in range(i) if df[j] > 0]
    return float(np.mean(vals)) if vals else float("nan")


def npmi(top_words, X_bin, vocab_index):
    """NPMI(wi,wj) = log(P(wi,wj) / (P(wi)P(wj))) / -log P(wi,wj); pasangan tak pernah muncul bersama = -1."""
    co = _cooc(top_words, X_bin, vocab_index)
    if co is None:
        return float("nan")
    n = X_bin.shape[0]
    p = np.diag(co) / n
    vals = []
    for i in range(1, len(co)):
        for j in range(i):
            pij = co[i, j] / n
            if pij == 0:
                vals.append(-1.0)
            elif pij >= 1.0:
                vals.append(1.0)
            else:
                vals.append(np.log(pij / (p[i] * p[j])) / -np.log(pij))
    return float(np.mean(vals))


def diversity(keywords):
    words = [w for ws in keywords.values() for w in ws]
    return len(set(words)) / len(words) if words else float("nan")


def topic_shares(r):
    """(porsi topik terbesar terhadap semua dokumen, jumlah topik yang berisi >= 1 dokumen)."""
    dt = np.asarray(r.doc_topic)
    counts = np.bincount(dt[dt >= 0]) if (dt >= 0).any() else np.array([0])
    return float(counts.max() / len(dt)), int((counts > 0).sum())


def evaluate(portal, r, P):
    vocab_index = P.__dict__.setdefault("_vocab_index", {w: i for i, w in enumerate(P.vocab)})
    kw = list(r.keywords.values())
    um = [umass(ws, P.X_bin, vocab_index) for ws in kw]
    nm = [npmi(ws, P.X_bin, vocab_index) for ws in kw]
    npmi_mean = float(np.nanmean(nm)) if nm else float("nan")
    div = diversity(r.keywords)
    raw = (r.extra or {}).get("keywords_raw") or {}
    nm_raw = [npmi(ws, P.X_bin, vocab_index) for ws in raw.values()]
    max_share, n_used = topic_shares(r)
    alasan = []
    if max_share > MAX_TOPIC_SHARE:
        alasan.append(f"topik terbesar {100 * max_share:.0f}% dok > {100 * MAX_TOPIC_SHARE:.0f}%")
    if len(r.keywords) < MIN_TOPICS:
        alasan.append(f"{len(r.keywords)} topik < {MIN_TOPICS}")
    return dict(portal=portal, model=r.model, family=MODEL_FAMILY.get(r.model, ""),
                role=MODEL_ROLE.get(r.model, ""), n_topics=len(r.keywords), n_topics_used=n_used,
                npmi_mean=npmi_mean,
                npmi_raw=float(np.nanmean(nm_raw)) if nm_raw else float("nan"),
                umass_mean=float(np.nanmean(um)) if um else float("nan"),
                diversity=div, tq=npmi_mean * div,
                outlier_pct=float(100 * (np.asarray(r.doc_topic) == -1).mean()),
                max_topic_share=max_share, ditolak=bool(alasan), alasan_tolak="; ".join(alasan),
                params=json.dumps(r.params))


def iter_grid(grid):
    keys = list(grid)
    for vals in itertools.product(*[grid[k] for k in keys]):
        yield dict(zip(keys, vals))


FIT = {"lsa": fit_lsa, "nmf": fit_nmf, "plsa": fit_plsa, "lda": fit_lda, "bertopic": fit_bertopic,
       "combinedtm": fit_combinedtm, "bertopic_kmeans": fit_bertopic_kmeans}


def tune_model(model, P, grid, ctx, seed=42, top_n=10, log=print):
    """Coba semua konfigurasi; kembalikan (hasil terbaik, eval terbaik, baris tuning).

    Terbaik = TQ tertinggi di antara konfigurasi yang LOLOS aturan tolak (topik terbesar <= MAX_TOPIC_SHARE dan
    jumlah topik >= MIN_TOPICS). Bila semua konfigurasi ditolak, TQ tertinggi tetap dipakai dan ditandai.
    """
    rows, cand = [], []
    for params in iter_grid(grid):
        r = FIT[model](P, params, ctx, seed=seed, top_n=top_n)
        ev = evaluate(P.portal, r, P)
        rows.append(ev)
        log(f"  {P.portal:9s} {model:16s} {json.dumps(params):48s} k={ev['n_topics']:>2d} "
            f"NPMI={ev['npmi_mean']:+.3f} div={ev['diversity']:.2f} TQ={ev['tq']:+.3f} "
            f"maks={100 * ev['max_topic_share']:4.0f}%{'  DITOLAK: ' + ev['alasan_tolak'] if ev['ditolak'] else ''}")
        cand.append((r, ev))
    ok = [c for c in cand if not c[1]["ditolak"]]
    pool = ok or cand
    best, best_ev = max(pool, key=lambda c: c[1]["tq"])
    best_ev = dict(best_ev, semua_ditolak=not ok)
    return best, best_ev, rows


def seed_runs(model, P, params, ctx, seeds, base_ev, top_n=10):
    """Latih ulang konfigurasi terbaik dengan seed lain -> daftar eval (seed pertama = hasil tuning, tidak dilatih ulang)."""
    rows = [dict(base_ev, seed=seeds[0])]
    for s in seeds[1:]:
        r = FIT[model](P, params, ctx, seed=s, top_n=top_n)
        rows.append(dict(evaluate(P.portal, r, P), seed=s))
    return rows
