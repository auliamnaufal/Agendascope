model_eval = pd.DataFrame(evals)
best_cfg = model_eval[["portal", "model", "family", "params", "n_topics", "npmi_mean", "npmi_raw", "umass_mean",
                       "diversity", "tq", "outlier_pct"]].copy()
best_cfg["model"] = best_cfg["model"].map(MODEL_LABELS)
display(best_cfg.round(3))
print("\nRata-rata per model (5 portal):")
display(model_eval.groupby("model")[["n_topics", "npmi_mean", "umass_mean", "diversity", "tq", "outlier_pct"]]
        .mean().reindex(MODELS).rename(index=MODEL_LABELS).round(3).sort_values("tq", ascending=False))
for (portal, model), r in results.items():
    print(f"\n== {portal} / {MODEL_LABELS[model]} ({r.params}) ==")
    for t in list(r.keywords)[:3]:
        print(f"  t{t:>2} ({int((r.doc_topic == t).sum())} dok): {', '.join(r.keywords[t])}")

# Seberapa besar NPMI menggelembung bila unigram dan bigram yang memuatnya dibiarkan sama-sama jadi kata kunci?
infl = (model_eval.assign(selisih=model_eval["npmi_raw"] - model_eval["npmi_mean"])
        .groupby("model")[["npmi_raw", "npmi_mean", "selisih"]].mean().reindex(MODELS).rename(index=MODEL_LABELS))
print("\nNPMI mentah (kata kunci tumpang tindih) vs NPMI bersih (dipakai untuk TQ), rata-rata 5 portal:")
display(infl.round(3))
