# ---- modul uas/tokens.py ----
import re

from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

_TOKEN = re.compile(r"[a-z0-9]*[a-z][a-z0-9]*")
_HYPHEN = re.compile(r"(?<=[a-z0-9])-(?=[a-z0-9])")


def load_stopwords(path):
    with open(path, encoding="utf-8") as f:
        words = {w.strip() for w in f if w.strip()}
    # tokenize() menggabung tanda hubung, jadi 'berkali-kali' juga dicocokkan sebagai 'berkalikali'
    return frozenset(words | {w.replace("-", "") for w in words})


def tokenize(text, stopwords):
    """Lowercase, gabung tanda hubung (e-commerce -> ecommerce), token berhuruf, tanpa stopword.

    Angka murni hilang ('2026'), token campuran tetap ('5g'). Tanpa stemming.
    """
    t = _HYPHEN.sub("", str(text).lower())
    return [w for w in _TOKEN.findall(t) if len(w) > 1 and w not in stopwords]


def make_vectorizer(kind, vocabulary=None, min_df=5, max_df=0.5):
    """Vectorizer untuk teks yang SUDAH ditokenisasi (token dipisah spasi), ngram 1-2."""
    cls = {"count": CountVectorizer, "tfidf": TfidfVectorizer}[kind]
    kw = dict(tokenizer=str.split, token_pattern=None, lowercase=False, ngram_range=(1, 2))
    if vocabulary is not None:
        return cls(vocabulary=vocabulary, **kw)
    return cls(min_df=min_df, max_df=max_df, **kw)