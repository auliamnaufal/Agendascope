# ---- modul uas/config.py ----
"""Konstanta global (dibekukan sebelum modelling; lihat RENCANA_UAS_6_SUMBER.md)."""

# nama berkas (boleh pola glob) yang dicari di /kaggle/input
PORTAL_FILES = {
    "kompas": "kompas.csv",
    "cnbc": "cnbc.csv",
    "suara": "suara.csv",
    "detik": "detik*.csv",          # mis. detikinet_2026_01_01_sd_11_15.csv
    "liputan6": "liputan6*.csv",    # liputan6.csv
}
SCHEMA = ["date", "link", "title", "text", "source"]
WINDOW = ("2026-01-01", "2026-11-30")
SEED = 42
TOP_N = 10
MIN_CHARS = 600

# ---- model V4: 7 model menurut taksonomi materi kelas (algebraic, probabilistic, neural) + hybrid ----
MODELS = ["lsa", "nmf", "plsa", "lda", "bertopic", "combinedtm", "bertopic_kmeans"]
MODEL_LABELS = {
    "lsa": "LSA", "nmf": "NMF", "plsa": "PLSA", "lda": "LDA", "bertopic": "BERTopic",
    "combinedtm": "CombinedTM", "bertopic_kmeans": "BERTopic-KMeans",
}
# keluarga sesuai taksonomi "Topic Modelling dan Document Clustering" (slide 10); hybrid = gabungan dua keluarga
MODEL_FAMILY = {"lsa": "algebraic", "nmf": "algebraic", "plsa": "probabilistic", "lda": "probabilistic",
                "bertopic": "neural", "combinedtm": "hybrid", "bertopic_kmeans": "hybrid"}
FAMILIES = ["algebraic", "probabilistic", "neural", "hybrid"]
FAMILY_LABELS = {"algebraic": "Aljabar", "probabilistic": "Probabilistik", "neural": "Neural", "hybrid": "Hybrid"}
MODEL_ROLE = {m: ("hybrid" if f == "hybrid" else "baseline") for m, f in MODEL_FAMILY.items()}
HYBRID_OF = {"combinedtm": "probabilistik (ProdLDA) + neural (embedding bge-m3)",
             "bertopic_kmeans": "neural (embedding bge-m3) + K-Means k tetap + c-TF-IDF leksikal"}

# ---- hyperparameter tuning (grid per model, dipilih per portal dengan TQ = NPMI x diversity) ----
# Anggaran SAMA: tepat 10 konfigurasi per model per portal (5 nilai k x 2 nilai hyperparameter kedua;
# BERTopic-HDBSCAN tidak punya k, jadi 2 n_neighbors x 5 min_cluster_size).
K_GRID = [8, 10, 12, 15, 20]
K_MAX = max(K_GRID)                 # BERTopic-HDBSCAN dirapatkan ke <= K_MAX topik
TUNING_GRID = {
    "lsa": dict(k=K_GRID, input=["tfidf", "count"]),                # matriks yang didekomposisi SVD
    "nmf": dict(k=K_GRID, beta_loss=["frobenius", "kullback-leibler"]),
    "plsa": dict(k=K_GRID, tempering=[1.0, 0.9]),                   # 1,0 = EM biasa; 0,9 = tempered EM (Hofmann, 1999)
    "lda": dict(k=K_GRID, doc_topic_prior=[None, 0.1]),           # None = 1/k (bawaan sklearn)
    "bertopic": dict(n_neighbors=[15, 30], min_cluster_size=[10, 15, 30, 50, 80]),
    "combinedtm": dict(k=K_GRID, hidden=[100, 200]),              # lebar lapisan encoder VAE
    "bertopic_kmeans": dict(k=K_GRID, n_neighbors=[15, 30]),
}
import itertools as _it
assert all(len(list(_it.product(*g.values()))) == 10 for g in TUNING_GRID.values()), "anggaran tuning harus 10"

# ---- aturan tolak (V4): konfigurasi degeneratif tidak boleh terpilih walau TQ-nya tinggi ----
# Ditetapkan dari eksperimen pendahuluan v3 (BERTopic Kompas: 5 topik, satu topik berisi 90% dokumen).
MAX_TOPIC_SHARE = 0.50     # tolak bila satu topik berisi > 50% dokumen
MIN_TOPICS = 5             # tolak bila jumlah topik < 5

# ---- uji kestabilan: model stokastik dijalankan ulang dengan 3 seed pada konfigurasi terbaiknya ----
SEEDS = [42, 7, 2026]
STOCHASTIC_MODELS = ["plsa", "lda", "bertopic", "combinedtm", "bertopic_kmeans"]
# LSA (SVD arpack) dan NMF (inisialisasi NNDSVDa) deterministik -> hasil sama untuk seed mana pun

# ---- perplexity (hanya model probabilistik: PLSA, LDA, CombinedTM) ----
PERPLEXITY_MODELS = ["plsa", "lda", "combinedtm"]
HOLDOUT_FRAC = 0.10        # 10% dokumen tiap portal disisihkan sebagai data uji
# ---- eksperimen prior Dirichlet (ilustrasi slide 25-31, tidak dipakai untuk memilih model) ----
ALPHA_GRID = [0.01, 0.1, None, 1.0]   # None = 1/k

NEURAL_VOCAB = 3000      # kosakata BoW untuk model neural (kata/bigram dengan df tertinggi)
NEURAL_EPOCHS = 80
LDA_MAX_ITER = 30
PLSA_MAX_ITER = 100
