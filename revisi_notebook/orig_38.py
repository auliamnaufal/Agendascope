paths = write_outputs(OUT, balanced.drop(columns=["text_tok"]), results, evals, funnel, dropped, status)
for p in paths:
    print(f"{os.path.basename(p):28s} {os.path.getsize(p):>12,d} B")