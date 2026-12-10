# 9c. Interpretasi linguistik L1-L7
import re as _re2
from collections import Counter

ling_rows = []
addl = lambda kode, portal, model, item, nilai, ket="": ling_rows.append(
    dict(kode=kode, portal=portal, model=model, item=str(item), nilai=nilai, keterangan=ket))

# L1 morfologi: kelompok kata dasar (Sastrawi) di kosakata unigram + topik yang mengulang kata dasar
try:
    from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
    _stemmer, _stem_cache = StemmerFactory().create_stemmer(), {}
    _stem = lambda w: _stem_cache.setdefault(w, _stemmer.stem(w) if w not in _stem_cache else None) or _stem_cache[w]
except ImportError:
    _stem = None
    print("L1 dilewati: paket Sastrawi tidak terpasang.")
if _stem:
    l1 = []
    for portal, P in PD.items():
        uni = [w for w in P.vocab if " " not in w]
        df = dict(zip(P.vocab, np.asarray(P.X_bin.sum(axis=0)).ravel()))
        groups = {}
        for w in uni:
            groups.setdefault(_stem(w), []).append(w)
        multi = {s: sorted(ws, key=lambda w: -df[w]) for s, ws in groups.items() if len(ws) > 1}
        top = sorted(multi.items(), key=lambda kv: -sum(df[w] for w in kv[1]))[:5]
        rep = 0
        r = results[(portal, BEST_MODEL)]
        for ws in r.keywords.values():
            stems = [_stem(x) for w in ws for x in w.split()]
            rep += any(c > 1 for c in Counter(stems).values())
        l1.append(dict(portal=portal, kata_unigram=len(uni), kata_dasar=len(groups), kelompok_multi_bentuk=len(multi),
                       topik_ulang_kata_dasar=f"{rep}/{len(r.keywords)}",
                       contoh="; ".join(f"{s}: {', '.join(ws[:4])}" for s, ws in top)))
        addl("L1", portal, BEST_MODEL, "kelompok kata dasar multi-bentuk", len(multi), l1[-1]["contoh"])
        addl("L1", portal, BEST_MODEL, "topik mengulang kata dasar", rep, f"dari {len(r.keywords)} topik")
    print(f"L1 · morfologi (model acuan {MODEL_LABELS[BEST_MODEL]}):")
    display(pd.DataFrame(l1))

# L2 polisemi: tetangga kookurensi terkuat (NPMI dokumen) per portal
POLYSEMY = ["air", "mega", "fire", "fc", "galaxy", "awan", "jaringan", "note", "bank", "mesin"]


def neighbours(P, w, n=6, min_df=5):
    vi = P.__dict__.setdefault("_vocab_index", {x: i for i, x in enumerate(P.vocab)})
    if w not in vi:
        return None
    Xb = P.X_bin
    N = Xb.shape[0]
    col = Xb[:, vi[w]]
    co = np.asarray((Xb.T @ col).todense()).ravel()
    df = np.asarray(Xb.sum(axis=0)).ravel()
    with np.errstate(divide="ignore", invalid="ignore"):
        pmi = np.log((co * N) / (df * df[vi[w]]))
        sc = pmi / -np.log(co / N)
    sc[(co < min_df) | (np.arange(len(sc)) == vi[w])] = -np.inf
    sc[[i for i, x in enumerate(P.vocab) if w in x.split()]] = -np.inf
    return [P.vocab[i] for i in np.argsort(-sc)[:n] if np.isfinite(sc[i])]


l2 = []
for w in POLYSEMY:
    for portal, P in PD.items():
        nb = neighbours(P, w)
        if nb:
            l2.append(dict(kata=w, portal=portal, df=int(P.X_bin[:, P._vocab_index[w]].sum()), tetangga=", ".join(nb)))
            addl("L2", portal, "-", w, l2[-1]["df"], l2[-1]["tetangga"])
l2 = pd.DataFrame(l2)
print("L2 · polisemi: tetangga kookurensi terkuat per portal (beda tetangga = beda makna)")
display(l2)

# L3 campur kode + L4 entitas bernama / kode produk + L7 unigram vs bigram (kata kunci semua model)
try:
    import nltk
    try:
        EN = set(w.lower() for w in nltk.corpus.words.words())
    except LookupError:
        nltk.download("words", quiet=True)
        EN = set(w.lower() for w in nltk.corpus.words.words())
except Exception:
    EN = set()
    print("L3: kamus NLTK words tidak tersedia -> proporsi bahasa Inggris tidak dihitung.")


def proper_ratio(portal, words, n_docs=600):
    """Proporsi kemunculan kata yang berhuruf kapital di TENGAH kalimat (indikasi nama diri) di teks asli."""
    txt = " ".join(balanced.loc[balanced.portal == portal, "text_clean"].head(n_docs).astype(str))
    out = {}
    for w in words:
        hits = _re2.findall(r"(?<=[a-z,;] )(" + _re2.escape(w) + r")\b", txt, flags=_re2.I)
        if len(hits) >= 5:
            out[w] = float(np.mean([h[0].isupper() for h in hits]))
    return out


