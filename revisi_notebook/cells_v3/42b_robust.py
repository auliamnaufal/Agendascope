# Uji robustnes kesimpulan agenda: apakah urutan portal (menurut rata-rata ρΔ) sama untuk semua model?
from scipy.stats import spearmanr as _sp
rank_tab = summary.pivot(index="portal", columns="model", values="rho_diff_mean").reindex(columns=MODELS)
incomplete = [MODEL_LABELS[m] for m in rank_tab.columns[rank_tab.isna().any()]]
if incomplete:   # W butuh peringkat lengkap: model tanpa rho di salah satu portal dikeluarkan dan dilaporkan
    print("Dikeluarkan dari Kendall W (tidak punya rho di semua portal):", incomplete)
rank_tab = rank_tab.dropna(axis=1, how="any")
ranks = rank_tab.rank(ascending=False)
display(ranks.rename(columns=MODEL_LABELS).astype("Int64"))

# Kendall W: kesepakatan peringkat portal antar m model (0 = acak, 1 = identik)
m, n = ranks.shape[1], ranks.shape[0]
R = ranks.sum(axis=1)
W = 12 * ((R - R.mean()) ** 2).sum() / (m ** 2 * (n ** 3 - n))
pair = pd.DataFrame([[_sp(ranks[a], ranks[b])[0] for b in ranks] for a in ranks],
                    index=ranks.columns, columns=ranks.columns).rename(index=MODEL_LABELS, columns=MODEL_LABELS)
print(f"Kendall W = {W:.2f} ({m} model, {n} portal)")
display(pair.round(2))
top = ranks.idxmin()                         # portal peringkat 1 menurut tiap model
print("Portal dengan rata-rata rho tertinggi menurut tiap model:",
      {MODEL_LABELS[k]: v for k, v in top.items()})
print("KESIMPULAN:", "urutan portal konsisten antarmodel" if W >= 0.7 else
      "urutan portal BERGANTUNG MODEL -> nyatakan sebagai batasan, jangan klaim satu urutan portal")
