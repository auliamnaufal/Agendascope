# 9b. Error analysis E1-E6 (+E8); E7 ada di §11 karena butuh pemetaan istilah
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

OFF_DOMAIN = set(("promo diskon cashback voucher kode redeem hadiah gratis ucapan selamat lebaran ramadan idul fitri "
                  "natal imlek resep bola liga gol pemain timnas klub sepak piala zodiak ramalan cuaca banjir gempa "
                  "kecelakaan polisi tersangka korban").split())
ea_rows = []        # baris long-format untuk error_analysis.csv
add = lambda kode, portal, model, item, nilai, ket="": ea_rows.append(
    dict(kode=kode, portal=portal, model=model, item=str(item), nilai=nilai, keterangan=ket))


def topic_npmi(r, P):
    vi = P.__dict__.setdefault("_vocab_index", {w: i for i, w in enumerate(P.vocab)})
    return {t: npmi(ws, P.X_bin, vi) for t, ws in r.keywords.items()}


def example_titles(portal, r, t, n=3):
    sub = balanced[balanced.portal == portal].reset_index(drop=True)
    m = np.flatnonzero(r.doc_topic == t)
    m = m[np.argsort(-r.doc_weight[m])][:n]
    return " || ".join(sub.loc[m, "title"].astype(str))


# E1 topik tidak koheren (model acuan)
cek = []
for portal, P in PD.items():
    r = results[(portal, BEST_MODEL)]
    tn = topic_npmi(r, P)
    for t in sorted(tn, key=lambda t: (np.nan_to_num(tn[t], nan=-9)))[:5]:
        kw = ", ".join(r.keywords[t][:8])
        add("E1", portal, BEST_MODEL, f"topik {t}", tn[t], kw)
        cek.append(dict(portal=portal, model=BEST_MODEL, topic=t, npmi=round(tn[t], 3), keywords=kw,
                        n_docs=int((r.doc_topic == t).sum()), contoh_judul=example_titles(portal, r, t),
                        off_domain=bool(OFF_DOMAIN & {x for w in r.keywords[t] for x in w.split()}),
                        kategori_manual=""))
e1 = pd.DataFrame(cek)
e1.to_csv(os.path.join(OUT, "error_analysis_cek.csv"), index=False)
print(f"E1 · 5 topik NPMI terendah per portal ({MODEL_LABELS[BEST_MODEL]}); isi kolom kategori_manual:")
display(e1.drop(columns=["kategori_manual"]).head(10))

# E2 topik redundan + E3 kontaminasi luar domain (semua model)
e23 = []
for (portal, model), r in results.items():
    toks = {t: {x for w in ws for x in w.split()} for t, ws in r.keywords.items()}
    ts = sorted(toks)
    red = [(a, b, len(toks[a] & toks[b]) / len(toks[a] | toks[b])) for i, a in enumerate(ts) for b in ts[i + 1:]]
    red = [x for x in red if x[2] >= 0.3]
    for a, b, j in red:
        add("E2", portal, model, f"topik {a} ~ {b}", j, " / ".join([", ".join(r.keywords[a][:4]), ", ".join(r.keywords[b][:4])]))
    off = [t for t in ts if len(OFF_DOMAIN & toks[t]) >= 2]
    off_share = float(np.isin(r.doc_topic, off).mean())
    for t in off:
        add("E3", portal, model, f"topik {t}", float((r.doc_topic == t).mean()), ", ".join(r.keywords[t][:6]))
    e23.append(dict(portal=portal, model=model, topik=len(ts), pasangan_redundan=len(red),
                    topik_luar_domain=len(off), dok_luar_domain_pct=100 * off_share))
e23 = pd.DataFrame(e23)
print("E2/E3 · rata-rata 5 portal per model:")
display(e23.groupby("model")[["topik", "pasangan_redundan", "topik_luar_domain", "dok_luar_domain_pct"]].mean()
        .reindex(MODELS).rename(index=MODEL_LABELS).round(2))

# E4 kegagalan struktural (dari semua konfigurasi tuning)
e4 = tuning.groupby("model").agg(konfigurasi=("tq", "size"), ditolak=("ditolak", "sum"),
                                 outlier_pct_rata=("outlier_pct", "mean"),
                                 topik_terbesar_maks=("max_topic_share", "max")).reindex(MODELS)
for m, row in e4.iterrows():
    add("E4", "semua", m, "konfigurasi ditolak", int(row.ditolak), f"dari {int(row.konfigurasi)}")
print("E4 · kegagalan struktural di semua konfigurasi tuning:")
display(e4.rename(index=MODEL_LABELS).round(3))

# E5 dokumen berkeyakinan rendah (model distribusional: bobot = porsi topik terpilih)
e5 = []
for (portal, model), r in results.items():
    w = np.asarray(r.doc_weight)[np.asarray(r.doc_topic) >= 0]
    e5.append(dict(portal=portal, model=model, bobot_median=float(np.median(w)) if len(w) else np.nan,
                   rendah_pct=float(100 * (w < 0.3).mean()) if len(w) else np.nan))
e5 = pd.DataFrame(e5)
print("E5 · % dokumen dengan bobot topik terpilih < 0,3:")
display(e5.pivot(index="model", columns="portal", values="rendah_pct").reindex(MODELS).rename(index=MODEL_LABELS)
        .round(1))
