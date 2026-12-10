# 7c. Hyperparameter tuning: setiap model x setiap konfigurasi grid x setiap portal
results, evals, tuning_rows, ctx = {}, [], [], {}
for portal, P in PD.items():
    for model in MODELS:                       # lda harus sebelum lda_bert (theta LDA dipakai ulang)
        t0 = time.time()
        best, best_ev, rows = tune_model(model, P, TUNING_GRID[model], ctx, seed=SEED, top_n=TOP_N)
        results[(portal, model)] = best
        evals.append(best_ev)
        tuning_rows += rows
        timing.append(dict(portal=portal, step=model, seconds=round(time.time() - t0, 1)))
        print(f"→ {portal} / {MODEL_LABELS[model]}: terbaik {best_ev['params']} TQ={best_ev['tq']:+.3f}\n")
tuning = pd.DataFrame(tuning_rows)
display(pd.DataFrame(timing).pivot(index="portal", columns="step", values="seconds").fillna(0))
print(f"Total konfigurasi dicoba: {len(tuning)} | waktu total {time.time() - t_all:.0f} detik")
