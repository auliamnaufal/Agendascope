# ---- modul uas/agenda_term.py (revisi) ----
"""Kesesuaian agenda dengan ISTILAH sebagai unit analisis.

Perbaikan atas versi per-topik:
1. Unit analisis = istilah Trends. Porsi semua topik yang dipetakan ke istilah yang sama dijumlahkan,
   sehingga satu (portal, model, istilah) menghasilkan tepat satu rho (tidak ada rho ganda yang tidak independen).
2. Selain rho pada level deret, dihitung rho pada SELISIH antarperiode (first difference, rho_Δ).
   Dua deret yang sama-sama naik sepanjang tahun bisa ber-rho tinggi tanpa naik-turun yang sinkron;
   rho_Δ hanya mengukur apakah perubahan periode ke periode searah.
3. Dua resolusi: bulanan (n = 11) dan mingguan (n ≈ 47, resolusi asli Google Trends) -> daya uji lebih besar.
"""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

MIN_N = {"bulanan": 6, "mingguan": 20}


def to_period(dates, resolution):
    d = pd.to_datetime(pd.Series(dates))
    if resolution == "bulanan":
        return d.dt.to_period("M").astype(str).values
    # minggu Google Trends dimulai hari Minggu -> tanggal Minggu awal pekan
    return (d - pd.to_timedelta((d.dt.day_of_week + 1) % 7, unit="D")).dt.strftime("%Y-%m-%d").values


def trends_long(df, resolution):
    """trends.csv (term, month, interest) atau trends_weekly_aligned.csv (date + 1 kolom per istilah) -> term, period, interest."""
    if resolution == "bulanan":
        t = df.rename(columns={"month": "period"}).copy()
        t["period"] = t["period"].astype(str).str[:7]
        return t[["term", "period", "interest"]]
    t = df.melt(id_vars="date", var_name="term", value_name="interest")
    t["period"] = pd.to_datetime(t["date"]).dt.strftime("%Y-%m-%d")
    return t[["term", "period", "interest"]]


def map_topics(topics):
    """Peta topik -> istilah (aturan map_topic yang sama dengan versi lama), satu baris per topik."""
    tp = topics[topics["topic"].astype(int) != -1].reset_index(drop=True).copy()
    maps = [map_topic([k.strip() for k in str(kw).split("|")]) for kw in tp["keywords"]]
    return pd.concat([tp, pd.DataFrame(maps)], axis=1)


def term_shares(topic_map, doc_topics, resolution):
    """Porsi per periode = dok yang topiknya terpetakan ke istilah t / semua dok portal di periode itu (outlier ikut di penyebut)."""
    d = doc_topics.merge(topic_map[["portal", "model", "topic", "term"]], on=["portal", "model", "topic"], how="left")
    d["period"] = to_period(d["date"], resolution)
    tot = d.groupby(["portal", "model", "period"]).size().rename("n_period").reset_index()
    cnt = d.dropna(subset=["term"]).groupby(["portal", "model", "term", "period"]).size().rename("n_term").reset_index()
    keys = topic_map.dropna(subset=["term"])[["portal", "model", "term"]].drop_duplicates()
    out = keys.merge(tot, on=["portal", "model"]).merge(cnt, on=["portal", "model", "term", "period"], how="left")
    out["n_term"] = out["n_term"].fillna(0).astype(int)
    out["share"] = out["n_term"] / out["n_period"]
    out["resolution"] = resolution
    return out.sort_values(["portal", "model", "term", "period"]).reset_index(drop=True)


def _rho(a, b):
    if len(a) < 3 or len(np.unique(a)) < 2 or len(np.unique(b)) < 2:
        return np.nan, np.nan
    r, p = spearmanr(a, b)
    return float(r), float(p)


def term_fit(shares, trends, resolution, topic_map):
    """Satu baris per (portal, model, istilah): rho level, rho_Δ (selisih), q-BH keduanya per (portal, model)."""
    tr = trends.set_index(["term", "period"])["interest"]
    terms_avail = set(tr.index.get_level_values(0))
    ntop = topic_map.dropna(subset=["term"]).groupby(["portal", "model", "term"])["topic"].apply(
        lambda s: "|".join(str(int(x)) for x in sorted(s)))
    rows = []
    for (p, m, t), g in shares.groupby(["portal", "model", "term"]):
        rec = dict(portal=p, model=m, term=t, resolution=resolution, topics=ntop.get((p, m, t), ""),
                   mean_share=g["share"].mean(), n=0, rho=np.nan, p=np.nan, rho_diff=np.nan, p_diff=np.nan)
        if t in terms_avail:
            s = g.set_index("period")["share"]
            x = tr.loc[t]
            common = sorted(s.index.intersection(x.index))
            rec["n"] = len(common)
            if len(common) >= MIN_N[resolution]:
                sv, xv = s[common].values, x[common].values
                rec["rho"], rec["p"] = _rho(sv, xv)
                rec["rho_diff"], rec["p_diff"] = _rho(np.diff(sv), np.diff(xv))
        rows.append(rec)
    f = pd.DataFrame(rows)
    f["q_bh"] = np.nan
    f["q_bh_diff"] = np.nan
    for _, idx in f.groupby(["portal", "model"]).groups.items():
        f.loc[idx, "q_bh"] = bh_qvalues(f.loc[idx, "p"].values)
        f.loc[idx, "q_bh_diff"] = bh_qvalues(f.loc[idx, "p_diff"].values)
    # selaras kuat = signifikan pada level DAN pada selisih, dengan arah sama
    f["selaras_kuat"] = (f["q_bh"] < 0.05) & (f["q_bh_diff"] < 0.05) & (np.sign(f["rho"]) == np.sign(f["rho_diff"]))
    return f


def summarize_terms(fit):
    out = []
    for (p, m, res), g in fit.groupby(["portal", "model", "resolution"]):
        v = g.dropna(subset=["rho"])
        top3 = "; ".join(f"{r.term} (ρ={r.rho:.2f}, ρΔ={r.rho_diff:.2f})"
                         for r in v.sort_values("rho_diff", ascending=False).head(3).itertuples())
        out.append(dict(portal=p, model=m, resolution=res, n_terms=len(g), n_with_rho=len(v),
                        rho_mean=v["rho"].mean(), rho_diff_mean=v["rho_diff"].mean(),
                        n_sig_q05=int((v["q_bh"] < 0.05).sum()), n_sig_diff_q05=int((v["q_bh_diff"] < 0.05).sum()),
                        n_selaras_kuat=int(v["selaras_kuat"].sum()), n=int(g["n"].max()), top3=top3))
    return pd.DataFrame(out)


def rho_critical(n, alpha=0.05):
    """|rho| minimum agar p < alpha (dua sisi), pendekatan distribusi t."""
    from scipy.stats import t as _t
    tc = _t.ppf(1 - alpha / 2, n - 2)
    return float(tc / np.sqrt(n - 2 + tc ** 2))
