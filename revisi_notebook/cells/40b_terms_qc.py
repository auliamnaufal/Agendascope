# Uji kelayakan 30 istilah (dihitung di sel sebelumnya) + cakupan pemetaan topik
qc["topik_terpetakan"] = topic_map.groupby("term").size().reindex(qc.index).fillna(0).astype(int)
qc["diuji"] = fit.dropna(subset=["rho"]).groupby("term").size().reindex(qc.index).fillna(0).astype(int)
display(qc.round(2))
cov = topic_map.groupby("model").apply(lambda d: 100 * d["term"].notna().mean()).reindex(MODELS).rename(index=MODEL_LABELS)
print(f"Istilah layak korelasi: {int(qc['layak_korelasi'].sum())}/{len(qc)}; tidak layak (tidak diuji): "
      f"{', '.join(qc.index[~qc['layak_korelasi']]) or '-'}.")
print("Catatan: minat Trends relatif terhadap istilah lain dalam satu permintaan dan dibulatkan; nilai ~0 berarti "
      "jauh lebih kecil daripada istilah pembandingnya (mis. 'ai'), BUKAN berarti tidak ada yang mencari.")
print(f"Istilah yang dipakai minimal 1 topik: {int((qc['topik_terpetakan'] > 0).sum())}/{len(qc)}; "
      f"istilah ber-tren kuat (|ρ_waktu| ≥ 0,7): {', '.join(qc.index[qc['rho_waktu'].abs() >= 0.7]) or '-'}.")
top_term = topic_map["term"].value_counts(normalize=True).head(3)
print("Istilah paling sering dipetakan:", ", ".join(f"{t} {100 * v:.0f}%" for t, v in top_term.items()))
print("Persentase topik yang terpetakan ke salah satu istilah, per model:")
print(cov.round(1).to_string())

# E7 (error analysis): lembar cek manual pemetaan topik -> istilah, model utama, maks. 30 pemetaan acak
lab = pd.read_csv(os.path.join(OUT, "labeling_sheet.csv"))
cek = (topic_map[(topic_map.model == PRIMARY) & topic_map["term"].notna()]
       .merge(lab[["portal", "model", "topic", "example_titles"]], on=["portal", "model", "topic"], how="left"))
cek = cek.sample(min(30, len(cek)), random_state=SEED)[["portal", "topic", "keywords", "term", "matched", "example_titles"]]
cek.assign(pemetaan_benar="").to_csv(os.path.join(OUT, "pemetaan_cek_manual.csv"), index=False)
print(f"\n{len(cek)} pemetaan -> pemetaan_cek_manual.csv: isi kolom pemetaan_benar (y/n), lalu "
      "precision pemetaan = proporsi 'y'.")
