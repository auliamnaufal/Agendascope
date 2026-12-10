# ---- modul uas/viz.py ----
"""Visualisasi EDA dan hasil. Setiap fungsi mengembalikan (fig, insights: list[str]).

Semua gambar disimpan 300 dpi (savefig.dpi) agar tidak blur di naskah.
"""
from collections import Counter

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

mpl.rcParams.update({"figure.dpi": 110, "savefig.dpi": 300, "savefig.bbox": "tight",
                     "font.size": 10, "axes.titlesize": 11})

PORTAL_COLORS = {"kompas": "#1f5fa8", "cnbc": "#c0392b", "detik": "#2e8b57",
                 "suara": "#e08e0b", "liputan6": "#7d3c98"}
PORTAL_NAMES = {"kompas": "Kompas", "cnbc": "CNBC Indonesia", "detik": "detikInet",
                "suara": "Suara", "liputan6": "Liputan6"}
MODEL_COLORS = {"lsa": "#9ecae1", "nmf": "#2c7fb8", "plsa": "#bcbddc", "lda": "#7570b3", "bertopic": "#d95f0e",
                "combinedtm": "#1b9e77", "bertopic_kmeans": "#a6761d"}
FAMILY_COLORS = {"algebraic": "#2c7fb8", "probabilistic": "#7570b3", "neural": "#d95f0e", "hybrid": "#1b9e77"}


def _pc(p):
    return PORTAL_COLORS.get(p, "#555555")


def _pn(p):
    return PORTAL_NAMES.get(p, p)


def _ml(m):
    return MODEL_LABELS.get(m, m)


def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)


def _models_in(df):
    return [m for m in MODELS if m in set(df["model"])]


