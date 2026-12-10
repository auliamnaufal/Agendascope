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

# ---- model: 3 baseline + 5 hybrid (urutan penting: lda sebelum lda_bert) ----
BASELINE_MODELS = ["lda", "nmf", "bertopic"]
HYBRID_MODELS = ["combinedtm", "zeroshottm", "etm", "lda_bert", "bertopic_kmeans"]
MODELS = BASELINE_MODELS + HYBRID_MODELS
MODEL_LABELS = {
    "lda": "LDA", "nmf": "NMF", "bertopic": "BERTopic",
    "combinedtm": "CombinedTM", "zeroshottm": "ZeroShotTM", "etm": "ETM",
    "lda_bert": "LDA-BERT", "bertopic_kmeans": "BERTopic-KMeans",
}
MODEL_FAMILY = {"lda": "baseline", "nmf": "baseline", "bertopic": "baseline",
                "combinedtm": "hybrid", "zeroshottm": "hybrid", "etm": "hybrid",
                "lda_bert": "hybrid", "bertopic_kmeans": "hybrid"}

# ---- hyperparameter tuning (grid per model, dipilih per portal dengan TQ = NPMI x diversity) ----
# Anggaran SAMA: tepat 10 konfigurasi per model per portal (5 nilai k x 2 nilai hyperparameter kedua;
# BERTopic-HDBSCAN tidak punya k, jadi 2 n_neighbors x 5 min_cluster_size).
K_GRID = [8, 10, 12, 15, 20]
K_MAX = max(K_GRID)                 # BERTopic-HDBSCAN dirapatkan ke <= K_MAX topik
TUNING_GRID = {
    "lda": dict(k=K_GRID, doc_topic_prior=[None, 0.1]),           # None = 1/k (bawaan sklearn)
    "nmf": dict(k=K_GRID, beta_loss=["frobenius", "kullback-leibler"]),
    "bertopic": dict(n_neighbors=[15, 30], min_cluster_size=[10, 15, 30, 50, 80]),
    "combinedtm": dict(k=K_GRID, hidden=[100, 200]),              # lebar lapisan encoder VAE
    "zeroshottm": dict(k=K_GRID, hidden=[100, 200]),
    "etm": dict(k=K_GRID, variant=["standar", "modifikasi"]),     # ETM asli vs ETM + skala + log-frekuensi latar
    "lda_bert": dict(k=K_GRID, gamma=[5, 15]),                    # bobot theta LDA terhadap embedding
    "bertopic_kmeans": dict(k=K_GRID, n_neighbors=[15, 30]),
}
import itertools as _it
assert all(len(list(_it.product(*g.values()))) == 10 for g in TUNING_GRID.values()), "anggaran tuning harus 10"

# ---- uji kestabilan: model stokastik dijalankan ulang dengan 3 seed pada konfigurasi terbaiknya ----
SEEDS = [42, 7, 2026]
STOCHASTIC_MODELS = ["lda", "bertopic", "combinedtm", "zeroshottm", "etm", "lda_bert", "bertopic_kmeans"]
# NMF memakai inisialisasi NNDSVDa yang deterministik -> hasil sama untuk seed mana pun

# ---- peran tiap hybrid dalam desain ablasi: di titik mana embedding disuntikkan ----
ABLATION = {
    "lda": "BoW saja (tanpa embedding)", "nmf": "TF-IDF saja (tanpa embedding)",
    "bertopic": "embedding saja; clustering HDBSCAN",
    "combinedtm": "input encoder: BoW + embedding dokumen",
    "zeroshottm": "input encoder: embedding dokumen saja (ablasi CombinedTM)",
    "etm": "distribusi topik-kata: embedding kata",
    "lda_bert": "ruang clustering: theta LDA + embedding dokumen",
    "bertopic_kmeans": "algoritma clustering: K-Means pada embedding (varian BERTopic)",
}
NEURAL_VOCAB = 3000      # kosakata BoW untuk model neural (kata/bigram dengan df tertinggi)
NEURAL_EPOCHS = 80
LDA_MAX_ITER = 30
