# ---- modul uas/agenda_term.py (revisi) ----
"""Kesesuaian agenda dengan ISTILAH sebagai unit analisis.

Perbaikan atas versi per-topik:
1. Unit analisis = istilah Trends. Porsi semua topik yang dipetakan ke istilah yang sama dijumlahkan,
   sehingga satu (portal, model, istilah) menghasilkan tepat satu rho (tidak ada rho ganda yang tidak independen).
2. Selain rho pada level deret, dihitung rho pada SELISIH antarperiode (first difference, rho_Δ).
   Dua deret yang sama-sama naik sepanjang tahun bisa ber-rho tinggi tanpa naik-turun yang sinkron;
   rho_Δ hanya mengukur apakah perubahan periode ke periode searah.
3. Dua resolusi: bulanan (n = 11) dan mingguan (n ≈ 47, resolusi asli Google Trends) -> daya uji lebih besar.
Perbaikan V4:
4. Hanya istilah yang LAYAK (minat Trends cukup besar dan tidak konstan) yang diuji dan masuk koreksi BH.
5. "Selaras kuat" mensyaratkan arah POSITIF (rho > 0 dan rho_Δ > 0); signifikan negatif = "berlawanan arah".
6. Lag: 0 = analisis utama; -1 dan +1 periode = analisis sekunder. Koreksi BH atas semua lag sekaligus.
   lag +1 = porsi berita minggu b dibandingkan minat Trends minggu b+1 (berita mendahului pencarian);
   lag -1 = minat Trends mendahului berita.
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


def term_qc(trends_monthly, trends_main, min_months=6, thr=0.5):
    """Uji kelayakan istilah: minat >= thr di >= min_months bulan dan deret tidak konstan. Juga rho terhadap waktu."""
    g = trends_monthly.groupby("term")["interest"]
    qc = pd.DataFrame({"mean": g.mean(), "max": g.max(), "bulan_>=0.5": g.apply(lambda s: int((s >= thr).sum())),
                       "cv": g.std() / g.mean().replace(0, np.nan)})
    qc["layak_korelasi"] = (qc["bulan_>=0.5"] >= min_months) & (g.nunique() > 1)
    tw = trends_main.sort_values("period").groupby("term")["interest"].apply(
        lambda s: _rho(np.arange(len(s)), s.values)[0])
    qc["rho_waktu"] = tw.reindex(qc.index)
    return qc


def _shift_pair(sv, xv, lag):
    """Pasangkan s[b] dengan x[b + lag]."""
    if lag > 0:
        return sv[:-lag], xv[lag:]
    if lag < 0:
        return sv[-lag:], xv[:lag]
    return sv, xv


def term_fit(shares, trends, resolution, topic_map, viable=None, lags=(0,)):
    """Satu baris per (portal, model, istilah, lag): rho level, rho_Δ (selisih), q-BH per (portal, model).

    viable: himpunan istilah layak; istilah lain tidak diuji (rho = NaN, status 'tidak layak').
    """
    tr = trends.set_index(["term", "period"])["interest"]
    terms_avail = set(tr.index.get_level_values(0))
    ntop = topic_map.dropna(subset=["term"]).groupby(["portal", "model", "term"])["topic"].apply(
        lambda s: "|".join(str(int(x)) for x in sorted(s)))
    rows = []
    for (p, m, t), g in shares.groupby(["portal", "model", "term"]):
        status = ("tidak ada di Trends" if t not in terms_avail else
                  "tidak layak" if viable is not None and t not in viable else "diuji")
        for lag in lags:
            rec = dict(portal=p, model=m, term=t, resolution=resolution, lag=lag, status=status,
                       topics=ntop.get((p, m, t), ""), mean_share=g["share"].mean(), n=0,
                       rho=np.nan, p=np.nan, rho_diff=np.nan, p_diff=np.nan)
            if status == "diuji":
                s = g.set_index("period")["share"]
                x = tr.loc[t]
                common = sorted(s.index.intersection(x.index))
                sv, xv = _shift_pair(s[common].values, x[common].values, lag)
                rec["n"] = len(sv)
                if len(sv) >= MIN_N[resolution]:
                    rec["rho"], rec["p"] = _rho(sv, xv)
                    rec["rho_diff"], rec["p_diff"] = _rho(np.diff(sv), np.diff(xv))
            rows.append(rec)
    f = pd.DataFrame(rows)
    f["q_bh"] = np.nan
    f["q_bh_diff"] = np.nan
    for _, idx in f.groupby(["portal", "model"]).groups.items():      # semua istilah x semua lag sekaligus
        f.loc[idx, "q_bh"] = bh_qvalues(f.loc[idx, "p"].values)
        f.loc[idx, "q_bh_diff"] = bh_qvalues(f.loc[idx, "p_diff"].values)
    sig = (f["q_bh"] < 0.05) & (f["q_bh_diff"] < 0.05)
    f["selaras_kuat"] = sig & (f["rho"] > 0) & (f["rho_diff"] > 0)
    f["berlawanan"] = sig & (f["rho"] < 0) & (f["rho_diff"] < 0)
    f["arah"] = np.select([f["selaras_kuat"], f["berlawanan"], f["rho"].notna()],
                          ["selaras", "berlawanan", "tidak signifikan"], "tidak diuji")
    return f


def summarize_terms(fit):
    """Ringkasan per (portal, model, resolusi, lag) atas istilah yang diuji."""
    out = []
    for (p, m, res, lag), g in fit.groupby(["portal", "model", "resolution", "lag"]):
        v = g.dropna(subset=["rho"])
        top3 = "; ".join(f"{r.term} (ρ={r.rho:.2f}, ρΔ={r.rho_diff:.2f})"
                         for r in v.sort_values("rho_diff", ascending=False).head(3).itertuples())
        out.append(dict(portal=p, model=m, resolution=res, lag=lag, n_terms=len(g),
                        n_tidak_layak=int((g["status"] == "tidak layak").sum()), n_with_rho=len(v),
                        rho_mean=v["rho"].mean(), rho_diff_mean=v["rho_diff"].mean(),
                        n_sig_q05=int((v["q_bh"] < 0.05).sum()), n_sig_diff_q05=int((v["q_bh_diff"] < 0.05).sum()),
                        n_selaras_kuat=int(v["selaras_kuat"].sum()), n_berlawanan=int(v["berlawanan"].sum()),
                        n=int(g["n"].max()), top3=top3))
    return pd.DataFrame(out)


def kendall_w(ranks):
    """Kendall W untuk tabel peringkat (baris = objek, kolom = penilai/model)."""
    m, n = ranks.shape[1], ranks.shape[0]
    R = ranks.sum(axis=1)
    return float(12 * ((R - R.mean()) ** 2).sum() / (m ** 2 * (n ** 3 - n)))


def common_term_ranks(fit, models):
    """Rata-rata rho_Δ per portal x model, hanya atas istilah yang diuji di SEMUA model pada portal itu."""
    v = fit.dropna(subset=["rho_diff"])
    v = v[v["model"].isin(models)]
    rows, common = [], {}
    for p, g in v.groupby("portal"):
        sets = [set(g.loc[g["model"] == m, "term"]) for m in models]
        ct = set.intersection(*sets) if all(sets) else set()
        common[p] = sorted(ct)
        for m in models:
            gm = g[(g["model"] == m) & g["term"].isin(ct)]
            rows.append(dict(portal=p, model=m, rho_diff_mean=gm["rho_diff"].mean() if len(gm) else np.nan))
    return pd.DataFrame(rows).pivot(index="portal", columns="model", values="rho_diff_mean"), common


def rho_critical(n, alpha=0.05):
    """|rho| minimum agar p < alpha (dua sisi), pendekatan distribusi t."""
    from scipy.stats import t as _t
    tc = _t.ppf(1 - alpha / 2, n - 2)
    return float(tc / np.sqrt(n - 2 + tc ** 2))
