#!/usr/bin/env python3
"""Regenerate all paper figures from data/facts.json and orig/*.png.

Run from anywhere:  python3 PAPER/fig/make_figures.py
Outputs (PAPER/fig/): fig_flow, fig_balanced_monthly, fig_funnel, fig_length_tokens,
fig_top_terms, fig_eval, fig_wordcloud, fig_rho_portal, fig_rho_heatmap, fig_trend_nmf (.png)
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FACTS = json.loads((ROOT / "data" / "facts.json").read_text())
ORIG = ROOT / "orig"

DPI = 220
PORTALS = ["kompas", "cnbc", "detik", "suara", "liputan6"]
PNAME = {"kompas": "Kompas", "cnbc": "CNBC Indonesia", "detik": "detikInet",
         "suara": "Suara", "liputan6": "Liputan6"}
PSHORT = {"kompas": "Kompas", "cnbc": "CNBC", "detik": "detikInet",
          "suara": "Suara", "liputan6": "Liputan6"}
PCOL = {"kompas": "#1f5fa8", "cnbc": "#c0392b", "detik": "#2e8b57",
        "suara": "#e08e0b", "liputan6": "#7d3c98"}
MODELS = ["lda", "nmf", "bertopic"]
MNAME = {"lda": "LDA", "nmf": "NMF", "bertopic": "BERTopic"}
MCOL = {"lda": "#7f8c8d", "nmf": "#2c7fb8", "bertopic": "#d95f0e"}

plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 9,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.linewidth": 0.8, "font.family": "DejaVu Sans",
})


def save(fig, name):
    fig.savefig(HERE / name, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", name)


# ---------------------------------------------------------------- fig_balanced
def fig_balanced():
    bm = FACTS["balanced_monthly"]
    months = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov*"]
    x = np.arange(len(months))
    fig, ax = plt.subplots(figsize=(6.5, 3.0))
    ax.axvspan(9.5, 10.5, color="#eeeeee", zorder=0)
    ax.text(10, 545, "parsial\n(16 hari)", ha="center", va="top", fontsize=9, color="#555")
    for p in PORTALS:
        ax.plot(x, bm[p], marker="o", ms=4, lw=1.8, color=PCOL[p], label=PNAME[p])
    ax.set_xticks(x)
    ax.set_xticklabels(months)
    ax.set_ylim(0, 560)
    ax.set_ylabel("Jumlah dokumen per bulan")
    ax.set_xlabel("Bulan (2026); *November hanya 1\u201316 November")
    ax.yaxis.grid(True, lw=0.4, color="#ddd")
    ax.set_axisbelow(True)
    ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(0.5, 1.17), frameon=False,
              handlelength=1.4, columnspacing=1.0, fontsize=9)
    save(fig, "fig_balanced_monthly.png")


# ---------------------------------------------------------------- fig_funnel
def fig_funnel():
    cols = FACTS["funnel_columns"]
    fn = FACTS["funnel"]
    order = sorted(PORTALS, key=lambda p: fn[p][0])  # smallest raw at bottom? keep descending top
    order = order[::-1]
    segs = [("clean", "Lolos (bersih)", "#9fb8d6"),
            ("dup_id", "ID duplikat", "#8e44ad"),
            ("dup_title", "Judul duplikat", "#e08e0b"),
            ("short", "Terlalu pendek (<600 karakter)", "#c0392b"),
            ("out_window", "Di luar jendela waktu", "#2c3e50")]
    fig, ax = plt.subplots(figsize=(6.5, 3.2))
    y = np.arange(len(order))[::-1]
    for yi, p in zip(y, order):
        row = dict(zip(cols, fn[p]))
        left = 0
        for key, _, col in segs:
            v = row[key]
            if v:
                ax.barh(yi, v, left=left, color=col, height=0.58, edgecolor="white", lw=0.4)
            left += v
        removed = row["raw"] - row["clean"]
        ax.text(left + 90, yi, f"{row['raw']:,}  (\u2212{removed})" if removed else f"{row['raw']:,}",
                va="center", ha="left", fontsize=9)
    ax.axvline(FACTS["N_balanced"], color="black", ls="--", lw=1.1)
    ax.text(FACTS["N_balanced"] + 80, y[0] + 0.62, f"N seimbang = {FACTS['N_balanced']:,}",
            ha="left", va="bottom", fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels([PNAME[p] for p in order])
    ax.set_xlim(0, 8800)
    ax.set_ylim(-0.6, len(order) - 0.1 + 0.35)
    ax.set_xlabel("Jumlah artikel (label: total mentah dan jumlah dibuang)")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
    ax.xaxis.grid(True, lw=0.4, color="#ddd")
    ax.set_axisbelow(True)
    ax.legend(handles=[Patch(color=c, label=l) for _, l, c in segs], ncol=3, loc="upper center",
              bbox_to_anchor=(0.45, -0.2), frameon=False, fontsize=9, columnspacing=1.0,
              handlelength=1.2)
    save(fig, "fig_funnel.png")


# ---------------------------------------------------------------- fig_length
def fig_length():
    fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.9))
    panels = [("median_chars", "Median panjang teks bersih (karakter)", "{:,.0f}"),
              ("mean_tokens", "Rata-rata token per dokumen", "{:.1f}")]
    for ax, (key, title, fmt) in zip(axes, panels):
        vals = [FACTS[key][p] for p in PORTALS]
        b = ax.bar(range(5), vals, color=[PCOL[p] for p in PORTALS], width=0.7)
        for rect, v in zip(b, vals):
            ax.text(rect.get_x() + rect.get_width() / 2, v + max(vals) * 0.015, fmt.format(v),
                    ha="center", va="bottom", fontsize=9)
        ax.set_xticks(range(5))
        ax.set_xticklabels([PSHORT[p] for p in PORTALS], rotation=40, ha="right")
        ax.set_ylim(0, max(vals) * 1.15)
        ax.set_title(title, fontsize=9.5)
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
        ax.yaxis.grid(True, lw=0.4, color="#ddd")
        ax.set_axisbelow(True)
    fig.tight_layout(w_pad=1.5)
    save(fig, "fig_length_tokens.png")


# ---------------------------------------------------------------- fig_eval
def fig_eval():
    ev = {(r["portal"], r["model"]): r for r in FACTS["model_eval"]}
    panels = [("umass", "Koherensi u_mass\n(lebih tinggi = lebih baik)"),
              ("diversity", "Keragaman topik\n(lebih tinggi = lebih baik)"),
              ("outlier_pct", "Dokumen outlier (%)\n(lebih rendah = lebih baik)")]
    fig, axes = plt.subplots(1, 3, figsize=(6.4, 3.2))
    w = 0.26
    base = -1.7  # u_mass bars are drawn from this baseline so that taller = closer to 0
    for ax, (key, title) in zip(axes, panels):
        if key == "outlier_pct":
            vals = np.array([ev[(p, "bertopic")][key] for p in PORTALS])
            ax.bar(range(5), vals, width=0.6, color=MCOL["bertopic"])
            for xv, v in zip(range(5), vals):
                ax.text(xv, v + 0.8, f"{v:.1f}", ha="center", va="bottom", fontsize=9)
            ax.set_ylim(0, 40)
        else:
            for j, m in enumerate(MODELS):
                vals = np.array([ev[(p, m)][key] for p in PORTALS], dtype=float)
                xs = np.arange(5) + (j - 1) * w
                if key == "umass":
                    ax.bar(xs, vals - base, bottom=base, width=w, color=MCOL[m])
                else:
                    ax.bar(xs, vals, width=w, color=MCOL[m])
            if key == "umass":
                ax.set_ylim(base, -1.0)
                ax.set_yticks([-1.6, -1.4, -1.2, -1.0])
            else:
                ax.set_ylim(0.6, 1.0)
                ax.set_yticks([0.6, 0.7, 0.8, 0.9, 1.0])
        ax.set_xticks(range(5))
        ax.set_xticklabels([PSHORT[p] for p in PORTALS], rotation=50, ha="right",
                           rotation_mode="anchor")
        ax.set_title(title, fontsize=9.5)
        ax.yaxis.grid(True, lw=0.4, color="#ddd")
        ax.set_axisbelow(True)
    fig.legend(handles=[Patch(color=MCOL[m], label=MNAME[m]) for m in MODELS], ncol=3,
               loc="upper center", bbox_to_anchor=(0.5, 1.03), frameon=False, fontsize=9,
               handlelength=1.2, columnspacing=1.4)
    fig.subplots_adjust(left=0.08, right=0.99, top=0.76, bottom=0.27, wspace=0.42)
    fig.text(0.5, 0.0, "Sumbu u_mass dan keragaman dipotong (tidak mulai dari nol).\nPanel outlier: hanya BERTopic (LDA dan NMF: 0 %).", ha="center", va="top", fontsize=9,
             color="#444")
    save(fig, "fig_eval.png")


# ---------------------------------------------------------------- fig_rho
def fig_rho():
    summ = {(r["portal"], r["model"]): r for r in FACTS["agenda_summary"]}
    pm = FACTS["portal_rho_mean_over_models"]
    fig, ax = plt.subplots(figsize=(6.5, 3.5))
    w = 0.26
    bbox = dict(boxstyle="square,pad=0.08", fc="white", ec="none")
    for j, m in enumerate(MODELS):
        xs = np.arange(5) + (j - 1) * w
        vals = [summ[(p, m)]["rho_mean"] for p in PORTALS]
        ax.bar(xs, vals, width=w, color=MCOL[m], label=MNAME[m])
        for xv, v, p in zip(xs, vals, PORTALS):
            n = summ[(p, m)]["n_with_rho"]
            if v >= 0:
                ax.text(xv, v + 0.008, str(n), ha="center", va="bottom", fontsize=9,
                        zorder=6, bbox=bbox)
            else:
                ax.text(xv, v - 0.008, str(n), ha="center", va="top", fontsize=9,
                        zorder=6, bbox=bbox)
    for i, p in enumerate(PORTALS):
        ax.plot([i - 1.5 * w, i + 1.5 * w], [pm[p]] * 2, color="black", lw=1.6, ls=(0, (3, 2)),
                zorder=4)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks(range(5))
    ax.set_xticklabels([PNAME[p] for p in PORTALS])
    ax.set_ylabel("\u03c1 Spearman rata-rata\n(porsi topik vs. Trends)")
    ax.set_xlabel("Angka di atas/bawah batang = jumlah topik yang memiliki \u03c1")
    ax.set_ylim(-0.14, 0.32)
    ax.yaxis.grid(True, lw=0.4, color="#ddd")
    ax.set_axisbelow(True)
    handles = [Patch(color=MCOL[m], label=MNAME[m]) for m in MODELS]
    handles.append(Line2D([0], [0], color="black", lw=1.6, ls=(0, (3, 2)),
                          label="Rata-rata portal lintas model"))
    ax.legend(handles=handles, ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.0),
              frameon=False, fontsize=9, handlelength=1.6, columnspacing=1.0)
    save(fig, "fig_rho_portal.png")


# ---------------------------------------------------------------- fig_heatmap
def fig_heatmap():
    hm = FACTS["rho_heatmap"]
    terms = hm["terms"]
    data = np.array([[np.nan if v is None else v for v in hm[p]] for p in PORTALS])
    cover = (~np.isnan(data)).sum(0)
    meanrho = np.nanmean(data, axis=0)
    order = sorted(range(len(terms)), key=lambda i: (-cover[i], -meanrho[i]))
    data = data[:, order]
    terms = [terms[i] for i in order]
    cover = cover[order]
    cmap = plt.get_cmap("RdBu").copy()
    cmap.set_bad("#f4f4f4")
    fig, ax = plt.subplots(figsize=(5.7, 2.9))
    im = ax.imshow(np.ma.masked_invalid(data), cmap=cmap, vmin=-1, vmax=1, aspect="auto")
    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            v = data[i, j]
            if np.isnan(v):
                continue
            s = f"{v:.2f}".replace("0.", ".")
            ax.text(j, i, s, ha="center", va="center", fontsize=9,
                    color="white" if abs(v) > 0.65 else "black")
    ax.set_xticks(range(len(terms)))
    ax.set_xticklabels(terms, rotation=45, ha="right")
    ax.set_yticks(range(5))
    ax.set_yticklabels([PNAME[p] for p in PORTALS])
    ax.set_xticks(np.arange(-0.5, len(terms)), minor=True)
    ax.set_yticks(np.arange(-0.5, 5), minor=True)
    ax.grid(which="minor", color="white", lw=1.2)
    ax.tick_params(which="both", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    top = ax.secondary_xaxis("top")
    top.set_xticks(range(len(terms)))
    top.set_xticklabels([str(c) for c in cover], fontsize=9)
    top.tick_params(length=0)
    top.spines["top"].set_visible(False)
    top.set_xlabel("jumlah portal yang tercakup per istilah", fontsize=9, color="#444")
    cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.015)
    cb.set_label("\u03c1 Spearman maksimum")
    cb.outline.set_visible(False)
    save(fig, "fig_rho_heatmap.png")


# ---------------------------------------------------------------- fig_flow
def fig_flow():
    W, H = 6.5, 6.6
    fig = plt.figure(figsize=(W * 0.96, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    def box(x, y, w, h, text, fc="#f2f5f9", ec="#34495e", nbold=1, fs=9, tc="black"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.07",
                                    fc=fc, ec=ec, lw=1.1))
        lines = text.split("\n")
        n = len(lines)
        lh = 0.165
        y0 = y + h / 2 + (n - 1) * lh / 2
        for k, ln in enumerate(lines):
            ax.text(x + w / 2, y0 - k * lh, ln, ha="center", va="center", fontsize=fs, color=tc,
                    fontweight="bold" if k < nbold else "normal")

    def arrow(p0, p1, color="#34495e", style="-|>", conn="arc3", ls="-"):
        ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=11, lw=1.2,
                                     color=color, connectionstyle=conn, ls=ls,
                                     shrinkA=0, shrinkB=0))

    bw, gap = 2.0, 0.25
    xs = [0.0, bw + gap, 2 * (bw + gap)]
    # Row A: steps 1-3
    yA, hA = 5.55, 0.95
    box(xs[0], yA, bw, hA, "1. Pengumpulan data\nScraping 5 portal berita\n(rubrik teknologi)")
    box(xs[1], yA, bw, hA, "2. Pembersihan\nDe-duplikasi, filter panjang,\nirisan jendela waktu")
    box(xs[2], yA, bw, hA, "3. Penyeimbangan\nSampel berstrata bulan\nN = 3,907 per portal")
    arrow((xs[0] + bw, yA + hA / 2), (xs[1], yA + hA / 2))
    arrow((xs[1] + bw, yA + hA / 2), (xs[2], yA + hA / 2))
    # Row B: step 4
    yB, hB = 4.55, 0.6
    box(0, yB, W, hB, "4. Tokenisasi: huruf kecil, 842 stopword, tanpa stemming")
    arrow((xs[2] + bw / 2, yA), (xs[2] + bw / 2, yB + hB))
    # Row C: three model branches
    yC, hC = 3.25, 0.95
    branches = [("LDA", "Count bag-of-words", "lda", "#eceeef"),
                ("NMF", "TF-IDF (1\u20132-gram)", "nmf", "#e4f0f8"),
                ("BERTopic", "bge-m3 \u2192 UMAP \u2192\nHDBSCAN \u2192 reduksi ke 12", "bertopic", "#fbe9dc")]
    for x, (nm, sub, key, fc) in zip(xs, branches):
        box(x, yC, bw, hC, f"{nm}  (k = 12)\n{sub}", fc=fc, ec=MCOL[key])
        arrow((x + bw / 2, yB), (x + bw / 2, yC + hC))
    # Row D: steps 5 and 6 (+ Google Trends input)
    yD, hD = 1.85, 0.95
    box(xs[0], yD, bw, hD, "5. Evaluasi kualitas\ntopik\nu_mass, keragaman,\n% outlier (RQ2)", nbold=2)
    box(xs[1], yD, bw, hD, "6. Kesesuaian agenda\nPemetaan topik\u2013istilah,\nporsi bulanan,\n\u03c1 Spearman + koreksi BH")
    box(xs[2], yD, bw, hD, "Google Trends\n30 istilah, Indonesia,\nbulanan (CSV beku)", fc="#fdf3dc",
        ec="#e08e0b")
    arrow((xs[2], yD + hD / 2), (xs[1] + bw, yD + hD / 2), color="#e08e0b")
    # bus from branches to 5 and 6
    yBus = 2.98
    for x in xs:
        ax.plot([x + bw / 2] * 2, [yC, yBus], color="#34495e", lw=1.2)
    ax.plot([xs[0] + bw / 2, xs[2] + bw / 2], [yBus, yBus], color="#34495e", lw=1.2)
    arrow((xs[0] + bw / 2, yBus), (xs[0] + bw / 2, yD + hD))
    arrow((xs[1] + bw / 2, yBus), (xs[1] + bw / 2, yD + hD))
    # Row E: step 7
    yE, hE = 0.45, 0.8
    box(xs[1], yE, bw, hE, "7. Peringkat portal\nKesesuaian agenda\nper portal (RQ1)", fc="#e6f4ea",
        ec="#2e8b57")
    arrow((xs[1] + bw / 2, yD), (xs[1] + bw / 2, yE + hE))
    save(fig, "fig_flow.png")


# ---------------------------------------------------------------- image crops
def _rgb(src):
    im = Image.open(ORIG / src).convert("RGBA")
    bg = Image.new("RGBA", im.size, "white")
    bg.alpha_composite(im)
    return bg.convert("RGB")


def _runs(mask):
    out, i = [], 0
    while i < len(mask):
        if mask[i]:
            j = i
            while j < len(mask) and mask[j]:
                j += 1
            out.append((i, j))
            i = j
        else:
            i += 1
    return out


def _cut_title(rgb, pad=6):
    """Remove the first content band (suptitle) of the image."""
    rows = (np.asarray(rgb.convert("L")) < 245).any(axis=1)
    r = _runs(rows)
    cut = max(0, r[1][0] - pad)
    return rgb.crop((0, cut, rgb.width, rgb.height)), cut


def crop_title(src, dst):
    rgb, cut = _cut_title(_rgb(src))
    rgb.save(HERE / dst)
    print("wrote", dst, "cut", cut)


def restack_terms(src, dst, gap=24, minsep=15):
    """Crop suptitle, then restack the 5 panels into 2 rows (3 + 2), left-aligned."""
    rgb, _ = _cut_title(_rgb(src))
    cols = (np.asarray(rgb.convert("L")) < 245).any(axis=0)
    blanks = [r for r in _runs(~cols) if r[1] - r[0] >= minsep and r[0] > 0 and r[1] < rgb.width]
    cuts = [0] + [(a + b) // 2 for a, b in blanks] + [rgb.width]
    assert len(cuts) == 6, cuts
    panels = [rgb.crop((cuts[i], 0, cuts[i + 1], rgb.height)) for i in range(5)]
    w1 = sum(p.width for p in panels[:3])
    h = rgb.height
    canvas = Image.new("RGB", (w1, 2 * h + gap), "white")
    x = 0
    for p in panels[:3]:
        canvas.paste(p, (x, 0))
        x += p.width
    x = 0
    for p in panels[3:]:
        canvas.paste(p, (x, h + gap))
        x += p.width
    canvas.save(HERE / dst)
    print("wrote", dst, canvas.size)


def split_trend(src, dst_a, dst_b, minsep=12):
    """Split the 5-row trend figure into rows 1-3 and rows 4-5 along panel gaps."""
    rgb = _rgb(src)
    rows = (np.asarray(rgb.convert("L")) < 245).any(axis=1)
    blanks = [r for r in _runs(~rows) if r[1] - r[0] >= minsep and r[0] > 0 and r[1] < rgb.height]
    cuts = [(a + b) // 2 for a, b in blanks]
    assert len(cuts) == 4, cuts
    rgb.crop((0, 0, rgb.width, cuts[2])).save(HERE / dst_a)
    rgb.crop((0, cuts[2], rgb.width, rgb.height)).save(HERE / dst_b)
    print("wrote", dst_a, dst_b, cuts)


def copy_rgb(src, dst):
    _rgb(src).save(HERE / dst)
    print("wrote", dst)


if __name__ == "__main__":
    fig_balanced()
    fig_funnel()
    fig_length()
    fig_eval()
    fig_rho()
    fig_heatmap()
    fig_flow()
    copy_rgb("raw_monthly_volume.png", "fig_raw_monthly.png")
    restack_terms("top_terms.png", "fig_top_terms.png")
    crop_title("wordcloud_nmf.png", "fig_wordcloud.png")
    split_trend("trend_nmf.png", "fig_trend_a.png", "fig_trend_b.png")
