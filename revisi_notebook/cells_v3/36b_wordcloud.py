# opsional: {(portal, model, topik): "label"} dari labeling_sheet.csv yang sudah diisi tim
TOPIC_LABELS = {}
for i, portal in enumerate(sorted(PD), start=1):
    show(plot_portal_wordclouds(results, portal, BEST_MODEL, n_top=3, labels=TOPIC_LABELS),
         os.path.join(FIG, f"hasil_3_wordcloud_{i}_{portal}_{BEST_MODEL}.png"))
