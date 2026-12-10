balanced["text_tok"] = [" ".join(tokenize(t, STOPWORDS)) for t in balanced["text_clean"]]
print("Dokumen tanpa token:", int((balanced["text_tok"].str.len() == 0).sum()))
print(balanced.groupby("portal")["text_tok"].apply(lambda s: s.str.split().str.len().mean()).round(1))