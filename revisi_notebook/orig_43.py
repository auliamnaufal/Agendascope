def plot_agenda(fit, shares, trends, model, k=3):
    portals = sorted(fit["portal"].unique())
    fig, axes = plt.subplots(len(portals), 1, figsize=(11, 3.2 * len(portals)), squeeze=False)
    tr = trends.set_index(["term", "month"])["interest"]
    z = lambda s: (s - s.mean()) / (s.std() or 1)
    for ax, p in zip(axes[:, 0], portals):
        g = fit[(fit.portal == p) & (fit.model == model)].dropna(subset=["rho"]).nlargest(k, "rho")
        for j, r in enumerate(g.itertuples()):
            s = shares[(shares.portal == p) & (shares.model == model) & (shares.topic == r.topic)].set_index("month")["share"]
            x = tr.loc[r.term].reindex(s.index)
            ax.plot(s.index, z(s), color=f"C{j}", lw=2, label=f"porsi t{r.topic}")
            ax.plot(s.index, z(x), color=f"C{j}", lw=1.5, ls="--", label=f"Trends '{r.term}' (ρ={r.rho:.2f})")
        ax.set_title(f"{p} — {model.upper()} (z-score; garis putus = Google Trends)")
        if len(g):
            ax.legend(fontsize=8, ncol=2)
        ax.tick_params(axis="x", rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, f"hasil_5_tren_{model}.png"), dpi=130)
    plt.show()


# hanya model acuan, supaya tidak terlalu banyak grafik; model lain ada di tabel di atas
plot_agenda(fit, shares, trends, BEST_MODEL)