# ---------------- alur penelitian ----------------
def plot_flowchart():
    """Diagram alir penelitian dengan Start/End dan istilah tahap NLP baku."""
    X, XS = 4.3, 8.6           # kolom utama, kolom samping (data Trends)
    nodes = {                  # id: (teks, jenis, x, y)
        "start": ("Start", "term", X, 15),
        "data": ("Pengumpulan data\n5 portal berita teknologi (Jan–Nov 2026)", "io", X, 14),
        "prep": ("Preprocessing\ncleaning boilerplate · deduplikasi · filter < 600 karakter ·\n"
                 "irisan jendela waktu · stratified undersampling per bulan ·\n"
                 "tokenisasi · stopword removal", "proc", X, 12.75),
        "eda": ("Exploratory Data Analysis (EDA)", "proc", X, 11.5),
        "feat": ("Feature extraction\nBag-of-Words · TF-IDF · embedding dokumen (bge-m3)", "proc", X, 10.5),
        "tm": ("Topic modelling (satu konfigurasi grid)\naljabar: LSA · NMF   |   probabilistik: PLSA · LDA\n"
               "neural: BERTopic   |   hybrid: CombinedTM · BERTopic-KMeans", "proc", X, 9.25),
        "eval": ("Evaluasi: NPMI · u_mass · diversity · TQ + aturan tolak degeneratif", "proc", X, 8.0),
        "dec": ("Semua konfigurasi\ngrid sudah dicoba?", "dec", X, 6.9),
        "best": ("Pilih konfigurasi TQ terbaik per portal & model · uji ulang 3 seed ·\n"
                 "perplexity (model probabilistik) · eksperimen prior Dirichlet α", "proc", X, 5.8),
        "label": ("Error analysis · interpretasi linguistik · labelling · word intrusion · ekspor", "proc", X, 4.8),
        "agenda": ("Analisis kesesuaian agenda\nporsi berita per istilah (mingguan) vs minat pencarian\n"
                   "istilah layak saja · Spearman ρ & ρΔ, lag 0 (utama) dan ±1 minggu ·\n"
                   "koreksi Benjamini–Hochberg · uji robustnes (Kendall W, istilah sama)", "proc", X, 3.6),
        "trends": ("Data Google Trends\n30 istilah, mingguan\n(dibekukan)", "io", XS, 3.6),
        "end": ("End", "term", X, 2.4),
    }
    st = {"term": dict(boxstyle="round,pad=0.5,rounding_size=0.9", fc="#2a9d8f", ec="#1d6f65"),
          "proc": dict(boxstyle="square,pad=0.45", fc="#eef4fb", ec="#1f5fa8"),
          "io": dict(boxstyle="round,pad=0.45", fc="#fff5e6", ec="#e08e0b"),
          "dec": dict(boxstyle="round4,pad=0.5", fc="#fdecea", ec="#c0392b")}
    fig, ax = plt.subplots(figsize=(8, 12))
    ax.set_xlim(0, 10.5); ax.set_ylim(1.8, 15.6); ax.axis("off")
    T = {}
    for key, (txt, kind, x, y) in nodes.items():
        T[key] = ax.text(x, y, txt, ha="center", va="center", fontsize=10 if kind == "term" else 8.5,
                         color="white" if kind == "term" else "black",
                         fontweight="bold" if kind == "term" else None, bbox=dict(lw=1.3, **st[kind]))
    ax.set_title("Gambar 1. Alur penelitian", fontsize=11)
    fig.tight_layout()
    fig.canvas.draw()   # ukuran kotak diketahui -> panah menempel tepi kotak, tidak menimpa teks

    def link(a, b, pa, pb, color="#333333"):
        ax.annotate("", xy=pb, xycoords=T[b], xytext=pa, textcoords=T[a],
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.2, shrinkA=4, shrinkB=4))

    flow = ["start", "data", "prep", "eda", "feat", "tm", "eval", "dec", "best", "label", "agenda", "end"]
    for a, b in zip(flow, flow[1:]):
        link(a, b, (0.5, 0), (0.5, 1))
    link("trends", "agenda", (0, 0.5), (1, 0.5))
    # cabang "belum" kembali ke topic modelling (konfigurasi berikutnya)
    red = "#c0392b"
    inv = ax.transData.inverted()
    left = lambda key: inv.transform(T[key].get_bbox_patch().get_window_extent())[0, 0]
    xl = 0.35
    ax.plot([left("dec"), xl, xl], [nodes["dec"][3], nodes["dec"][3], nodes["tm"][3]], color=red, lw=1.1)
    ax.annotate("", xy=(left("tm"), nodes["tm"][3]), xytext=(xl, nodes["tm"][3]),
                arrowprops=dict(arrowstyle="-|>", color=red, lw=1.1, shrinkA=0, shrinkB=2))
    ax.text(xl + 0.12, 8.0, "belum:\nkonfigurasi\nberikutnya", fontsize=7.5, color=red)
    ax.text(X + 0.15, 6.35, "sudah", fontsize=8, color="#1d6f65")
    return fig, ["Start → pengumpulan data → preprocessing → EDA → feature extraction → topic modelling 7 model "
                 "(aljabar, probabilistik, neural, hybrid) + tuning (diulang untuk tiap konfigurasi grid) → evaluasi + "
                 "aturan tolak → pilih TQ terbaik, uji 3 seed, perplexity, eksperimen α → error analysis + interpretasi "
                 "linguistik + labelling + word intrusion → analisis agenda bersama data Trends + uji robustnes → End."]


