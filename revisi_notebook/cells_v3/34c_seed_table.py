# Mean ± sd antar-seed, lalu kriteria gagal: selisih TQ harus melebihi sd antar-seed untuk diklaim "lebih unggul"
agg = (seed_eval.groupby(["portal", "model"])[["npmi_mean", "diversity", "tq"]]
       .agg(["mean", "std"]).fillna(0.0))
agg.columns = [f"{m}_{s}" for m, s in agg.columns]
agg = agg.reset_index()
fmt = lambda m, s: f"{m:+.3f} ± {s:.3f}"
tab = agg.assign(model=agg["model"].map(MODEL_LABELS),
                 NPMI=[fmt(a, b) for a, b in zip(agg.npmi_mean_mean, agg.npmi_mean_std)],
                 diversity=[fmt(a, b) for a, b in zip(agg.diversity_mean, agg.diversity_std)],
                 TQ=[fmt(a, b) for a, b in zip(agg.tq_mean, agg.tq_std)])
display(tab.pivot(index="model", columns="portal", values="TQ").reindex([MODEL_LABELS[m] for m in MODELS]))

overall = (seed_eval.groupby(["model", "seed"])["tq"].mean()          # rata-rata 5 portal per seed
           .groupby("model").agg(["mean", "std"]).reindex(MODELS))
overall.index = overall.index.map(MODEL_LABELS)
print(f"TQ rata-rata 5 portal, mean ± sd antar {len(SEEDS)} seed:")
display(overall.sort_values("mean", ascending=False).round(3))

# Kriteria gagal per portal: model terbaik vs runner-up
verdict = []
for portal, g in agg.groupby("portal"):
    g = g.sort_values("tq_mean", ascending=False)
    a, b = g.iloc[0], g.iloc[1]
    gap, noise = a.tq_mean - b.tq_mean, max(a.tq_std, b.tq_std)
    verdict.append(dict(portal=portal, terbaik=MODEL_LABELS[a.model], runner_up=MODEL_LABELS[b.model],
                        selisih_tq=round(gap, 4), sd_maks=round(noise, 4),
                        klaim=("terbaik boleh diklaim unggul" if gap > noise
                               else "TIDAK dapat dibedakan (selisih <= sd antar-seed)")))
verdict = pd.DataFrame(verdict)
display(verdict)
seed_eval.to_csv(os.path.join(OUT, "seed_eval.csv"), index=False)
