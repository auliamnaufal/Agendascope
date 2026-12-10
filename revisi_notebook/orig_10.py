# ---- modul uas/neural.py ----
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


def fit_bertopic(docs_tok, embeddings, k=12, top_n=10, seed=42, min_cluster_size=30):
    """BERTopic: UMAP + HDBSCAN(min_cluster_size=30), dirapatkan ke tepat k topik (di luar outlier).

    Kata kunci memakai tokenisasi & kosakata yang sama dengan LDA/NMF (vocabulary tetap),
    sehingga c-TF-IDF tidak memakai filter df pada level topik.
    """
    from bertopic import BERTopic
    from sklearn.cluster import HDBSCAN
    from umap import UMAP

    cv = make_vectorizer("count")
    Xc = cv.fit_transform(docs_tok)
    vocab = cv.get_feature_names_out()
    tm = BERTopic(
        umap_model=UMAP(n_neighbors=15, n_components=5, min_dist=0.0, metric="cosine", random_state=seed),
        hdbscan_model=HDBSCAN(min_cluster_size=min_cluster_size, metric="euclidean",
                              cluster_selection_method="eom"),
        vectorizer_model=make_vectorizer("count", vocabulary=cv.vocabulary_),
        top_n_words=top_n, calculate_probabilities=False, verbose=False,
    )
    topics, _ = tm.fit_transform(list(docs_tok), embeddings)
    # BERTopic menghitung outlier (-1) sebagai satu "topik" saat merapatkan,
    # jadi targetnya k + 1 bila ada outlier agar tersisa tepat k topik nyata.
    n_found = len(set(topics) - {-1})
    if n_found > k:
        tm.reduce_topics(list(docs_tok), nr_topics=k + (1 if -1 in set(topics) else 0))
    doc_topic = np.asarray(tm.topics_, dtype=int)
    probs = getattr(tm, "probabilities_", None)
    if probs is None:
        doc_weight = np.ones(len(doc_topic))
    else:
        probs = np.asarray(probs, dtype=float)
        doc_weight = probs.max(axis=1) if probs.ndim == 2 else probs
    keywords = {}
    for t in sorted(set(doc_topic.tolist()) - {-1}):
        words = [w for w, _ in (tm.get_topic(t) or []) if w][:top_n]
        keywords[t] = words
    extra = dict(n_topics=len(keywords), outlier_pct=float(100 * (doc_topic == -1).mean()))
    return TopicResult("bertopic", keywords, doc_topic, doc_weight, Xc, vocab, extra)