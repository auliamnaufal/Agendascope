# 7a. Feature extraction per portal: BoW, TF-IDF, embedding dokumen
t_all = time.time()
PD, timing = {}, []
for portal in sorted(balanced["portal"].unique()):
    sub = balanced[balanced["portal"] == portal].reset_index(drop=True)
    docs_tok = sub["text_tok"].tolist()
    cv = make_vectorizer("count")
    Xc = cv.fit_transform(docs_tok)
    Xt = make_vectorizer("tfidf", vocabulary=cv.vocabulary_).fit_transform(docs_tok)
    t0 = time.time()
    emb = embed(sub["text_clean"].tolist(), os.path.join(OUT, f"emb_{portal}{'_smoke' if SMOKE else ''}.npy"))
    timing.append(dict(portal=portal, step="embed_doc", seconds=round(time.time() - t0, 1)))
    PD[portal] = PortalData(portal, docs_tok, cv, Xc, cv.get_feature_names_out(), Xt, emb,
                            neural_vocab(Xc, NEURAL_VOCAB))
    print(f"{portal:9s} dok={Xc.shape[0]:,}  kosakata={Xc.shape[1]:,}  kosakata neural={len(PD[portal].sel):,}")

print(f"feature extraction selesai | {time.time() - t_all:.0f} detik")
