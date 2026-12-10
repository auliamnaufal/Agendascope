# ---- modul uas/viz.py ----
"""Visualisasi EDA dan hasil. Setiap fungsi mengembalikan (fig, insights: list[str])."""
from collections import Counter

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PORTAL_COLORS = {"kompas": "#1f5fa8", "cnbc": "#c0392b", "detik": "#2e8b57",
                 "suara": "#e08e0b", "liputan6": "#7d3c98"}
MODEL_COLORS = {"lda": "#7f8c8d", "nmf": "#2c7fb8", "bertopic": "#d95f0e"}


def _pc(p):
    return PORTAL_COLORS.get(p, "#555555")


def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)


# ---------------- EDA ----------------
def plot_monthly_volume(data, window):
    """Jumlah artikel per bulan per portal (data mentah) + jendela efektif."""
    fig, ax = plt.subplots(figsize=(11, 4))
    counts = {}
    for p, df in sorted(data.items()):
        s = df["date"].dropna().dt.to_period("M").value_counts().sort_index()
        counts[p] = s
        ax.plot(s.index.astype(str), s.values, marker="o", lw=2, color=_pc(p), label=p)
    ax.set_title("Volume artikel mentah per bulan")
    ax.set_ylabel("artikel / bulan")
    ax.legend(ncol=5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12))
    _style(ax)
    fig.tight_layout()
    ins = [f"Jendela efektif setelah irisan: {window[0]} s.d. {window[1]}."]
    for p, s in counts.items():
        s = s[s.index.astype(str) <= window[1][:7]]
        if len(s) > 1 and s.max() > 0:
            ratio = s.min() / s.max()
            if ratio < 0.6:
                ins.append(f"{p}: volume tidak rata — bulan tersepi {s.idxmin()} ({s.min()}) hanya "
                           f"{ratio:.0%} dari bulan teramai {s.idxmax()} ({s.max()}); porsi bulanan di bulan sepi lebih berisik.")
    return fig, ins


def plot_funnel(funnel, n_balanced):
    """Komposisi dokumen per portal: bersih vs dibuang (per alasan) + garis N seimbang."""
    reasons = ["dup_id", "dup_title", "short", "out_window"]
    colors = ["#bdc3c7", "#95a5a6", "#e67e22", "#c0392b"]
    f = funnel.set_index("portal")
    fig, ax = plt.subplots(figsize=(10, 3.6))
    left = np.zeros(len(f))
    ax.barh(f.index, f["clean"], color="#2a9d8f", label="bersih")
    left += f["clean"].values
    for r, c in zip(reasons, colors):
        ax.barh(f.index, f[r], left=left, color=c, label=r)
        left += f[r].values
    ax.axvline(n_balanced, color="black", ls="--", lw=1)
    ax.text(n_balanced, 1.01, f"N seimbang = {n_balanced:,}", transform=ax.get_xaxis_transform(),
            ha="center", va="bottom", fontsize=9)
    ax.set_title("Funnel dokumen: mentah → bersih → N seimbang", pad=18)
    ax.set_xlabel("jumlah dokumen")
    ax.legend(ncol=5, frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.2))
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    dropped = f[reasons].sum(axis=1)
    worst = dropped.idxmax()
    smallest = f["clean"].idxmin()
    ins = [f"Portal terkecil setelah dibersihkan: {smallest} ({f['clean'].min():,} dokumen) → semua portal "
           f"disubsampel ke N = {n_balanced:,}.",
           f"Dokumen terbanyak dibuang: {worst} ({int(dropped[worst])}, terutama "
           f"{f.loc[worst, reasons].astype(int).idxmax()})."]
    return fig, ins


def plot_length_box(corpus):
    """Distribusi panjang teks bersih (karakter) per portal."""
    portals = sorted(corpus["portal"].unique())
    lens = [corpus.loc[corpus["portal"] == p, "text_clean"].str.len().values for p in portals]
    fig, ax = plt.subplots(figsize=(10, 4))
    bp = ax.boxplot(lens, showfliers=False, patch_artist=True, widths=0.55)
    ax.set_xticks(range(1, len(portals) + 1), portals)
    for patch, p in zip(bp["boxes"], portals):
        patch.set_facecolor(_pc(p)); patch.set_alpha(0.55)
    ax.axhline(600, color="black", ls=":", lw=1)
    ax.text(0.55, 640, "batas 600 karakter", fontsize=8)
    ax.set_title("Panjang teks bersih per portal (tanpa pencilan)")
    ax.set_ylabel("karakter")
    _style(ax)
    fig.tight_layout()
    med = {p: float(np.median(l)) for p, l in zip(portals, lens)}
    hi, lo = max(med, key=med.get), min(med, key=med.get)
    ins = [f"Median panjang teks: {', '.join(f'{p} {int(v):,}' for p, v in sorted(med.items(), key=lambda x: -x[1]))} karakter.",
           f"Artikel {hi} rata-rata {med[hi] / med[lo]:.1f}× lebih panjang dari {lo}; perbedaan ini memengaruhi "
           "jumlah token per dokumen (dicatat di bagian batasan)."]
    return fig, ins