# ---------------- EDA ----------------
def plot_monthly_volume(data, window):
    """Jumlah artikel mentah per bulan, satu panel per portal, angka di atas tiap titik."""
    portals = sorted(data)
    fig, axes = plt.subplots(len(portals), 1, figsize=(11, 1.9 * len(portals) + 0.6), sharex=True, squeeze=False)
    counts = {}
    months = sorted({str(m) for df in data.values() for m in df["date"].dropna().dt.to_period("M").unique()})
    for ax, p in zip(axes[:, 0], portals):
        s = data[p]["date"].dropna().dt.to_period("M").astype(str).value_counts().reindex(months, fill_value=0)
        counts[p] = s
        ax.plot(range(len(months)), s.values, marker="o", lw=2, color=_pc(p))
        for x, v in enumerate(s.values):
            ax.annotate(f"{v:,}".replace(",", "."), (x, v), textcoords="offset points", xytext=(0, 6),
                        ha="center", fontsize=8, color=_pc(p))
        ax.set_ylim(0, s.max() * 1.3 + 1)
        ax.set_ylabel(_pn(p), color=_pc(p), fontweight="bold", rotation=0, ha="right", va="center")
        ax.set_yticks([])
        ax.spines[["top", "right", "left"]].set_visible(False)
    axes[-1, 0].set_xticks(range(len(months)), months, rotation=0)
    fig.suptitle("Volume artikel mentah per bulan per portal (angka = jumlah artikel)", y=1.0)
    fig.tight_layout()
    ins = [f"Jendela efektif setelah irisan: {window[0]} s.d. {window[1]}."]
    for p, s in counts.items():
        s = s[s.index <= window[1][:7]]
        if len(s) > 1 and s.max() > 0:
            ratio = s.min() / s.max()
            ins.append(f"{_pn(p)}: rata-rata {s.mean():.0f} artikel/bulan; tersepi {s.idxmin()} ({s.min()}), "
                       f"teramai {s.idxmax()} ({s.max()})" + ("; volume tidak rata, porsi bulanan di bulan "
                                                              "sepi lebih berisik." if ratio < 0.6 else "."))
    return fig, ins


def plot_funnel(funnel, n_balanced):
    """Komposisi dokumen per portal: bersih vs dibuang (per alasan) + garis N seimbang."""
    reasons = ["dup_id", "dup_title", "short", "out_window"]
    colors = ["#bdc3c7", "#95a5a6", "#e67e22", "#c0392b"]
    f = funnel.set_index("portal")
    fig, ax = plt.subplots(figsize=(10, 3.8))
    left = np.zeros(len(f))
    bars = ax.barh(f.index, f["clean"], color="#2a9d8f", label="bersih")
    for b, v in zip(bars, f["clean"]):
        ax.text(b.get_width() / 2, b.get_y() + b.get_height() / 2, f"{v:,}".replace(",", "."),
                ha="center", va="center", color="white", fontsize=9, fontweight="bold")
    left += f["clean"].values
    for r, c in zip(reasons, colors):
        ax.barh(f.index, f[r], left=left, color=c, label=r)
        left += f[r].values
    for y, (tot, d) in enumerate(zip(f["raw"], f[reasons].sum(axis=1))):
        ax.text(tot * 1.01, y, f"dibuang {int(d)}", va="center", fontsize=8)
    ax.axvline(n_balanced, color="black", ls="--", lw=1)
    ax.text(n_balanced, 1.01, f"N seimbang = {n_balanced:,}".replace(",", "."), transform=ax.get_xaxis_transform(),
            ha="center", va="bottom", fontsize=9)
    ax.set_yticks(range(len(f)), [_pn(p) for p in f.index])
    ax.set_title("Funnel dokumen: mentah → bersih → N seimbang", pad=18)
    ax.set_xlabel("jumlah dokumen")
    ax.set_xlim(0, f["raw"].max() * 1.15)
    ax.legend(ncol=5, frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.2))
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    dropped = f[reasons].sum(axis=1)
    worst = dropped.idxmax()
    smallest = f["clean"].idxmin()
    ins = [f"Portal terkecil setelah dibersihkan: {_pn(smallest)} ({f['clean'].min():,} dokumen) → semua portal "
           f"di-undersample ke N = {n_balanced:,}.",
           f"Dokumen terbanyak dibuang: {_pn(worst)} ({int(dropped[worst])}, terutama "
           f"{f.loc[worst, reasons].astype(int).idxmax()})."]
    return fig, ins


