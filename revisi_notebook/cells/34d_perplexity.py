# 8b. Perplexity held-out (document completion) untuk model PROBABILISTIK, pada konfigurasi terbaik
t0 = time.time()
perp_rows = []
for (portal, model), r in results.items():
    if model not in PERPLEXITY_MODELS:
        continue
    ppl, ll = perplexity_heldout(model, PD[portal], r.params, seed=SEED)
    perp_rows.append(dict(portal=portal, model=model, params=json.dumps(r.params), perplexity=ppl, loglik=ll))
    print(f"  {portal:9s} {MODEL_LABELS[model]:11s} perplexity={ppl:,.0f}")
perp = pd.DataFrame(perp_rows)
perp.to_csv(os.path.join(OUT, "perplexity.csv"), index=False)
perp_tab = perp.pivot(index="model", columns="portal", values="perplexity").reindex(PERPLEXITY_MODELS)
perp_tab["rata-rata"] = perp_tab.mean(axis=1)
display(perp_tab.rename(index=MODEL_LABELS).round(0))
tq_tab = model_eval.pivot(index="model", columns="portal", values="tq").reindex(PERPLEXITY_MODELS)
best_ppl = perp_tab["rata-rata"].idxmin()
best_tq = tq_tab.mean(axis=1).idxmax()
print(f"Perplexity terendah: {MODEL_LABELS[best_ppl]}; TQ tertinggi di antara model yang sama: {MODEL_LABELS[best_tq]}. "
      + ("Keduanya sejalan." if best_ppl == best_tq else
         "Keduanya TIDAK sejalan -> sesuai temuan Chang dkk. (2009) bahwa perplexity tidak mencerminkan "
         "keterbacaan topik; karena itu pemilihan model memakai TQ."))
print(f"Waktu: {time.time() - t0:.0f} detik")
