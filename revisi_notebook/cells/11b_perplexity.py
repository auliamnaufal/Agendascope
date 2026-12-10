# ---- modul uas/perplexity.py ----
"""Perplexity held-out untuk model probabilistik (PLSA, LDA, CombinedTM) + eksperimen prior Dirichlet.

Protokol (document completion; Wallach dkk., 2009, varian "paruh pertama"):
1. 10% dokumen tiap portal disisihkan sebagai data uji; model dilatih ulang pada 90% sisanya
   dengan konfigurasi terbaiknya.
2. Token tiap dokumen uji dipotong di tengah URUTANNYA: paruh A (awal artikel) dipakai untuk menaksir
   distribusi topik dokumen (theta), paruh B (akhir artikel) dipakai untuk menilai.
3. perplexity = exp( - sum log P(w_B | theta_A) / jumlah token B ). Makin rendah makin baik.
Pemotongan berdasarkan urutan (bukan acak per kata) dipilih agar CombinedTM adil: embedding bge-m3 untuk
dokumen uji dihitung ULANG dari teks paruh A saja. Embedding dokumen utuh berisi informasi kata paruh B
(kebocoran) dan membuat perplexity CombinedTM tampak jauh lebih baik daripada seharusnya. Teks paruh A berupa
token hasil preprocessing (bukan kalimat asli), jadi angkanya sedikit konservatif untuk CombinedTM.
Ketiga model memakai KOSAKATA YANG SAMA (NEURAL_VOCAB kata dengan df tertinggi) agar angkanya sebanding.
LSA, NMF, BERTopic, dan BERTopic-KMeans tidak menghasilkan distribusi probabilitas kata, jadi tidak punya perplexity.
"""
import os
import numpy as np
import scipy.sparse as sp


def holdout_split(n, frac, seed=42):
    rng = np.random.default_rng(seed)
    idx = rng.permutation(n)
    n_test = max(1, int(round(frac * n)))
    return np.sort(idx[n_test:]), np.sort(idx[:n_test])


def completion_split(P, rows):
    """Potong token tiap dokumen di tengah urutannya -> (A, B) matriks hitungan + teks paruh A (untuk embedding)."""
    first, second = [], []
    for i in rows:
        tok = P.docs_tok[i].split()
        h = len(tok) // 2
        first.append(" ".join(tok[:h])); second.append(" ".join(tok[h:]))
    A = sp.csr_matrix(P.cv.transform(first)[:, P.sel], dtype=np.float64)
    B = sp.csr_matrix(P.cv.transform(second)[:, P.sel], dtype=np.float64)
    return A, B, first


def _perplexity(logp_fn, B):
    """logp_fn(rows, cols) -> log P(w|d) untuk sel (rows, cols); B = matriks hitungan paruh penilaian."""
    B = sp.coo_matrix(B)
    ll = float((B.data * logp_fn(B.row, B.col)).sum())
    return float(np.exp(-ll / B.data.sum())), ll


def _logp_from(theta, phi):
    return lambda r, c: np.log(np.maximum(np.einsum("nk,nk->n", theta[r], phi[:, c].T), 1e-300))


def perplexity_heldout(model, P, params, seed=42, frac=HOLDOUT_FRAC):
    """Latih ulang `model` pada 90% dokumen (kosakata NEURAL_VOCAB), hitung perplexity document completion pada 10%."""
    tr, te = holdout_split(P.Xc.shape[0], frac, seed)
    X = sp.csr_matrix(P.Xc[:, P.sel], dtype=np.float64)
    Xtr = X[tr]
    A, B, text_a = completion_split(P, te)
    k = params["k"]
    if model == "lda":
        from sklearn.decomposition import LatentDirichletAllocation
        est = LatentDirichletAllocation(n_components=k, doc_topic_prior=params.get("doc_topic_prior"),
                                        learning_method="batch", max_iter=LDA_MAX_ITER, random_state=seed).fit(Xtr)
        phi = est.components_ / est.components_.sum(1, keepdims=True)
        theta = est.transform(A)
        return _perplexity(_logp_from(theta, phi), B)
    if model == "plsa":
        _, phi, _ = plsa_em(Xtr, k, iters=PLSA_MAX_ITER, tempering=params.get("tempering", 1.0), seed=seed)
        theta, _, _ = plsa_em(A, k, iters=50, seed=seed, Pw_z=phi)          # folding-in (P(w|z) dibekukan)
        return _perplexity(_logp_from(theta, phi), B)
    if model == "combinedtm":
        net = train_combinedtm(np.asarray(Xtr.todense(), np.float32), P.emb[tr], k,
                               hidden=params.get("hidden", 100), seed=seed)
        emb_a = embed(text_a, os.path.join(OUT, f"emb_ppl_{P.portal}{'_smoke' if SMOKE else ''}.npy"))
        theta = combinedtm_theta(net, np.asarray(A.todense(), np.float32), emb_a)
        logp = combinedtm_word_logprob(net, theta)                          # n_test x V
        return _perplexity(lambda r, c: logp[r, c], B)
    raise ValueError(f"{model} tidak punya perplexity")


def alpha_experiment(P, k, alphas, seed=42, top_n=10, thr=0.1):
    """LDA pada k tetap dengan beberapa nilai alpha: TQ + rata-rata jumlah topik berbobot >= thr per dokumen."""
    rows = []
    for a in alphas:
        r = fit_lda(P, dict(k=k, doc_topic_prior=a), {}, seed=seed, top_n=top_n)
        ev = evaluate(P.portal, r, P)
        rows.append(dict(portal=P.portal, k=k, alpha=(1.0 / k if a is None else a),
                         alpha_label=("1/k" if a is None else f"{a:g}"),
                         topik_per_dok=float((r.doc_dist >= thr).sum(1).mean()),
                         bobot_topik_utama=float(r.doc_dist.max(1).mean()),
                         npmi=ev["npmi_mean"], diversity=ev["diversity"], tq=ev["tq"]))
    return rows
