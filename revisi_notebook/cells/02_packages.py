import importlib.util, subprocess, sys
# Sastrawi (stemmer bahasa Indonesia) hanya dipakai untuk ANALISIS morfologi di §10, bukan untuk preprocessing model
_need = [pkg for pkg, mod in [("bertopic", "bertopic"), ("umap-learn", "umap"),
                              ("sentence-transformers", "sentence_transformers"), ("wordcloud", "wordcloud"),
                              ("Sastrawi", "Sastrawi")]
         if importlib.util.find_spec(mod) is None]
if _need:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", *_need], check=True)
print("dipasang:", _need or "-")