def top_terms(docs_tok, n=12):
    """Kata dengan frekuensi dokumen tertinggi (unigram)."""
    df = Counter()
    for d in docs_tok:
        df.update(set(d.split()))
    return [(w, c / max(len(docs_tok), 1)) for w, c in df.most_common(n)]


def plot_top_terms(balanced, n=12):
    """Kata paling sering (% dokumen) per portal, small multiples."""
    portals = sorted(balanced["portal"].unique())
    fig, axes = plt.subplots(1, len(portals), figsize=(3.1 * len(portals), 4.2), squeeze=False)
    tops = {}
    for ax, p in zip(axes[0], portals):
        t = top_terms(balanced.loc[balanced["portal"] == p, "text_tok"].tolist(), n)
        tops[p] = [w for w, _ in t]
        ax.barh([w for w, _ in t][::-1], [100 * v for _, v in t][::-1], color=_pc(p))
        ax.set_title(p, color=_pc(p), fontweight="bold")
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
            ins.append(f"Khas {p}: {', '.join(uniq)}.")
    return fig, ins


# ---------------- hasil ----------------
def plot_model_eval(model_eval):
    """u_mass, diversity, % outlier per portal x model."""
    me = model_eval.copy()
    portals = sorted(me["portal"].unique())
    models = [m for m in ["lda", "nmf", "bertopic"] if m in set(me["model"])]
    x = np.arange(len(portals)); w = 0.8 / len(models)
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    for ax, col, title in zip(axes, ["umass_mean", "diversity", "outlier_pct"],
                              ["Coherence u_mass (lebih tinggi = lebih baik)", "Topic diversity",
                               "% dokumen outlier"]):
        for i, m in enumerate(models):
            v = me[me["model"] == m].set_index("portal").reindex(portals)[col]
            ax.bar(x + i * w - 0.4 + w / 2, v, w, label=m, color=MODEL_COLORS[m])
        ax.set_xticks(x, portals); ax.set_title(title, fontsize=10)
        _style(ax)
    axes[0].legend(frameon=False)
    fig.tight_layout()
    best_u = me.loc[me.groupby("portal")["umass_mean"].idxmax()].set_index("portal")["model"]
    best_d = me.loc[me.groupby("portal")["diversity"].idxmax()].set_index("portal")["model"]
    cnt_u = best_u.value_counts()
    ins = [f"u_mass terbaik paling sering dicapai {cnt_u.idxmax()} ({cnt_u.max()} dari {len(best_u)} portal); "
           f"diversity terbaik: {best_d.value_counts().idxmax()}.",
           "u_mass hanya sebanding di dalam portal yang sama (korpus berbeda per portal)."]
    bt = me[me["model"] == "bertopic"]
    if len(bt):
        r = bt.loc[bt["outlier_pct"].idxmax()]
        ins.append(f"Outlier BERTopic {bt['outlier_pct'].min():.0f}–{bt['outlier_pct'].max():.0f}%; tertinggi di "
                   f"{r['portal']} — porsi topiknya dihitung dari dokumen non-outlier saja.")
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


def plot_topic_wordclouds(results, model, n_top=3):
    """Wordcloud 3 topik terbesar per portal untuk satu model."""
    from wordcloud import WordCloud
    portals = sorted({p for p, m in results if m == model})
    fig, axes = plt.subplots(len(portals), n_top, figsize=(4.2 * n_top, 2.6 * len(portals)), squeeze=False)
    ins = []
    for row, p in zip(axes, portals):
        r = results[(p, model)]
        sizes = pd.Series(np.asarray(r.doc_topic)).value_counts()
        sizes = sizes[sizes.index >= 0]
        top = list(sizes.index[:n_top])
        for ax, t in zip(row, top + [None] * (n_top - len(top))):
            ax.axis("off")
            if t is None:
                continue
            wc = WordCloud(width=420, height=240, background_color="white", prefer_horizontal=0.95,
                           color_func=lambda *a, c=_pc(p), **k: c, random_state=42)
            wc.generate_from_frequencies(_topic_freq(r, t))
            ax.imshow(wc, interpolation="bilinear")
            share = 100 * sizes[t] / len(r.doc_topic)
            ax.set_title(f"{p} · t{t} · {share:.0f}% dok", fontsize=9)
        if top:
            ins.append(f"{p}: topik terbesar ({100 * sizes.iloc[0] / len(r.doc_topic):.0f}% dok) = "
                       f"{', '.join(r.keywords[top[0]][:4])}.")
    fig.suptitle(f"Tiga topik terbesar per portal — {model.upper()}", y=1.0)
    fig.tight_layout()
    return fig, ins


