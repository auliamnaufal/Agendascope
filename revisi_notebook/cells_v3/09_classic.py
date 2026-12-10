# ---- modul uas/classic.py ----
"""Representasi per portal + model baseline LDA (Count) dan NMF (TF-IDF)."""
from dataclasses import dataclass, field

import numpy as np
from sklearn.decomposition import NMF, LatentDirichletAllocation


@dataclass
class PortalData:
    """Semua representasi satu portal (dihitung sekali, dipakai semua model & konfigurasi)."""
    portal: str
    docs_tok: list          # teks sudah ditokenisasi (token dipisah spasi)
    cv: object              # CountVectorizer acuan (ngram 1-2, min_df=5, max_df=0.5)
    Xc: object              # matriks Count dok x kosakata -> LDA + acuan evaluasi semua model
    vocab: np.ndarray
    Xt: object              # TF-IDF dengan kosakata sama -> NMF
    emb: np.ndarray         # embedding dokumen bge-m3 (dok x 1024)
    sel: np.ndarray         # indeks kolom kosakata model neural (NEURAL_VOCAB df tertinggi)
    rho: np.ndarray = None  # embedding kata untuk ETM (|sel| x 1024)
    X_bin: object = None    # Xc biner (csc) untuk koherensi

    def __post_init__(self):
        self.X_bin = (self.Xc > 0).astype(np.int64).tocsc()


@dataclass
class TopicResult:
    model: str
    keywords: dict          # topic -> list kata kunci urut peringkat
    doc_topic: np.ndarray   # topik per dokumen (-1 = outlier / tanpa topik)
    doc_weight: np.ndarray  # bobot topik terpilih per dokumen
    X_count: object         # matriks Count acuan portal (sama untuk semua model)
    vocab: np.ndarray
    params: dict = field(default_factory=dict)
    doc_dist: np.ndarray = None   # distribusi topik per dokumen (dipakai LDA-BERT)
    extra: dict = field(default_factory=dict)


def neural_vocab(Xc, n):
    """Indeks n kolom dengan frekuensi dokumen tertinggi (urut indeks asli)."""
    df = np.asarray((Xc > 0).sum(axis=0)).ravel()
    return np.sort(np.argsort(-df, kind="mergesort")[:n])


def dedup_keywords(ranked, top_n):
    """Ambil top_n kata dari daftar berperingkat, lewati kata yang berbagi token dengan kata yang sudah diambil.

    Contoh: iphone, iphone pro, pro, pro max -> iphone, pro. Unigram dan bigram yang memuatnya PASTI muncul
    bersama di dokumen yang sama, sehingga tanpa aturan ini NPMI menggelembung untuk model yang banyak memilih
    bigram (terutama NMF). Aturan yang sama dipakai semua model.
    """
    out, seen = [], set()
    for w in ranked:
        toks = set(str(w).split())
        if toks & seen:
            continue
        out.append(str(w)); seen |= toks
        if len(out) == top_n:
            break
    return out


def from_factors(name, H, W, P, top_n, params, vocab=None):
    """TopicResult dari matriks topik-kata H (k x V) dan dokumen-topik W (n x k)."""
    vocab = P.vocab if vocab is None else vocab
    k = H.shape[0]
    ranked = {i: [str(vocab[j]) for j in np.argsort(-H[i])[:5 * top_n]] for i in range(k)}
    keywords = {i: dedup_keywords(ranked[i], top_n) for i in range(k)}
    raw = {i: ranked[i][:top_n] for i in range(k)}
    W = np.asarray(W, dtype=float)
    s = W.sum(axis=1, keepdims=True)
    dist = np.divide(W, s, out=np.zeros_like(W), where=s > 0)
    doc_topic = np.where(s.ravel() > 0, W.argmax(axis=1), -1)
    return TopicResult(name, keywords, doc_topic, dist.max(axis=1), P.Xc, P.vocab, dict(params), dist,
                       dict(keywords_raw=raw))


def fit_lda(P, params, ctx, seed=42, top_n=10):
    k = params["k"]
    est = LatentDirichletAllocation(n_components=k, doc_topic_prior=params.get("doc_topic_prior"),
                                    learning_method="batch", max_iter=LDA_MAX_ITER, random_state=seed)
    W = est.fit_transform(P.Xc)
    return from_factors("lda", est.components_, W, P, top_n, params)


def fit_nmf(P, params, ctx, seed=42, top_n=10):
    loss = params.get("beta_loss", "frobenius")
    est = NMF(n_components=params["k"], init="nndsvda", beta_loss=loss,
              solver="cd" if loss == "frobenius" else "mu", random_state=seed, max_iter=500)
    W = est.fit_transform(P.Xt)
    return from_factors("nmf", est.components_, W, P, top_n, params)
