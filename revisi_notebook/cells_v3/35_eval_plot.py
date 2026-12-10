show(plot_model_eval(model_eval), os.path.join(FIG, "hasil_2_evaluasi_model.png"))
# model acuan = rata-rata TQ tertinggi di 5 portal
BEST_MODEL = model_eval.groupby("model")["tq"].mean().idxmax()
print("Model acuan untuk wordcloud & grafik tren:", MODEL_LABELS[BEST_MODEL])
