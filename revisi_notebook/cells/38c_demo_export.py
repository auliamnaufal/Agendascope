# Ekspor model demo (dipakai web AgendaScope): NMF per portal = kosakata, IDF, dan matriks topik-kata H.
# Inferensi artikel baru: tokenisasi sama -> TF-IDF (idf ini, norma L2) -> w = argmin ||x - wH|| dengan w >= 0
# (NMF.transform). NMF dipilih karena transform-nya deterministik dan cukup dihitung ulang di browser.
# Penolakan teks luar topik: galat rekonstruksi relatif ||x - wH|| / ||x||. Teks yang direkonstruksi lebih buruk
# daripada 90% dokumen latih dianggap di luar ruang topik portal itu (model topik sendiri selalu memaksa ada topik).
import scipy.sparse as sp
import scipy.sparse.linalg
DEMO_DIR = os.path.join(OUT, "demo_model")
os.makedirs(DEMO_DIR, exist_ok=True)
lab_sheet = pd.read_csv(os.path.join(OUT, "labeling_sheet.csv"))
demo_info = {}
for portal, P in PD.items():
    r = results[(portal, "nmf")]
    est = r.extra["estimator"]
    tfv = make_vectorizer("tfidf", vocabulary=P.cv.vocabulary_).fit(P.docs_tok)
    H = est.components_
    thr = H.max(axis=1, keepdims=True) * 1e-3                      # buang bobot sangat kecil -> berkas ringan
    topics = []
    for t in range(H.shape[0]):
        idx = np.flatnonzero(H[t] >= thr[t])
        lab = lab_sheet.query("portal == @portal and model == 'nmf' and topic == @t")["label"]
        topics.append(dict(topic=t, keywords=r.keywords[t], label=str(lab.iloc[0]) if len(lab) and pd.notna(lab.iloc[0]) else "",
                           n_docs=int((r.doc_topic == t).sum()),
                           h_idx=idx.tolist(), h_val=np.round(H[t, idx], 5).tolist()))
    conf = r.doc_weight[r.doc_topic >= 0]
    Wtr = est.transform(P.Xt)
    resid = np.linalg.norm((P.Xt - sp.csr_matrix(Wtr @ H)).toarray(), axis=1) / np.maximum(
        sp.linalg.norm(P.Xt, axis=1), 1e-12)
    model = dict(portal=portal, model="nmf", params=r.params, k=int(H.shape[0]),
                 vocab=[str(v) for v in P.vocab], idf=np.round(tfv.idf_, 5).tolist(),
                 confidence_q10=float(np.quantile(conf, 0.10)), confidence_q50=float(np.quantile(conf, 0.50)),
                 residual_q90=float(np.quantile(resid, 0.90)),
                 topics=topics)
    path = os.path.join(DEMO_DIR, f"{portal}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(model, f, ensure_ascii=False, separators=(",", ":"))
    demo_info[portal] = (est, tfv, model)
    print(f"{portal:9s} k={model['k']:>2d}  kosakata={len(model['vocab']):,}  galat rekonstruksi q90="
          f"{model['residual_q90']:.3f}  {os.path.getsize(path) / 1e6:.1f} MB")
with open(os.path.join(DEMO_DIR, "preprocess.json"), "w", encoding="utf-8") as f:
    json.dump(dict(stopwords=sorted(STOPWORDS), phrases=PHRASES, token_regex=_TOKEN.pattern,
                   hyphen_regex=_HYPHEN.pattern, ngram=[1, 2]), f, ensure_ascii=False)


def demo_predict(text, portal, min_terms=5):
    """Prediksi topik NMF untuk artikel baru, persis seperti yang akan dilakukan web demo."""
    est, tfv, model = demo_info[portal]
    tok = " ".join(tokenize(text, STOPWORDS))
    x = tfv.transform([tok])
    n_terms = int(x.nnz)
    w = est.transform(x).ravel()
    s = w.sum()
    if s == 0 or n_terms < min_terms:
        return dict(topic=-1, confidence=0.0, n_terms=n_terms, keputusan="tidak dikenali (kosakata terlalu sedikit)")
    p = w / s
    resid = float(np.linalg.norm(x.toarray().ravel() - w @ est.components_) / max(sp.linalg.norm(x), 1e-12))
    t = int(p.argmax())
    order = np.sort(p)[::-1]
    keputusan = ("luar topik (galat rekonstruksi tinggi)" if resid > model["residual_q90"] else
                 "yakin" if p[t] >= model["confidence_q50"] else
                 "sedang" if p[t] >= model["confidence_q10"] else "tidak yakin")
    return dict(topic=t, confidence=float(p[t]), margin=float(order[0] - order[1]), n_terms=n_terms, residual=resid,
                keywords=", ".join(model["topics"][t]["keywords"][:5]), keputusan=keputusan)
