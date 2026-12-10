FIG = os.path.join(OUT, "figures")
os.makedirs(FIG, exist_ok=True)
show(plot_monthly_volume(data, corpus.attrs["window"]), os.path.join(FIG, "eda_1_volume_bulanan.png"))