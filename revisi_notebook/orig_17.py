import os, time, glob, warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore", category=FutureWarning)
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 120)

SMOKE = False
OUT = "/kaggle/working"
ROOTS = ["/kaggle/input"]
K_RUN = 4 if SMOKE else K
os.makedirs(OUT, exist_ok=True)
STOPWORDS = load_stopwords(STOP_PATH)
print("SMOKE:", SMOKE, "| K:", K_RUN, "| stopword:", len(STOPWORDS))