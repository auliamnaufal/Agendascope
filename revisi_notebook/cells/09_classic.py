# ---- modul uas/classic.py ----
"""Representasi per portal + model aljabar (LSA, NMF) dan probabilistik (PLSA, LDA).

Keluarga aljabar  : LSA (truncated SVD) dan NMF (faktorisasi non-negatif) -> X ~ W . H
Keluarga probabilistik: PLSA (EM, Hofmann 1999) dan LDA (prior Dirichlet, Blei dkk. 2003)
                        -> P(w|d) = sum_z P(w|z) P(z|d)
"""
from dataclasses import dataclass, field

import numpy as np
import scipy.sparse as sp
from sklearn.decomposition import NMF, LatentDirichletAllocation, TruncatedSVD


@dataclass
class PortalData:
    """Semua representasi satu portal (dihitung sekali, dipakai semua model & konfigurasi)."""
    portal: str
    docs_tok: list          # teks sudah ditokenisasi (token dipisah spasi)
    cv: object              # CountVectorizer acuan (ngram 1-2, min_df=5, max_df=0.5)
    Xc: object              # matriks Count dok x kosakata -> PLSA, LDA + acuan evaluasi semua model
    vocab: np.ndarray
    Xt: object              # TF-IDF dengan kosakata sama -> LSA, NMF
    emb: np.ndarray         # embedding dokumen bge-m3 (dok x 1024)
    sel: np.ndarray         # indeks kolom kosakata model neural (NEURAL_VOCAB df tertinggi)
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
    doc_dist: np.ndarray = None   # distribusi topik per dokumen (n x k)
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


def from_factors(name, H, W, P, top_n, params, vocab=None, extra=None):
    """TopicResult dari matriks topik-kata H (k x V) dan dokumen-topik W (n x k), keduanya non-negatif."""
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
                       dict(keywords_raw=raw, **(extra or {})))


# ---------------- keluarga ALJABAR ----------------
def fit_lsa(P, params, ctx, seed=42, top_n=10):
    """LSA: X ~ U S V^T (truncated SVD, Deerwester dkk., 1990); dokumen -> topik dari baris U.

    Bobot SVD bisa negatif dan tandanya sembarang. Tanda tiap komponen dibalik agar bagian positifnya yang
    paling dominan; kata kunci = bobot POSITIF terbesar, dokumen = komponen dengan skor positif terbesar
    (dokumen tanpa skor positif = -1). Kelemahan tafsiran ini yang mendorong lahirnya NMF.
    """
    X = P.Xt if params.get("input", "tfidf") == "tfidf" else P.Xc.astype(float)
    svd = TruncatedSVD(n_components=params["k"], algorithm="arpack", random_state=seed)
    # Dokumen memakai U (bukan U.S): dengan U.S komponen pertama (nilai singular terbesar = "dimensi umum")
    # selalu menang argmax sehingga satu topik menelan >60% dokumen (terdeteksi di uji smoke).
    Wd = svd.fit_transform(X) / svd.singular_values_[None, :]   # U  (n x k)
    H = svd.components_.copy()                # V^T  (k x V)
    flip = np.where(np.abs(H.max(axis=1)) >= np.abs(H.min(axis=1)), 1.0, -1.0)
    H *= flip[:, None]; Wd *= flip[None, :]
    neg_share = float((H < 0).mean())
    return from_factors("lsa", np.clip(H, 0, None), np.clip(Wd, 0, None), P, top_n, params,
                        extra=dict(neg_weight_share=neg_share, explained_var=float(svd.explained_variance_ratio_.sum())))


def fit_nmf(P, params, ctx, seed=42, top_n=10):
    loss = params.get("beta_loss", "frobenius")
    est = NMF(n_components=params["k"], init="nndsvda", beta_loss=loss,
              solver="cd" if loss == "frobenius" else "mu", random_state=seed, max_iter=500)
    W = est.fit_transform(P.Xt)
    r = from_factors("nmf", est.components_, W, P, top_n, params)
    r.extra["estimator"] = est
    return r


