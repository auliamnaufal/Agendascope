model_eval = pd.DataFrame(evals)
display(model_eval.round(3))
for (portal, model), r in results.items():
    print(f"\n== {portal} / {model} ==")
    for t in list(r.keywords)[:3]:
        print(f"  t{t:>2} ({int((r.doc_topic == t).sum())} dok): {', '.join(r.keywords[t])}")