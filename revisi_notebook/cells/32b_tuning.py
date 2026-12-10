# 7b. Hyperparameter tuning: setiap model x setiap konfigurasi grid x setiap portal
results, evals, tuning_rows, ctx = {}, [], [], {}
for portal, P in PD.items():
    for model in MODELS:
        t0 = time.time()
        best, best_ev, rows = tune_model(model, P, TUNING_GRID[model], ctx, seed=SEED, top_n=TOP_N)
        results[(portal, model)] = best
        evals.append(best_ev)
        tuning_rows += rows
        timing.append(dict(portal=portal, step=model, seconds=round(time.time() - t0, 1)))
        flag = "  (SEMUA konfigurasi ditolak -> TQ tertinggi tetap dipakai)" if best_ev["semua_ditolak"] else ""
        print(f"→ {portal} / {MODEL_LABELS[model]}: terbaik {best_ev['params']} TQ={best_ev['tq']:+.3f}{flag}\n")
tuning = pd.DataFrame(tuning_rows)
display(pd.DataFrame(timing).pivot(index="portal", columns="step", values="seconds").fillna(0))
print(f"Total konfigurasi dicoba: {len(tuning)} | ditolak aturan degeneratif: {int(tuning['ditolak'].sum())} "
      f"| waktu total {time.time() - t_all:.0f} detik")
display(tuning[tuning["ditolak"]].groupby(["model", "alasan_tolak"]).size().rename("n").reset_index())
