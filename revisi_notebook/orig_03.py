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
K = 12
TOP_N = 10
MIN_CHARS = 600
MODELS = ["lda", "nmf", "bertopic"]