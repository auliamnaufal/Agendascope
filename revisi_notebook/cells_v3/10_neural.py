# ---- modul uas/neural.py ----
"""Embedding bge-m3 + model berbasis clustering embedding (BERTopic-HDBSCAN dan BERTopic-KMeans)."""
import hashlib
import os

import numpy as np


def _digest(texts):
    h = hashlib.md5()
    for t in texts:
        h.update(t.encode("utf-8")); h.update(b"\x00")
    return h.hexdigest()


def embed(texts, cache_path, model_name="BAAI/bge-m3", max_seq_length=2048, batch_size=8):
    """Embedding kalimat utuh; disimpan ke cache .npy (+ .md5 isi teks) agar run ulang tidak menghitung lagi."""
    digest = _digest(texts)
    if os.path.exists(cache_path) and os.path.exists(cache_path + ".md5"):
        with open(cache_path + ".md5") as f:
            if f.read().strip() == digest:
                return np.load(cache_path)
    import torch
    from sentence_transformers import SentenceTransformer
    device = "cuda" if torch.cuda.is_available() else "cpu"
    m = SentenceTransformer(model_name, device=device)
    if device == "cuda":
        m.half()
    m.max_seq_length = max_seq_length
    e = m.encode(list(texts), batch_size=batch_size, normalize_embeddings=True,
                 show_progress_bar=True, convert_to_numpy=True).astype(np.float32)
    np.save(cache_path, e)
    with open(cache_path + ".md5", "w") as f:
        f.write(digest)
    del m
    if device == "cuda":
        torch.cuda.empty_cache()
    return e


class Precomputed:
    """Pengganti UMAP di BERTopic: mengembalikan hasil reduksi yang sudah dihitung (dipakai ulang antarkonfigurasi)."""
    def __init__(self, Z):
        self.Z = Z

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        return self.Z


def umap_reduce(P, n_neighbors, ctx, seed=42):
    """UMAP 5 dimensi, di-cache per (portal, n_neighbors, seed); seed ikut kunci agar uji 3 seed benar-benar acak ulang."""
    key = (P.portal, n_neighbors, seed)
    cache = ctx.setdefault("umap", {})
    if key not in cache:
        from umap import UMAP
        cache[key] = UMAP(n_neighbors=n_neighbors, n_components=5, min_dist=0.0, metric="cosine",
                          random_state=seed).fit_transform(P.emb)
    return cache[key]


def bertopic_on(P, embeddings, reduced, cluster_model, name, params, top_n=10, k_max=None):
    """BERTopic dengan reduksi siap pakai + model cluster apa pun; kata kunci c-TF-IDF memakai kosakata acuan."""
    from bertopic import BERTopic
    tm = BERTopic(umap_model=Precomputed(reduced), hdbscan_model=cluster_model,
                  vectorizer_model=make_vectorizer("count", vocabulary=P.cv.vocabulary_),
                  top_n_words=5 * top_n, calculate_probabilities=False, verbose=False)
    topics, _ = tm.fit_transform(list(P.docs_tok), embeddings)
    # outlier (-1) ikut dihitung sebagai satu "topik" saat dirapatkan -> target k_max + 1
    if k_max is not None and len(set(topics) - {-1}) > k_max:
        tm.reduce_topics(list(P.docs_tok), nr_topics=k_max + (1 if -1 in set(topics) else 0))
    doc_topic = np.asarray(tm.topics_, dtype=int)
    ranked = {t: [w for w, _ in (tm.get_topic(t) or []) if w] for t in sorted(set(doc_topic.tolist()) - {-1})}
    keywords = {t: dedup_keywords(ws, top_n) for t, ws in ranked.items()}
    extra = dict(n_topics=len(keywords), outlier_pct=float(100 * (doc_topic == -1).mean()),
                 keywords_raw={t: ws[:top_n] for t, ws in ranked.items()})
    return TopicResult(name, keywords, doc_topic, np.ones(len(doc_topic)), P.Xc, P.vocab, dict(params), None, extra)


def fit_bertopic(P, params, ctx, seed=42, top_n=10):
    """Baseline BERTopic: UMAP + HDBSCAN; jumlah topik ditentukan HDBSCAN (dibatasi K_MAX)."""
    from sklearn.cluster import HDBSCAN
    Z = umap_reduce(P, params["n_neighbors"], ctx, seed)
    hdb = HDBSCAN(min_cluster_size=params["min_cluster_size"], metric="euclidean", cluster_selection_method="eom")
    return bertopic_on(P, P.emb, Z, hdb, "bertopic", params, top_n, k_max=K_MAX)


def fit_bertopic_kmeans(P, params, ctx, seed=42, top_n=10):
    """Hybrid: embedding semantik (bge-m3 + UMAP) + K-Means k tetap + c-TF-IDF leksikal; tanpa outlier."""
    from sklearn.cluster import KMeans
    Z = umap_reduce(P, params["n_neighbors"], ctx, seed)
    km = KMeans(n_clusters=params["k"], n_init=10, random_state=seed)
    return bertopic_on(P, P.emb, Z, km, "bertopic_kmeans", params, top_n)