# ---------------- keluarga PROBABILISTIK ----------------
def _plsa_denominator(X, A, B, chunk=200_000):
    """sum_z A[d,z] B[z,w] hanya pada sel X yang tidak nol (X: csr)."""
    rows = np.repeat(np.arange(X.shape[0]), np.diff(X.indptr))
    cols = X.indices
    out = np.empty(len(cols), dtype=np.float64)
    for i in range(0, len(cols), chunk):
        r, c = rows[i:i + chunk], cols[i:i + chunk]
        out[i:i + chunk] = np.einsum("nk,nk->n", A[r], B[:, c].T)
    return out


def plsa_em(X, k, iters=100, tempering=1.0, seed=42, Pw_z=None, tol=1e-5):
    """PLSA dengan Expectation-Maximization (Hofmann, 1999).

    X: matriks Count (csr, dok x kata). Mengembalikan (P(z|d) n x k, P(w|z) k x V, log-likelihood per iterasi).
      E-step : P(z|d,w) ~ [P(z|d) P(w|z)]^beta        (beta = tempering; 1,0 = EM biasa)
      M-step : P(w|z) ~ sum_d n(d,w) P(z|d,w);   P(z|d) ~ sum_w n(d,w) P(z|d,w)
    Bila Pw_z diberikan, P(w|z) dibekukan dan hanya P(z|d) yang dipelajari (folding-in untuk data uji).
    Dihitung hanya pada sel tidak nol, setara dengan update multiplikatif NMF-KL (Ding dkk., 2008).
    """
    X = sp.csr_matrix(X, dtype=np.float64)
    rng = np.random.default_rng(seed)
    n, V = X.shape
    Pz_d = rng.random((n, k)) + 0.1
    Pz_d /= Pz_d.sum(1, keepdims=True)
    fixed = Pw_z is not None
    if not fixed:
        Pw_z = rng.random((k, V)) + 0.1
        Pw_z /= Pw_z.sum(1, keepdims=True)
    ll_hist, prev = [], None
    for _ in range(iters):
        A, B = Pz_d ** tempering, Pw_z ** tempering
        den = _plsa_denominator(X, A, B)
        Q = sp.csr_matrix((X.data / np.maximum(den, 1e-300), X.indices, X.indptr), shape=X.shape)
        new_d = A * (Q @ B.T)
        if not fixed:
            new_w = B * (Q.T @ A).T
            Pw_z = new_w / np.maximum(new_w.sum(1, keepdims=True), 1e-300)
        Pz_d = new_d / np.maximum(new_d.sum(1, keepdims=True), 1e-300)
        ll = float((X.data * np.log(np.maximum(_plsa_denominator(X, Pz_d, Pw_z), 1e-300))).sum())
        ll_hist.append(ll)
        if prev is not None and abs(ll - prev) < tol * abs(prev):
            break
        prev = ll
    return Pz_d, Pw_z, ll_hist


def fit_plsa(P, params, ctx, seed=42, top_n=10):
    Pz_d, Pw_z, ll = plsa_em(P.Xc, params["k"], iters=PLSA_MAX_ITER, tempering=params.get("tempering", 1.0),
                             seed=seed)
    return from_factors("plsa", Pw_z, Pz_d, P, top_n, params, extra=dict(loglik=ll[-1], iters=len(ll)))


def fit_lda(P, params, ctx, seed=42, top_n=10):
    k = params["k"]
    est = LatentDirichletAllocation(n_components=k, doc_topic_prior=params.get("doc_topic_prior"),
                                    learning_method="batch", max_iter=LDA_MAX_ITER, random_state=seed)
    W = est.fit_transform(P.Xc)
    r = from_factors("lda", est.components_, W, P, top_n, params)
    r.extra["estimator"] = est
    return r
