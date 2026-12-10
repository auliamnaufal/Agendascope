import os, time, glob, json, warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore", category=FutureWarning)
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 120)

SMOKE = False
OUT = "/kaggle/working"
ROOTS = ["/kaggle/input"]
if SMOKE:   # uji cepat: grid kecil, epoch sedikit
    K_GRID = [5, 6]; K_MAX = max(K_GRID); NEURAL_EPOCHS = 5; NEURAL_VOCAB = 500; LDA_MAX_ITER = 5
    PLSA_MAX_ITER = 10
    TUNING_GRID = {"lsa": dict(k=K_GRID, input=["tfidf"]), "nmf": dict(k=K_GRID, beta_loss=["frobenius"]),
                   "plsa": dict(k=K_GRID, tempering=[1.0]), "lda": dict(k=K_GRID, doc_topic_prior=[None]),
                   "bertopic": dict(n_neighbors=[10], min_cluster_size=[10]),
                   "combinedtm": dict(k=K_GRID, hidden=[100]), "bertopic_kmeans": dict(k=K_GRID, n_neighbors=[10])}
    SEEDS = [42, 7]
    ALPHA_GRID = [0.1, None]
os.makedirs(OUT, exist_ok=True)
FIG = os.path.join(OUT, "figures")
os.makedirs(FIG, exist_ok=True)
STOPWORDS = load_stopwords(STOP_PATH)
n_conf = {m: len(list(iter_grid(TUNING_GRID[m]))) for m in MODELS}
print("SMOKE:", SMOKE, "| stopword:", len(STOPWORDS))
for fam in FAMILIES:
    print(f"{FAMILY_LABELS[fam]:13s}:", ", ".join(MODEL_LABELS[m] for m in MODELS if MODEL_FAMILY[m] == fam))
print("Konfigurasi per portal:", n_conf, "| total per portal:", sum(n_conf.values()))
