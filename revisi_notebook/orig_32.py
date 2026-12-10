results, evals, timing = {}, [], []
for portal in sorted(balanced["portal"].unique()):
    sub = balanced[balanced["portal"] == portal].reset_index(drop=True)
    docs_tok = sub["text_tok"].tolist()
    for model in ["lda", "nmf"]:
        t0 = time.time()
        r = fit_classic(docs_tok, model, k=K_RUN, top_n=TOP_N, seed=SEED)
        results[(portal, model)] = r
        timing.append(dict(portal=portal, step=model, seconds=round(time.time() - t0, 1)))
    t0 = time.time()
    emb = embed(sub["text_clean"].tolist(), os.path.join(OUT, f"emb_{portal}{'_smoke' if SMOKE else ''}.npy"))
    timing.append(dict(portal=portal, step="embed", seconds=round(time.time() - t0, 1)))
    t0 = time.time()
    r = fit_bertopic(docs_tok, emb, k=K_RUN, top_n=TOP_N, seed=SEED,
                     min_cluster_size=10 if SMOKE else 30)
    results[(portal, "bertopic")] = r
    timing.append(dict(portal=portal, step="bertopic", seconds=round(time.time() - t0, 1)))
    for model in MODELS:
        evals.append(evaluate(portal, results[(portal, model)]))
    print(portal, "selesai")
display(pd.DataFrame(timing).pivot(index="portal", columns="step", values="seconds"))