l34 = []
for (portal, model), r in results.items():
    kws = [w for ws in r.keywords.values() for w in ws]
    uni = [w for w in kws if " " not in w]
    prop = proper_ratio(portal, set(uni)) if model == BEST_MODEL else {}
    l34.append(dict(portal=portal, model=model, kata_kunci=len(kws),
                    inggris_pct=100 * np.mean([all(x in EN for x in w.split()) for w in kws]) if EN else np.nan,
                    angka_pct=100 * np.mean([bool(_re2.search(r"\d", w)) for w in kws]),
                    bigram_pct=100 * np.mean([" " in w for w in kws]),
                    nama_diri_pct=(100 * np.mean([v >= 0.8 for v in prop.values()]) if prop else np.nan)))
    if model == BEST_MODEL:
        names = sorted([w for w, v in prop.items() if v >= 0.8], key=lambda w: -prop[w])[:10]
        addl("L4", portal, model, "nama diri di kata kunci", l34[-1]["nama_diri_pct"], ", ".join(names))
        addl("L4", portal, model, "kode produk/angka", l34[-1]["angka_pct"],
             ", ".join(sorted({w for w in kws if _re2.search(r"\d", w)})[:10]))
        if EN:
            addl("L3", portal, model, "kata kunci berbahasa Inggris", l34[-1]["inggris_pct"],
                 ", ".join(sorted({w for w in kws if all(x in EN for x in w.split())})[:12]))
l34 = pd.DataFrame(l34)
print("L3/L4/L7 · komposisi kata kunci (rata-rata 5 portal; nama diri hanya dihitung untuk model acuan):")
comp = l34.groupby("model")[["inggris_pct", "angka_pct", "bigram_pct", "nama_diri_pct"]].mean().reindex(MODELS)
comp["npmi_raw - npmi"] = (model_eval.assign(d=model_eval.npmi_raw - model_eval.npmi_mean)
                           .groupby("model")["d"].mean().reindex(MODELS))
display(comp.rename(index=MODEL_LABELS).round(2))
for m, row in comp.iterrows():
    addl("L7", "semua", m, "bigram di kata kunci (%)", row.bigram_pct, f"npmi_raw - npmi = {row['npmi_raw - npmi']:.3f}")

# L5 register per portal: log-odds ratio berprior Dirichlet informatif (Monroe dkk., 2008), unigram
cnt = {p: Counter(x for d in balanced.loc[balanced.portal == p, "text_tok"] for x in d.split()) for p in PD}
allc = sum(cnt.values(), Counter())
vocab_l5 = [w for w, c in allc.items() if c >= 30]
a0 = np.array([allc[w] for w in vocab_l5], float)
a0 = a0 / a0.sum() * 1000                              # prior: frekuensi korpus gabungan, total 1000 pseudo-count
l5 = []
for p in PD:
    y_i = np.array([cnt[p][w] for w in vocab_l5], float)
    y_j = np.array([allc[w] - cnt[p][w] for w in vocab_l5], float)
    ni, nj, A = y_i.sum(), y_j.sum(), a0.sum()
    delta = (np.log((y_i + a0) / (ni + A - y_i - a0)) - np.log((y_j + a0) / (nj + A - y_j - a0)))
    z = delta / np.sqrt(1 / (y_i + a0) + 1 / (y_j + a0))
    top = [vocab_l5[i] for i in np.argsort(-z)[:12]]
    sents = balanced.loc[balanced.portal == p, "text_clean"].astype(str).str.split(r"(?<=[.!?])\s+")
    l5.append(dict(portal=p, kata_khas=", ".join(top),
                   kata_per_kalimat=float(np.mean([len(s.split()) for ss in sents for s in ss if s.strip()])),
                   token_per_dok=float(balanced.loc[balanced.portal == p, "text_tok"].str.split().str.len().mean())))
    addl("L5", p, "-", "kata khas (log-odds z)", float(np.sort(z)[-1]), ", ".join(top))
print("L5 · register per portal:")
display(pd.DataFrame(l5).round(1))

# L6 artefak preprocessing di kata kunci
ART = {"frasa gabungan": r"^(amerikaserikat|dolaras)$", "mata uang/angka": r"^(rp|us|usd)?\d+[a-z]*$",
       "token 2 huruf": r"^[a-z]{2}$"}
l6 = []
for (portal, model), r in results.items():
    kws = {x for ws in r.keywords.values() for w in ws for x in w.split()}
    for nama, pat in ART.items():
        hits = sorted(w for w in kws if _re2.match(pat, w))
        if hits:
            l6.append(dict(portal=portal, model=model, artefak=nama, n=len(hits), contoh=", ".join(hits[:8])))
            addl("L6", portal, model, nama, len(hits), ", ".join(hits[:8]))
l6 = pd.DataFrame(l6, columns=["portal", "model", "artefak", "n", "contoh"])
print("L6 · artefak preprocessing yang masih muncul di kata kunci (jumlah token unik, semua portal):")
display(l6.groupby(["artefak", "model"])["n"].sum().unstack().reindex(columns=MODELS).fillna(0).astype(int)
        .rename(columns=MODEL_LABELS))

ling_df = pd.DataFrame(ling_rows)
ling_df.to_csv(os.path.join(OUT, "linguistic_analysis.csv"), index=False)
print(f"linguistic_analysis.csv: {len(ling_df)} baris ->", ling_df.groupby("kode").size().to_dict())