for portal in PD:
    r = results[(portal, BEST_MODEL)]
    sub = balanced[balanced.portal == portal].reset_index(drop=True)
    low = np.argsort(np.where(r.doc_topic >= 0, r.doc_weight, np.inf))[:2]
    for i in low:
        add("E5", portal, BEST_MODEL, sub.loc[i, "title"], float(r.doc_weight[i]), "dokumen bobot terendah")

# E6 ketidaksepakatan antarmodel (ARI & NMI; outlier -1 diperlakukan sebagai satu kelompok)
e6 = []
for portal in PD:
    for i, a in enumerate(MODELS):
        for b in MODELS[i + 1:]:
            ya, yb = results[(portal, a)].doc_topic, results[(portal, b)].doc_topic
            e6.append(dict(portal=portal, a=a, b=b, ari=adjusted_rand_score(ya, yb),
                           nmi=normalized_mutual_info_score(ya, yb)))
e6 = pd.DataFrame(e6)
nmi_mat = (pd.concat([e6, e6.rename(columns={"a": "b", "b": "a"})]).groupby(["a", "b"])["nmi"].mean()
           .unstack().reindex(index=MODELS, columns=MODELS).fillna(1.0).rename(index=MODEL_LABELS, columns=MODEL_LABELS))
print("E6 · NMI rata-rata 5 portal antarpasangan model (1 = penugasan identik):")
display(nmi_mat.round(2))
for _, row in e6.groupby(["a", "b"])[["ari", "nmi"]].mean().reset_index().iterrows():
    add("E6", "semua", f"{row.a}~{row.b}", "NMI", row.nmi, f"ARI={row.ari:.3f}")
top_pair = e6.groupby(["a", "b"])["nmi"].mean().idxmax()
low_pair = e6.groupby(["a", "b"])["nmi"].mean().idxmin()
print(f"Paling sepakat: {MODEL_LABELS[top_pair[0]]}–{MODEL_LABELS[top_pair[1]]}; "
      f"paling berbeda: {MODEL_LABELS[low_pair[0]]}–{MODEL_LABELS[low_pair[1]]}.")

# E8 kesalahan demo: artikel di luar sampel (tidak terpilih saat undersampling) + teks luar domain
OUT_OF_DOMAIN = {
    "olahraga": "Timnas Indonesia menang 2-0 atas Vietnam dalam laga kualifikasi Piala Dunia. Pelatih memuji "
                "permainan lini tengah dan gol kedua lahir dari tendangan bebas pada menit ke-78.",
    "harga pangan": "Harga beras medium di pasar tradisional naik menjadi Rp 15.000 per kilogram. Pedagang mengeluhkan "
                    "pasokan dari petani berkurang karena musim hujan dan biaya angkut yang meningkat.",
    "kesehatan": "Dokter menyarankan masyarakat minum air putih yang cukup dan tidur tujuh jam sehari untuk menjaga "
                 "daya tahan tubuh selama musim pancaroba, terutama bagi anak-anak dan lansia.",
}
e8 = []
seen = set(balanced["doc_id"])
for portal in PD:
    pool = corpus[(corpus.portal == portal) & ~corpus.doc_id.isin(seen)]
    for _, d in pool.sample(min(10, len(pool)), random_state=SEED).iterrows():
        e8.append(dict(portal=portal, jenis="di luar sampel", judul=d["title"], **demo_predict(d["text_clean"], portal)))
    for name, txt in OUT_OF_DOMAIN.items():
        e8.append(dict(portal=portal, jenis=f"luar domain: {name}", judul=txt[:60] + "…", **demo_predict(txt, portal)))
e8 = pd.DataFrame(e8)
e8.assign(prediksi_benar="").to_csv(os.path.join(OUT, "demo_cek_manual.csv"), index=False)
print("E8 · keputusan demo per jenis teks (isi kolom prediksi_benar di demo_cek_manual.csv):")
display(pd.crosstab(e8["jenis"].str.split(":").str[0], e8["keputusan"]))
for _, row in e8[e8.jenis.str.startswith("luar")].iterrows():
    add("E8", row.portal, "nmf", row.jenis, row.confidence, row.keputusan)
lolos = e8[e8.jenis.str.startswith("luar") & e8.keputusan.isin(["yakin", "sedang"])]
print(f"Teks luar domain yang TETAP diberi topik dengan keyakinan sedang/tinggi: {len(lolos)}/"
      f"{int(e8.jenis.str.startswith('luar').sum())}. "
      "Tanpa aturan galat rekonstruksi, setiap teks dipaksa masuk salah satu topik (kelemahan bawaan model topik). "
      f"Harga aturan itu: {100 * e8.loc[e8.jenis == 'di luar sampel', 'keputusan'].str.startswith('luar').mean():.0f}% "
      "artikel teknologi asli ikut ditolak.")

error_df = pd.DataFrame(ea_rows)
error_df.to_csv(os.path.join(OUT, "error_analysis.csv"), index=False)
print(f"error_analysis.csv: {len(error_df)} baris ->", error_df.groupby("kode").size().to_dict())
