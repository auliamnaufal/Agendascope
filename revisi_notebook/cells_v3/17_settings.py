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
    K_GRID = [4, 6]; K_MAX = max(K_GRID); NEURAL_EPOCHS = 5; NEURAL_VOCAB = 500; LDA_MAX_ITER = 5
    TUNING_GRID = {"lda": dict(k=K_GRID, doc_topic_prior=[None]), "nmf": dict(k=K_GRID, beta_loss=["frobenius"]),
                   "bertopic": dict(n_neighbors=[10], min_cluster_size=[10]),
                   "combinedtm": dict(k=K_GRID, hidden=[100]), "zeroshottm": dict(k=K_GRID, hidden=[100]),
                   "etm": dict(k=K_GRID, variant=["standar", "modifikasi"]),
                   "lda_bert": dict(k=K_GRID, gamma=[15]), "bertopic_kmeans": dict(k=K_GRID, n_neighbors=[10])}
    SEEDS = [42, 7]
os.makedirs(OUT, exist_ok=True)
FIG = os.path.join(OUT, "figures")
os.makedirs(FIG, exist_ok=True)
STOPWORDS = load_stopwords(STOP_PATH)
n_conf = {m: len(list(iter_grid(TUNING_GRID[m]))) for m in MODELS}
print("SMOKE:", SMOKE, "| stopword:", len(STOPWORDS))
print("Model:", ", ".join(f"{MODEL_LABELS[m]} ({MODEL_FAMILY[m]})" for m in MODELS))
print("Konfigurasi per portal:", n_conf, "| total per portal:", sum(n_conf.values()))
