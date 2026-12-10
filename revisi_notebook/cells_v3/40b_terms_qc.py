# Uji kelayakan 30 istilah: kualitas deret Trends, tren sepanjang periode, dan cakupan pemetaan topik
g = trends.groupby("term")["interest"]
qc = pd.DataFrame({"mean": g.mean(), "max": g.max(), "bulan_>=0.5": g.apply(lambda s: int((s >= 0.5).sum())),
                   "cv": g.std() / g.mean().replace(0, np.nan)})
qc["layak_korelasi"] = (qc["bulan_>=0.5"] >= MIN_MONTHS) & (g.nunique() > 1)
# ρ terhadap waktu: istilah dengan |ρ_waktu| tinggi rawan korelasi semu bila hanya ρ level yang dibaca
tw = TR[RES].sort_values("period").groupby("term")["interest"].apply(lambda s: _rho(np.arange(len(s)), s.values)[0])
qc["rho_waktu"] = tw.reindex(qc.index)
qc["topik_terpetakan"] = topic_map.groupby("term").size().reindex(qc.index).fillna(0).astype(int)
qc["diuji"] = fit.dropna(subset=["rho"]).groupby("term").size().reindex(qc.index).fillna(0).astype(int)
qc = qc.reindex(TERMS)
display(qc.round(2))
cov = topic_map.groupby("model").apply(lambda d: 100 * d["term"].notna().mean()).reindex(MODELS).rename(index=MODEL_LABELS)
print(f"Istilah layak korelasi: {int(qc['layak_korelasi'].sum())}/{len(qc)}; tidak layak: "
      f"{', '.join(qc.index[~qc['layak_korelasi']]) or '-'} (minat < 0,5 hampir sepanjang periode).")
print(f"Istilah yang dipakai minimal 1 topik: {int((qc['topik_terpetakan'] > 0).sum())}/{len(qc)}; "
      f"istilah ber-tren kuat (|ρ_waktu| ≥ 0,7): {', '.join(qc.index[qc['rho_waktu'].abs() >= 0.7]) or '-'}.")
top_term = topic_map["term"].value_counts(normalize=True).head(3)
print("Istilah paling sering dipetakan:", ", ".join(f"{t} {100 * v:.0f}%" for t, v in top_term.items()))
print("Persentase topik yang terpetakan ke salah satu istilah, per model:")
print(cov.round(1).to_string())
