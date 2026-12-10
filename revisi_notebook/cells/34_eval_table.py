model_eval = pd.DataFrame(evals)
best_cfg = model_eval[["portal", "model", "family", "params", "n_topics", "npmi_mean", "npmi_raw", "umass_mean",
                       "diversity", "tq", "outlier_pct", "max_topic_share"]].copy()
best_cfg["model"] = best_cfg["model"].map(MODEL_LABELS)
best_cfg["family"] = best_cfg["family"].map(FAMILY_LABELS)
display(best_cfg.round(3))
print("\nRata-rata per model (5 portal):")
display(model_eval.groupby("model")[["n_topics", "npmi_mean", "umass_mean", "diversity", "tq", "outlier_pct"]]
        .mean().reindex(MODELS).rename(index=MODEL_LABELS).round(3).sort_values("tq", ascending=False))
# RQ2: keluarga mana yang terbaik? (rata-rata TQ model terbaik per keluarga, per portal lalu dirata-rata)
fam_tab = (model_eval.assign(keluarga=model_eval["family"].map(FAMILY_LABELS))
           .groupby("keluarga")[["npmi_mean", "umass_mean", "diversity", "tq", "outlier_pct"]].mean()
           .reindex([FAMILY_LABELS[f] for f in FAMILIES]))
fam_best = (model_eval.loc[model_eval.groupby(["portal", "family"])["tq"].idxmax()]
            .pivot(index="family", columns="portal", values="tq").reindex(FAMILIES).rename(index=FAMILY_LABELS))
print("\nRata-rata metrik per KELUARGA model (taksonomi materi kelas):")
display(fam_tab.round(3))
print("TQ model terbaik tiap keluarga, per portal:")
display(fam_best.round(3))
if model_eval["semua_ditolak"].any():
    print("PERHATIAN: semua konfigurasi ditolak untuk",
          model_eval.loc[model_eval["semua_ditolak"], ["portal", "model"]].values.tolist())
lsa_neg = {p: round(100 * r.extra["neg_weight_share"], 1) for (p, m), r in results.items() if m == "lsa"}
print("LSA: % bobot kata bernilai negatif pada konfigurasi terbaik (dibuang saat menafsirkan topik):", lsa_neg)

for (portal, model), r in results.items():
    print(f"\n== {portal} / {MODEL_LABELS[model]} ({r.params}) ==")
    for t in list(r.keywords)[:3]:
        print(f"  t{t:>2} ({int((r.doc_topic == t).sum())} dok): {', '.join(r.keywords[t])}")

# Seberapa besar NPMI menggelembung bila unigram dan bigram yang memuatnya dibiarkan sama-sama jadi kata kunci?
infl = (model_eval.assign(selisih=model_eval["npmi_raw"] - model_eval["npmi_mean"])
        .groupby("model")[["npmi_raw", "npmi_mean", "selisih"]].mean().reindex(MODELS).rename(index=MODEL_LABELS))
print("\nNPMI mentah (kata kunci tumpang tindih) vs NPMI bersih (dipakai untuk TQ), rata-rata 5 portal:")
display(infl.round(3))
