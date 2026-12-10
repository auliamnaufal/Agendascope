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
for r, t in TR.items():
    n = t["period"].nunique()
    print(f"{r:9s}: {n} periode ({t['period'].min()} -> {t['period'].max()}), "
          f"|ρ| minimum agar p<0,05 = {rho_critical(n):.2f}")

# 10b. Pemetaan topik -> istilah (aturan mekanis, sama untuk semua model)
topics_df = pd.read_csv(os.path.join(OUT, "topics.csv"))
doc_topics_df = pd.read_csv(os.path.join(OUT, "doc_topics.csv"))
topic_map = map_topics(topics_df)
topic_map.to_csv(os.path.join(OUT, "topic_term_mapping.csv"), index=False)

# 10c. Porsi per ISTILAH (topik ber-istilah sama dijumlahkan) + Spearman level dan selisih, per resolusi
shares = pd.concat([term_shares(topic_map, doc_topics_df, r) for r in TR], ignore_index=True)
fit_all = pd.concat([term_fit(shares[shares.resolution == r], TR[r], r, topic_map) for r in TR], ignore_index=True)
summary_all = summarize_terms(fit_all)
fit = fit_all[fit_all.resolution == RES].reset_index(drop=True)
summary = summary_all[summary_all.resolution == RES].reset_index(drop=True)
shares.to_csv(os.path.join(OUT, "term_share.csv"), index=False)
fit_all.to_csv(os.path.join(OUT, "term_rho.csv"), index=False)
summary_all.to_csv(os.path.join(OUT, "agenda_fit_summary.csv"), index=False)

print("\nPerbandingan resolusi (semua portal x model):")
display(fit_all.dropna(subset=["rho"]).groupby("resolution").agg(
    uji=("rho", "size"), rho_rata=("rho", "mean"), rhoΔ_rata=("rho_diff", "mean"),
    sig_level=("q_bh", lambda q: int((q < 0.05).sum())), sig_selisih=("q_bh_diff", lambda q: int((q < 0.05).sum())),
    selaras_kuat=("selaras_kuat", "sum")).round(3))
print(f"\nResolusi utama: {RES}")
display(summary.drop(columns=["resolution"]).round(3))
display(fit[["portal", "model", "term", "topics", "n", "rho", "q_bh", "rho_diff", "q_bh_diff", "selaras_kuat"]]
        .sort_values(["portal", "model", "rho_diff"], ascending=[True, True, False]).round(3))
