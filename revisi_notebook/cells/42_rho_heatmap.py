show(plot_rho_heatmap(fit, RES), os.path.join(FIG, "hasil_5_rho_heatmap.png"))
if RES == "mingguan":   # analisis sekunder: lag ±1 minggu
    lag_tab = (fit_all[(fit_all.resolution == RES)].dropna(subset=["rho"]).groupby(["model", "lag"])
               .agg(rhoΔ_rata=("rho_diff", "mean"), selaras_kuat=("selaras_kuat", "sum"), berlawanan=("berlawanan", "sum"))
               .unstack("lag").reindex(MODELS).rename(index=MODEL_LABELS))
    print("Analisis sekunder lag (+1 = berita mendahului pencarian; -1 = pencarian mendahului berita):")
    display(lag_tab.round(3))