def plot_rho_summary(summary):
    """Rata-rata rho per portal x model (jawaban RQ utama) + jumlah topik ber-rho."""
    s = summary.copy()
    portals = sorted(s["portal"].unique())
    models = [m for m in ["lda", "nmf", "bertopic"] if m in set(s["model"])]
    x = np.arange(len(portals)); w = 0.8 / len(models)
    fig, ax = plt.subplots(figsize=(10, 4))
    for i, m in enumerate(models):
        g = s[s["model"] == m].set_index("portal").reindex(portals)
        bars = ax.bar(x + i * w - 0.4 + w / 2, g["rho_mean"], w, label=m, color=MODEL_COLORS[m])
        for b, n in zip(bars, g["n_with_rho"]):
            h = b.get_height()
            if pd.notna(n) and pd.notna(h):
                ax.text(b.get_x() + b.get_width() / 2, h, f"{int(n)}", ha="center",
                        va="bottom" if h >= 0 else "top", fontsize=7)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks(x, portals)
    ax.set_ylabel("rata-rata ρ Spearman")
    ax.set_title("Kesesuaian agenda: rata-rata ρ topik vs Google Trends (n = topik ber-ρ)")
    ax.legend(frameon=False)
    _style(ax)
    fig.tight_layout()
    agg = s.groupby("portal")["rho_mean"].mean().sort_values(ascending=False)
    ins = [f"Urutan portal menurut rata-rata ρ (dirata-rata atas 3 model): "
           f"{', '.join(f'{p} {v:+.2f}' for p, v in agg.items())}.",
           f"Topik signifikan setelah koreksi BH (q<0,05): {int(s['n_sig_q05'].sum())} dari "
           f"{int(s['n_with_rho'].sum())} topik ber-ρ — dengan ±11 bulan, perbedaan antarportal belum bisa "
           "disebut nyata secara statistik."]
    return fig, ins


def plot_rho_heatmap(fit):
    """rho tertinggi per portal x istilah Trends (atas semua model); sel kosong = tidak ada topik terpetakan."""
    f = fit.dropna(subset=["rho"])
    piv = f.groupby(["portal", "term"])["rho"].max().unstack()
    terms = piv.notna().sum().sort_values(ascending=False).index
    piv = piv[terms]
    fig, ax = plt.subplots(figsize=(max(6, 0.75 * len(terms) + 2), 0.6 * len(piv) + 1.6))
    im = ax.imshow(piv.values, cmap="RdBu", vmin=-1, vmax=1, aspect="auto")
    ax.set_xticks(range(len(terms)), terms, rotation=45, ha="right")
    ax.set_yticks(range(len(piv)), piv.index)
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            v = piv.values[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=8,
                        color="white" if abs(v) > 0.55 else "black")
    fig.colorbar(im, ax=ax, fraction=0.03, label="ρ maks")
    ax.set_title("ρ tertinggi per portal × istilah Google Trends")
    fig.tight_layout()
    best = f.loc[f["rho"].idxmax()] if len(f) else None
    ins = []
    if best is not None:
        ins.append(f"ρ tertinggi: {best['portal']} / {best['model']} topik {int(best['topic'])} → "
                   f"'{best['term']}' (ρ={best['rho']:.2f}, q={best['q_bh']:.3f}).")
    cover = piv.notna().sum(axis=1).sort_values(ascending=False)
    ins.append(f"Jumlah istilah Trends yang tercakup topik: {', '.join(f'{p} {n}' for p, n in cover.items())}.")
    return fig, ins


def show(fig_ins, out_path=None):
    """Simpan + tampilkan figure lalu cetak insight."""
    fig, ins = fig_ins
    if out_path:
        fig.savefig(out_path, dpi=130, bbox_inches="tight")
    plt.show()
    print("Insight:")
    for s in ins:
        print("  •", s)