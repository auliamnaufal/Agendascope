# 7c. Uji kestabilan: konfigurasi terbaik tiap model stokastik dilatih ulang dengan seed lain
t0 = time.time()
seed_rows = []
for (portal, model), r in results.items():
    base_ev = next(e for e in evals if e["portal"] == portal and e["model"] == model)
    if model in STOCHASTIC_MODELS:
        seed_rows += seed_runs(model, PD[portal], r.params, ctx, SEEDS, base_ev, top_n=TOP_N)
    else:                                   # LSA & NMF deterministik: satu run mewakili semua seed
        seed_rows += [dict(base_ev, seed=s) for s in SEEDS]
seed_eval = pd.DataFrame(seed_rows)
print(f"{len(seed_eval)} run ({len(SEEDS)} seed x {len(results)} portal-model) | {time.time() - t0:.0f} detik")
