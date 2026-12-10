# Uji robustnes: apakah urutan portal (rata-rata ρΔ) sama untuk semua model, pada HIMPUNAN ISTILAH YANG SAMA?
from scipy.stats import spearmanr as _sp
rank_tab, common_terms = common_term_ranks(fit, MODELS)
print("Istilah bersama per portal (diuji di semua model):", {p: t for p, t in common_terms.items()})
dropped_p = rank_tab.index[rank_tab.isna().any(axis=1)].tolist()
if dropped_p:    # portal tanpa istilah bersama tidak bisa diperingkat secara adil
    print("Portal dikeluarkan dari Kendall W (tidak ada istilah yang diuji di semua model):",
          [PORTAL_NAMES.get(p, p) for p in dropped_p])
rank_tab = rank_tab.dropna(axis=0, how="any")
if len(rank_tab) >= 3:
    ranks = rank_tab.rank(ascending=False)
    display(ranks.rename(columns=MODEL_LABELS).astype("Int64"))
    W = kendall_w(ranks)
    pair = pd.DataFrame([[_sp(ranks[a], ranks[b])[0] for b in ranks] for a in ranks],
                        index=ranks.columns, columns=ranks.columns).rename(index=MODEL_LABELS, columns=MODEL_LABELS)
    print(f"Kendall W = {W:.2f} ({ranks.shape[1]} model, {ranks.shape[0]} portal, istilah bersama)")
    display(pair.round(2))
    print(f"Urutan portal menurut model utama ({MODEL_LABELS[PRIMARY]}):",
          ranks[PRIMARY].sort_values().index.map(lambda p: PORTAL_NAMES.get(p, p)).tolist())
    print("KESIMPULAN:", "urutan portal konsisten antarmodel" if W >= 0.7 else
          "urutan portal BERGANTUNG MODEL -> nyatakan sebagai batasan, jangan klaim satu urutan portal")
else:
    W = np.nan
    print("Kurang dari 3 portal punya istilah bersama -> Kendall W tidak dihitung; urutan portal tidak diklaim.")
