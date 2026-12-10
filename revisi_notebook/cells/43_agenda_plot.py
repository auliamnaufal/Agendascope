def plot_agenda(fit, shares, trends, model, res, k=3):
    """Porsi istilah (garis tebal) vs minat Trends (garis putus), z-score; 3 istilah dengan ρΔ tertinggi per portal."""
    portals = sorted(fit["portal"].unique())
    fig, axes = plt.subplots(len(portals), 1, figsize=(11, 3.0 * len(portals)), squeeze=False)
    tr = trends.set_index(["term", "period"])["interest"]
    z = lambda s: (s - s.mean()) / (s.std() or 1)
    for ax, p in zip(axes[:, 0], portals):
        g = fit[(fit.portal == p) & (fit.model == model)].dropna(subset=["rho_diff"]).nlargest(k, "rho_diff")
        for j, r in enumerate(g.itertuples()):
            s = shares[(shares.portal == p) & (shares.model == model) & (shares.term == r.term)
                       & (shares.resolution == res)].set_index("period")["share"].sort_index()
            x = tr.loc[r.term].reindex(s.index)
            xs = pd.to_datetime(s.index)
            ax.plot(xs, z(s), color=f"C{j}", lw=2, marker="o", ms=2.5, label=f"porsi berita '{r.term}'")
            ax.plot(xs, z(x), color=f"C{j}", lw=1.3, ls="--",
                    label=f"Trends '{r.term}' (ρ={r.rho:.2f}; ρΔ={r.rho_diff:.2f}{' *' if r.selaras_kuat else (' †' if r.berlawanan else '')})")
        ax.set_title(f"{PORTAL_NAMES.get(p, p)} — {MODEL_LABELS[model]}, {res} "
                     "(z-score; garis putus = Google Trends; * = selaras kuat; † = berlawanan)", color=PORTAL_COLORS.get(p))
        ax.axhline(0, color="grey", lw=0.6)
        if len(g):
            ax.legend(fontsize=7.5, ncol=2, frameon=False, loc="upper left")
        ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, f"hasil_6_tren_{model}.png"), dpi=300, bbox_inches="tight")
    plt.show()


# hanya model utama, supaya tidak terlalu banyak grafik; model lain ada di tabel di atas
plot_agenda(fit, shares, TR[RES], PRIMARY, RES)
