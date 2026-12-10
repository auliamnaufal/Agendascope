# ---- modul uas/classic.py ----
from dataclasses import dataclass, field

import numpy as np
from sklearn.decomposition import NMF, LatentDirichletAllocation



@dataclass
class TopicResult:
    model: str
    keywords: dict          # topic -> list kata kunci urut peringkat
    doc_topic: np.ndarray   # topik per dokumen (-1 = outlier / tanpa topik)
    doc_weight: np.ndarray  # bobot topik terpilih per dokumen
    X_count: object         # matriks Count (dok x kosakata) untuk evaluasi
    vocab: np.ndarray
    extra: dict = field(default_factory=dict)


def fit_classic(docs_tok, model, k=12, top_n=10, seed=42):
    """LDA (Count) atau NMF (TF-IDF) pada teks yang sudah ditokenisasi."""
    cv = make_vectorizer("count")
    Xc = cv.fit_transform(docs_tok)
    vocab = cv.get_feature_names_out()
    if model == "lda":
        est = LatentDirichletAllocation(n_components=k, learning_method="batch",
                                        random_state=seed, max_iter=50)
        W = est.fit_transform(Xc)
    elif model == "nmf":
        tv = make_vectorizer("tfidf", vocabulary=cv.vocabulary_)
        Xt = tv.fit_transform(docs_tok)
        est = NMF(n_components=k, init="nndsvda", random_state=seed, max_iter=500)
        W = est.fit_transform(Xt)
    else:
        raise ValueError(model)
    H = est.components_
    keywords = {i: [str(vocab[j]) for j in np.argsort(-H[i])[:top_n]] for i in range(k)}
    doc_topic = W.argmax(axis=1)
    doc_weight = W.max(axis=1)
    doc_topic = np.where(W.sum(axis=1) > 0, doc_topic, -1)
    return TopicResult(model, keywords, doc_topic, doc_weight, Xc, vocab)