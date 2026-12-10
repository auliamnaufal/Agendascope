trend_path = find_portal_file("trends.csv", ROOTS)
assert trend_path, "trends.csv (dataset google_trend_tm) belum dilampirkan."
trends = pd.read_csv(trend_path)
trends["month"] = trends["month"].astype(str).str[:7]
print(trend_path, trends.shape, trends["month"].min(), "->", trends["month"].max())

topics_df = pd.read_csv(os.path.join(OUT, "topics.csv"))
doc_topics_df = pd.read_csv(os.path.join(OUT, "doc_topics.csv"))
fit, shares = agenda_fit(topics_df, doc_topics_df, trends)
summary = summarize(fit)
fit.to_csv(os.path.join(OUT, "topic_term_mapping_rho.csv"), index=False)
shares.to_csv(os.path.join(OUT, "topic_monthly_share.csv"), index=False)
summary.to_csv(os.path.join(OUT, "agenda_fit_summary.csv"), index=False)
display(summary.round(3))
display(fit[["portal", "model", "topic", "keywords", "term", "score", "rho", "p", "q_bh", "n_months"]]
        .sort_values(["portal", "model", "rho"], ascending=[True, True, False]).round(3))