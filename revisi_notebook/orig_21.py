corpus, funnel, dropped = build_corpus(data)
print("Jendela efektif (irisan portal):", corpus.attrs["window"])
display(funnel)
display(dropped.groupby(["portal", "reason"]).size().rename("n").reset_index())

# contoh hasil pembersihan: 2 artikel per portal
for p, g in corpus.groupby("portal"):
    for r in g.sample(2, random_state=SEED).itertuples():
        print(f"[{p}] {r.title}\n   {r.text_clean[:300]!r}\n")