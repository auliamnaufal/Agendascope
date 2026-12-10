# 10a. Data Trends: bulanan (trends.csv) dan mingguan (trends_weekly_aligned.csv, resolusi asli Google Trends)
trend_path = find_portal_file("trends.csv", ROOTS)
assert trend_path, "trends.csv (dataset google_trend_tm) belum dilampirkan."
trends = pd.read_csv(trend_path)
trends["month"] = trends["month"].astype(str).str[:7]
TR = {"bulanan": trends_long(trends, "bulanan")}
weekly_path = find_portal_file("trends_weekly_aligned.csv", ROOTS)
if weekly_path:
    TR["mingguan"] = trends_long(pd.read_csv(weekly_path), "mingguan")
else:
    print("PERINGATAN: trends_weekly_aligned.csv tidak ditemukan -> hanya resolusi bulanan (daya uji rendah).")
RES = "mingguan" if "mingguan" in TR else "bulanan"          # resolusi utama untuk kesimpulan
LAGS = (0, -1, 1) if RES == "mingguan" else (0,)            # lag 0 = utama; ±1 minggu = sekunder (ditetapkan sejak awal)
PRIMARY = BEST_MODEL                                         # model utama = TQ tertinggi, dipilih SEBELUM melihat Trends
for r, t in TR.items():
    n = t["period"].nunique()
    print(f"{r:9s}: {n} periode ({t['period'].min()} -> {t['period'].max()}), "
          f"|ρ| minimum agar p<0,05 = {rho_critical(n):.2f}")
print("Model utama analisis agenda:", MODEL_LABELS[PRIMARY], "| model lain = uji sensitivitas | lag diuji:", LAGS)

# 10b. Uji kelayakan istilah DULU: istilah dengan minat terlalu kecil tidak ikut diuji maupun dikoreksi BH
qc = term_qc(trends, TR[RES], min_months=MIN_MONTHS).reindex(TERMS)
VIABLE = set(qc.index[qc["layak_korelasi"]])
print(f"Istilah layak: {len(VIABLE)}/{len(qc)}; dikeluarkan sebelum uji: "
      f"{', '.join(qc.index[~qc['layak_korelasi']]) or '-'}")

# 10c. Pemetaan topik -> istilah (aturan mekanis, sama untuk semua model)
topics_df = pd.read_csv(os.path.join(OUT, "topics.csv"))
doc_topics_df = pd.read_csv(os.path.join(OUT, "doc_topics.csv"))
topic_map = map_topics(topics_df)
topic_map.to_csv(os.path.join(OUT, "topic_term_mapping.csv"), index=False)

# 10d. Porsi per ISTILAH + Spearman level dan selisih, per resolusi dan lag (BH per portal x model atas semua lag)
shares = pd.concat([term_shares(topic_map, doc_topics_df, r) for r in TR], ignore_index=True)
fit_all = pd.concat([term_fit(shares[shares.resolution == r], TR[r], r, topic_map, viable=VIABLE,
                              lags=(LAGS if r == RES else (0,))) for r in TR], ignore_index=True)
summary_all = summarize_terms(fit_all)
fit = fit_all[(fit_all.resolution == RES) & (fit_all.lag == 0)].reset_index(drop=True)          # analisis utama
summary = summary_all[(summary_all.resolution == RES) & (summary_all.lag == 0)].reset_index(drop=True)
shares.to_csv(os.path.join(OUT, "term_share.csv"), index=False)
fit_all.to_csv(os.path.join(OUT, "term_rho.csv"), index=False)
summary_all.to_csv(os.path.join(OUT, "agenda_fit_summary.csv"), index=False)

print("\nPerbandingan resolusi dan lag (semua portal x model, istilah layak):")
display(fit_all.dropna(subset=["rho"]).groupby(["resolution", "lag"]).agg(
    uji=("rho", "size"), rho_rata=("rho", "mean"), rhoΔ_rata=("rho_diff", "mean"),
    sig_level=("q_bh", lambda q: int((q < 0.05).sum())), sig_selisih=("q_bh_diff", lambda q: int((q < 0.05).sum())),
    selaras_kuat=("selaras_kuat", "sum"), berlawanan=("berlawanan", "sum")).round(3))
print(f"\nResolusi utama: {RES}, lag 0. Model utama: {MODEL_LABELS[PRIMARY]}")
display(summary[summary.model == PRIMARY].drop(columns=["resolution", "lag"]).round(3))
display(fit[fit.model == PRIMARY].dropna(subset=["rho"])[
    ["portal", "term", "topics", "n", "rho", "q_bh", "rho_diff", "q_bh_diff", "arah"]]
        .sort_values(["portal", "rho_diff"], ascending=[True, False]).round(3))
print("Semua model (uji sensitivitas):")
display(summary.drop(columns=["resolution", "lag"]).round(3))
