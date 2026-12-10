# 8c. Eksperimen prior Dirichlet alpha (ilustrasi slide 25-31; TIDAK dipakai untuk memilih model)
alpha_rows = []
for portal, P in PD.items():
    k = results[(portal, "lda")].params["k"]
    alpha_rows += alpha_experiment(P, k, ALPHA_GRID, seed=SEED, top_n=TOP_N)
alpha_df = pd.DataFrame(alpha_rows)
alpha_df.to_csv(os.path.join(OUT, "alpha_experiment.csv"), index=False)
show(plot_alpha(alpha_df), os.path.join(FIG, "hasil_2b_prior_dirichlet.png"))
display(alpha_df.pivot(index="alpha_label", columns="portal", values="topik_per_dok").round(2))