def plot_length_box(corpus):
    """Distribusi panjang teks bersih (karakter) per portal, median ditulis di atas kotak."""
    portals = sorted(corpus["portal"].unique())
    lens = [corpus.loc[corpus["portal"] == p, "text_clean"].str.len().values for p in portals]
    fig, ax = plt.subplots(figsize=(10, 4))
    bp = ax.boxplot(lens, showfliers=False, patch_artist=True, widths=0.55)
    ax.set_xticks(range(1, len(portals) + 1), [_pn(p) for p in portals])
    for patch, p in zip(bp["boxes"], portals):
        patch.set_facecolor(_pc(p)); patch.set_alpha(0.55)
    for i, l in enumerate(lens, start=1):
        ax.text(i, np.percentile(l, 75), f"median\n{int(np.median(l)):,}".replace(",", "."),
                ha="center", va="bottom", fontsize=8)
    ax.axhline(600, color="black", ls=":", lw=1)
    ax.text(0.55, 640, "batas 600 karakter", fontsize=8)
    ax.set_title("Panjang teks bersih per portal (tanpa pencilan)")
    ax.set_ylabel("karakter")
    _style(ax)
    fig.tight_layout()
    med = {p: float(np.median(l)) for p, l in zip(portals, lens)}
    hi, lo = max(med, key=med.get), min(med, key=med.get)
    ins = [f"Median panjang teks: {', '.join(f'{_pn(p)} {int(v):,}' for p, v in sorted(med.items(), key=lambda x: -x[1]))} karakter.",
           f"Artikel {_pn(hi)} rata-rata {med[hi] / med[lo]:.1f}× lebih panjang dari {_pn(lo)}; perbedaan ini memengaruhi "
           "jumlah token per dokumen (dicatat di bagian batasan)."]
    return fig, ins


def top_terms(docs_tok, n=12):
    """Kata dengan frekuensi dokumen tertinggi (unigram)."""
    df = Counter()
    for d in docs_tok:
        df.update(set(d.split()))
    return [(w, c / max(len(docs_tok), 1)) for w, c in df.most_common(n)]


def plot_top_terms(balanced, n=12):
    """Kata paling sering (% dokumen) per portal, small multiples dengan angka di ujung batang."""
    portals = sorted(balanced["portal"].unique())
    fig, axes = plt.subplots(1, len(portals), figsize=(3.3 * len(portals), 4.6), squeeze=False)
    tops = {}
    for ax, p in zip(axes[0], portals):
        t = top_terms(balanced.loc[balanced["portal"] == p, "text_tok"].tolist(), n)
        tops[p] = [w for w, _ in t]
        vals = [100 * v for _, v in t][::-1]
        bars = ax.barh([w for w, _ in t][::-1], vals, color=_pc(p))
        for b, v in zip(bars, vals):
            ax.text(b.get_width() + 1, b.get_y() + b.get_height() / 2, f"{v:.0f}%", va="center", fontsize=7)
        ax.set_xlim(0, 115)
        ax.set_title(_pn(p), color=_pc(p), fontweight="bold")
        ax.set_xlabel("% dokumen")
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(axis="y", labelsize=8)
    fig.suptitle("Kata paling sering muncul per portal (frekuensi dokumen, setelah stopword)", y=1.0)
    fig.tight_layout()
    shared = set.intersection(*[set(v) for v in tops.values()]) if tops else set()
    ins = [f"Kata yang masuk {n} besar di semua portal: {', '.join(sorted(shared)) or '-'}."]
    for p, ws in tops.items():
        uniq = [w for w in ws if sum(w in v for v in tops.values()) == 1][:4]
        if uniq:
            ins.append(f"Khas {_pn(p)}: {', '.join(uniq)}.")
    return fig, ins


