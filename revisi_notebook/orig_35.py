show(plot_model_eval(model_eval), os.path.join(FIG, "hasil_1_evaluasi_model.png"))
# model acuan untuk visual berikutnya = yang paling sering memberi u_mass terbaik per portal
BEST_MODEL = model_eval.loc[model_eval.groupby("portal")["umass_mean"].idxmax(), "model"].value_counts().idxmax()
print("Model acuan untuk wordcloud & grafik tren:", BEST_MODEL)