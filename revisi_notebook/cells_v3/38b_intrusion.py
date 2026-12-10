# Lembar word intrusion (Chang dkk., 2009): untuk tiap portal, model terbaik keluarga baseline dan hybrid.
# Setiap item = 5 kata teratas sebuah topik + 1 kata penyusup (kata kunci teratas topik lain yang tidak ada di
# 10 kata kunci topik ini), diacak. Nama model DISEMBUNYIKAN; kunci jawaban disimpan di berkas terpisah.
rng = np.random.default_rng(SEED)
best_by_family = (model_eval.groupby(["family", "model"])["tq"].mean().reset_index()
                  .sort_values("tq", ascending=False).groupby("family").head(1))
intr_models = best_by_family["model"].tolist()
print("Model yang diuji:", [MODEL_LABELS[m] for m in intr_models])
items = []
for (portal, model), r in results.items():
    if model not in intr_models:
        continue
    kw = {t: w for t, w in r.keywords.items() if len(w) >= 5}
    for t, words in kw.items():
        toks = {x for w in words for x in w.split()}
        # penyusup = kata teratas topik lain yang tidak berbagi token dengan 10 kata kunci topik ini
        pool = [w for u, ws in kw.items() if u != t for w in ws[:3] if not set(w.split()) & toks]
        if not pool:
            continue
        intruder = str(rng.choice(pool))
        shown = list(words[:5]) + [intruder]
        rng.shuffle(shown)
        items.append(dict(portal=portal, model=model, topic=t, intruder=intruder, words=" | ".join(shown)))
intr = pd.DataFrame(items).sample(frac=1, random_state=SEED).reset_index(drop=True)
intr.insert(0, "item_id", [f"WI{i:03d}" for i in range(len(intr))])
intr[["item_id", "portal", "words"]].assign(jawaban_penilai="").to_csv(
    os.path.join(OUT, "word_intrusion_sheet.csv"), index=False)
intr[["item_id", "portal", "model", "topic", "intruder"]].to_csv(
    os.path.join(OUT, "word_intrusion_key.csv"), index=False)
print(f"{len(intr)} item -> word_intrusion_sheet.csv (untuk penilai) + word_intrusion_key.csv (kunci)")
display(intr[["item_id", "portal", "words"]].head(5))


def score_intrusion(sheet_path, key_path):
    """Model precision (Chang dkk., 2009) = proporsi item yang penyusupnya ditebak benar, per portal x model.
    Isi kolom `jawaban_penilai` (satu kolom per penilai boleh: jawaban_A, jawaban_B, ...) lalu panggil fungsi ini."""
    sh, key = pd.read_csv(sheet_path), pd.read_csv(key_path)
    cols = [c for c in sh.columns if c.startswith("jawaban")]
    m = sh.merge(key, on=["item_id", "portal"])
    for c in cols:
        m[c + "_benar"] = m[c].astype(str).str.strip().str.lower() == m["intruder"].str.lower()
    m["mp"] = m[[c + "_benar" for c in cols]].mean(axis=1)
    return m.groupby(["portal", "model"])["mp"].mean().unstack().rename(columns=MODEL_LABELS)