# ---------------- tuning & evaluasi ----------------
def plot_tuning(tuning):
    """TQ terhadap jumlah topik per model; satu garis per portal (nilai terbaik pada tiap k)."""
    models = _models_in(tuning)
    ncol = 4
    nrow = int(np.ceil(len(models) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(4 * ncol, 3.2 * nrow), squeeze=False, sharey=True)
    for ax, m in zip(axes.ravel(), models):
        g = tuning[tuning["model"] == m]
        for p, gp in g.groupby("portal"):
            s = gp.groupby("n_topics")["tq"].max().sort_index()
            ax.plot(s.index, s.values, marker="o", ms=4, color=_pc(p), label=_pn(p))
        ax.set_title(f"{_ml(m)} ({FAMILY_LABELS.get(MODEL_FAMILY.get(m), '')})", fontsize=10,
                     color=FAMILY_COLORS.get(MODEL_FAMILY.get(m), "black"))
        ax.set_xlabel("jumlah topik")
        _style(ax)
    for ax in axes.ravel()[len(models):]:
        ax.axis("off")
    axes[0, 0].set_ylabel("TQ = NPMI × diversity")
    axes[0, 0].legend(fontsize=7, frameon=False)
    fig.suptitle("Hyperparameter tuning: kualitas topik (TQ) per jumlah topik", y=1.0)
    fig.tight_layout()
    best = tuning.loc[tuning.groupby(["portal", "model"])["tq"].idxmax()]
    ins = [f"Konfigurasi dicoba: {len(tuning)} ({tuning.groupby('model').size().to_dict()}).",
           f"Rentang k terbaik: {int(best['n_topics'].min())}–{int(best['n_topics'].max())} topik; "
           f"median {int(best['n_topics'].median())}."]
    return fig, ins


def plot_model_eval(model_eval):
    """Heatmap portal × model untuk 4 metrik, angka di tiap sel."""
    me = model_eval.copy()
    portals = sorted(me["portal"].unique())
    models = _models_in(me)
    metrics = [("tq", "TQ = NPMI × diversity (↑)", "Greens"), ("npmi_mean", "NPMI (↑)", "Blues"),
               ("umass_mean", "u_mass (↑, mendekati 0)", "Purples"), ("diversity", "Topic diversity (↑)", "Oranges")]
    fig, axes = plt.subplots(2, 2, figsize=(16, 7.5))
    for ax, (col, title, cmap) in zip(axes.ravel(), metrics):
        piv = me.pivot(index="portal", columns="model", values=col).reindex(index=portals, columns=models)
        im = ax.imshow(piv.values, cmap=cmap, aspect="auto")
        ax.set_xticks(range(len(models)), [_ml(m) for m in models], rotation=30, ha="right", fontsize=8)
        ax.set_yticks(range(len(portals)), [_pn(p) for p in portals], fontsize=9)
        vmin, vmax = np.nanmin(piv.values), np.nanmax(piv.values)
        for i in range(piv.shape[0]):
            row_best = np.nanargmax(piv.values[i])
            for j in range(piv.shape[1]):
                v = piv.values[i, j]
                if np.isnan(v):
                    continue
                dark = (v - vmin) / (vmax - vmin + 1e-12) > 0.6
                ax.text(j, i, f"{v:.3f}" if abs(v) < 10 else f"{v:.1f}", ha="center", va="center", fontsize=7.5,
                        color="white" if dark else "black", fontweight="bold" if j == row_best else None)
        fams = [MODEL_FAMILY.get(m) for m in models]
        for j in range(1, len(models)):
            if fams[j] != fams[j - 1]:
                ax.axvline(j - 0.5, color="black", lw=1.5)
        for j, m in enumerate(models):
            ax.get_xticklabels()[j].set_color(FAMILY_COLORS.get(MODEL_FAMILY.get(m), "black"))
        ax.set_title(title + "   (tebal = terbaik per portal; garis = batas keluarga model)", fontsize=9)
    fig.tight_layout()
    best = me.loc[me.groupby("portal")["tq"].idxmax()].set_index("portal")["model"]
    rank = me.groupby("model")["tq"].mean().sort_values(ascending=False)
    fam = me.groupby("family")["tq"].mean().reindex(FAMILIES)
    ins = [f"TQ terbaik per portal: {', '.join(f'{_pn(p)}={_ml(m)}' for p, m in best.items())}.",
           f"Urutan model menurut rata-rata TQ: {', '.join(f'{_ml(m)} {v:+.3f}' for m, v in rank.items())}.",
           "Rata-rata TQ per keluarga: " + ", ".join(f"{FAMILY_LABELS[f]} {v:+.3f}" for f, v in fam.items()) + ".",
           f"Warna nama model = keluarga: {', '.join(f'{FAMILY_LABELS[f]}' for f in FAMILIES)} (biru, ungu, oranye, hijau).",
           "Metrik hanya sebanding di dalam portal yang sama (korpus acuan berbeda per portal)."]
    bt = me[me["model"] == "bertopic"]
    if len(bt):
        r = bt.loc[bt["outlier_pct"].idxmax()]
        ins.append(f"Outlier BERTopic-HDBSCAN {bt['outlier_pct'].min():.0f}–{bt['outlier_pct'].max():.0f}% "
                   f"(tertinggi {_pn(r['portal'])}); model lain 0%.")
    return fig, ins


def _topic_freq(r, t, max_words=30):
    """Bobot kata untuk wordcloud: frekuensi kata kunci topik di dokumen topik itu."""
    mask = np.asarray(r.doc_topic) == t
    vocab_index = {w: i for i, w in enumerate(r.vocab)}
    sums = np.asarray(r.X_count[mask].sum(axis=0)).ravel() if mask.any() else None
    freq = {}
    for w in r.keywords.get(t, [])[:max_words]:
        j = vocab_index.get(w)
        freq[w] = float(sums[j]) if (sums is not None and j is not None and sums[j] > 0) else 1.0
    return freq


def plot_portal_wordclouds(results, portal, model, n_top=3, labels=None):
    """Wordcloud 3 topik terbesar SATU portal (gambar terpisah per portal, resolusi tinggi)."""
    from wordcloud import WordCloud
    r = results[(portal, model)]
    sizes = pd.Series(np.asarray(r.doc_topic)).value_counts()
    sizes = sizes[sizes.index >= 0]
    top = list(sizes.index[:n_top])
    fig, axes = plt.subplots(1, n_top, figsize=(5.2 * n_top, 4.3), squeeze=False)
    ins = []
    for rank, (ax, t) in enumerate(zip(axes[0], top + [None] * (n_top - len(top))), start=1):
        ax.axis("off")
        if t is None:
            continue
        wc = WordCloud(width=1400, height=1000, background_color="white", prefer_horizontal=0.95, max_words=30,
                       color_func=lambda *a, c=_pc(portal), **k: c, random_state=42, margin=6)
        wc.generate_from_frequencies(_topic_freq(r, t))
        ax.imshow(wc, interpolation="lanczos")
        share = 100 * sizes[t] / len(r.doc_topic)
        name = (labels or {}).get((portal, model, int(t))) or f"Topik {t}"
        ax.set_title(f"#{rank} {name} — {share:.1f}% dokumen\n{', '.join(r.keywords[t][:5])}", fontsize=10)
        ins.append(f"#{rank} {name} ({share:.1f}% dok, {int(sizes[t])} artikel): {', '.join(r.keywords[t][:6])}.")
    fig.suptitle(f"{_pn(portal)} — tiga topik terbesar ({_ml(model)}); ukuran kata = frekuensi di dokumen topik",
                 fontsize=12, color=_pc(portal), fontweight="bold", y=1.02)
    fig.tight_layout()
    return fig, ins


# ---------------- kesesuaian agenda ----------------
def plot_rho_summary(summary, res="bulanan"):
    """Rata-rata ρ level dan ρΔ (selisih) per portal × model; angka = ρ̄ / ρ̄Δ dan jumlah istilah selaras kuat."""
    s = summary.copy()
    portals = sorted(s["portal"].unique())
    models = _models_in(s)
    fig, axes = plt.subplots(1, 2, figsize=(2.3 * len(models) + 3, 0.7 * len(portals) + 2.2), sharey=True)
    for ax, col, ttl in zip(axes, ["rho_mean", "rho_diff_mean"],
                            ["ρ level (dipengaruhi tren bersama)", "ρΔ selisih antarperiode (tren dikeluarkan)"]):
        piv = s.pivot(index="portal", columns="model", values=col).reindex(index=portals, columns=models)
        nn = s.pivot(index="portal", columns="model", values="n_with_rho").reindex(index=portals, columns=models)
        im = ax.imshow(piv.values, cmap="RdBu", vmin=-1, vmax=1, aspect="auto")
        for i in range(piv.shape[0]):
            for j in range(piv.shape[1]):
                v, n = piv.values[i, j], nn.values[i, j]
                if not np.isnan(v):
                    ax.text(j, i, f"{v:+.2f}\n(n={int(n)})", ha="center", va="center", fontsize=7.5)
        ax.set_xticks(range(len(models)), [_ml(m) for m in models], rotation=30, ha="right")
        ax.set_yticks(range(len(portals)), [_pn(p) for p in portals])
        ax.set_title(ttl, fontsize=10)
    fig.colorbar(im, ax=axes, fraction=0.02, label="rata-rata ρ")
    fig.suptitle(f"Kesesuaian agenda per istilah Trends, resolusi {res} (n = istilah yang diuji)", fontsize=11)
    agg = s.groupby("portal")["rho_diff_mean"].mean().sort_values(ascending=False)
    lv, df_ = s['rho_mean'].mean(), s['rho_diff_mean'].mean()
    ins = [f"Rata-rata ρ level {lv:+.2f} vs ρΔ {df_:+.2f}: " + (
           "ρ level jauh lebih tinggi -> sebagian keselarasan berasal dari tren bersama, bukan naik-turun yang sinkron."
           if lv - df_ > 0.1 else "keduanya serupa -> keselarasan (kalau ada) tidak sekadar efek tren bersama."),
           f"Urutan portal menurut rata-rata ρΔ: {', '.join(f'{_pn(p)} {v:+.2f}' for p, v in agg.items())}.",
           f"Istilah signifikan (q<0,05): level {int(s['n_sig_q05'].sum())}, selisih {int(s['n_sig_diff_q05'].sum())}; "
           f"selaras kuat POSITIF (ρ>0 dan ρΔ>0, keduanya q<0,05) {int(s['n_selaras_kuat'].sum())}, "
           f"berlawanan arah (keduanya negatif) {int(s['n_berlawanan'].sum())}, dari {int(s['n_with_rho'].sum())} uji."]
    return fig, ins


def plot_rho_heatmap(fit, res="bulanan"):
    """ρΔ tertinggi per portal × istilah (atas semua model); bintang = selaras kuat; sel kosong = istilah tidak terpetakan."""
    f = fit.dropna(subset=["rho_diff"])
    piv = f.groupby(["portal", "term"])["rho_diff"].max().unstack()
    strong = f.groupby(["portal", "term"])["selaras_kuat"].any().unstack().reindex_like(piv).fillna(False)
    oppo = f.groupby(["portal", "term"])["berlawanan"].any().unstack().reindex_like(piv).fillna(False)
    terms = piv.notna().sum().sort_values(ascending=False).index
    piv, strong, oppo = piv[terms], strong[terms], oppo[terms]
    fig, ax = plt.subplots(figsize=(max(6, 0.75 * len(terms) + 2), 0.6 * len(piv) + 1.6))
    im = ax.imshow(piv.values, cmap="RdBu", vmin=-1, vmax=1, aspect="auto")
    ax.set_xticks(range(len(terms)), terms, rotation=45, ha="right")
    ax.set_yticks(range(len(piv)), [_pn(p) for p in piv.index])
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            v = piv.values[i, j]
            if not np.isnan(v):
                mark = "*" if strong.values[i, j] else ("†" if oppo.values[i, j] else "")
                ax.text(j, i, f"{v:.2f}{mark}", ha="center", va="center", fontsize=8,
                        color="white" if abs(v) > 0.55 else "black")
    fig.colorbar(im, ax=ax, fraction=0.03, label="ρΔ maks")
    ax.set_title(f"ρΔ tertinggi per portal × istilah Google Trends layak, {res}, lag 0\n"
                 "(maks. atas semua model; * = selaras kuat positif; † = berlawanan arah)")
    fig.tight_layout()
    ins = []
    if len(f):
        best = f.loc[f["rho_diff"].idxmax()]
        ins.append(f"ρΔ tertinggi: {_pn(best['portal'])} / {_ml(best['model'])} → '{best['term']}' "
                   f"(ρΔ={best['rho_diff']:.2f}, q={best['q_bh_diff']:.3f}; ρ level={best['rho']:.2f}).")
    cover = piv.notna().sum(axis=1).sort_values(ascending=False)
    ins.append(f"Jumlah istilah Trends yang tercakup topik: {', '.join(f'{_pn(p)} {n}' for p, n in cover.items())}.")
    return fig, ins


def plot_alpha(alpha_df):
    """Pengaruh prior Dirichlet alpha (LDA, k terbaik per portal): sebaran topik per dokumen dan TQ."""
    a = alpha_df.sort_values("alpha")
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    for p, g in a.groupby("portal"):
        g = g.sort_values("alpha")
        axes[0].plot(range(len(g)), g["topik_per_dok"], marker="o", color=_pc(p), label=_pn(p))
        axes[1].plot(range(len(g)), g["tq"], marker="o", color=_pc(p), label=_pn(p))
        for ax, col in zip(axes, ["topik_per_dok", "tq"]):
            for x, v in enumerate(g[col]):
                ax.annotate(f"{v:.2f}", (x, v), textcoords="offset points", xytext=(0, 5), ha="center", fontsize=7,
                            color=_pc(p))
    labels = a.drop_duplicates("alpha_label").sort_values("alpha")["alpha_label"].tolist()
    for ax, yl in zip(axes, ["rata-rata jumlah topik berbobot ≥ 0,1 per dokumen", "TQ = NPMI × diversity"]):
        ax.set_xticks(range(len(labels)), [f"α = {l}" for l in labels]); ax.set_ylabel(yl); _style(ax)
    axes[0].legend(fontsize=8, frameon=False)
    fig.suptitle("Pengaruh prior Dirichlet α pada LDA (k terbaik tiap portal)")
    fig.tight_layout()
    g_a = a.groupby("alpha")[["topik_per_dok", "bobot_topik_utama"]].mean()
    w_lo, w_hi = g_a["bobot_topik_utama"].iloc[[0, -1]]
    n_lo, n_hi = g_a["topik_per_dok"].iloc[[0, -1]]
    if w_hi < w_lo - 0.01:
        arah = ("sesuai teori: α besar menyebar bobot dokumen ke lebih banyak topik, sehingga topik utama makin lemah "
                "dan lebih sedikit topik yang melewati ambang 0,1")
    elif w_hi > w_lo + 0.01:
        arah = "BERLAWANAN dengan teori (α besar seharusnya menyebar bobot); periksa konvergensi LDA"
    else:
        arah = "hampir tidak berubah"
    ins = [f"Bobot rata-rata topik utama per dokumen {w_lo:.2f} (α terkecil) -> {w_hi:.2f} (α terbesar); "
           f"jumlah topik berbobot ≥ 0,1 per dokumen {n_lo:.2f} -> {n_hi:.2f}: {arah}.",
           "TQ terbaik per portal: " + ", ".join(f"{_pn(p)} α={g.loc[g['tq'].idxmax(), 'alpha_label']}"
                                                  for p, g in a.groupby("portal")) + "."]
    w_small = g_a.loc[g_a.index < 0.5, "bobot_topik_utama"]
    if len(w_small) > 1 and w_small.max() - w_small.min() < 0.01:
        ins.insert(1, "Untuk α < 0,5 hasilnya hampir identik: artikel berita panjang (ratusan token), jadi bukti dari "
                      "kata di dokumen jauh lebih besar daripada prior; prior baru terasa pada α = 1.")
    return fig, ins


def show(fig_ins, out_path=None):
    """Simpan (300 dpi) + tampilkan figure lalu cetak insight."""
    fig, ins = fig_ins
    if out_path:
        fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.show()
    print("Insight:")
    for s in ins:
        print("  •", s)
