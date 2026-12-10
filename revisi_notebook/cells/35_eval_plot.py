show(plot_model_eval(model_eval), os.path.join(FIG, "hasil_2_evaluasi_model.png"))
# model acuan = rata-rata TQ tertinggi di 5 portal (ditetapkan SEBELUM analisis Trends)
BEST_MODEL = model_eval.groupby("model")["tq"].mean().idxmax()
print("Model acuan untuk wordcloud, demo, dan analisis agenda utama:", MODEL_LABELS[BEST_MODEL],
      f"({FAMILY_LABELS[MODEL_FAMILY[BEST_MODEL]]})")
