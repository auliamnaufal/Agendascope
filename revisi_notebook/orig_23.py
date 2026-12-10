balanced, N = stratified_subsample(corpus, seed=SEED)
if SMOKE:
    balanced = (pd.concat([g.sample(min(300, len(g)), random_state=SEED)
                           for _, g in balanced.groupby("portal")])
                .sort_values(["portal", "date", "doc_id"]).reset_index(drop=True))
print("N per portal:", N)
display(balanced.pivot_table(index="month", columns="portal", values="doc_id", aggfunc="count"))