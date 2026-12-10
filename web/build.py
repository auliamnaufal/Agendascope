#!/usr/bin/env python3
"""Bangun web/index.html (satu berkas) dari data_final/ (keluaran notebook V4 + label tim).

Jalankan ulang setiap kali label, kategori, atau data Trends berubah:
    python3 web/build.py

Hanya memakai pustaka standar Python 3 (aman dijalankan di GitHub Actions).
"""
import csv
import datetime
import json
import math
import pathlib
import re
import statistics
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data_final"
WEB = ROOT / "web"
PORTALS = ["kompas", "cnbc", "detik", "liputan6", "suara"]
# (kode, nama tampilan, keluarga) menurut taksonomi materi kuliah; urutan = urutan tombol di dasbor
MODELS = [
    ("lsa", "LSA", "algebraic"), ("nmf", "NMF", "algebraic"),
    ("plsa", "PLSA", "probabilistic"), ("lda", "LDA", "probabilistic"),
    ("bertopic", "BERTopic", "neural"),
    ("combinedtm", "CombinedTM", "hybrid"), ("bertopic_kmeans", "BERTopic-KMeans", "hybrid"),
]
CATEGORY_FILE = DATA / "topic_categories.csv"

# Taksonomi tetap untuk agregasi. Urutan = urutan tampilan.
CATEGORIES = [
    "AI & komputasi",
    "Gawai & smartphone",
    "Aplikasi & platform",
    "Telekomunikasi & infrastruktur",
    "Regulasi & kebijakan digital",
    "Keamanan siber",
    "Bisnis, pasar & geopolitik",
    "Game & esports",
    "Sains & lingkungan",
    "Non-teknologi / kontaminasi",
    "Campuran / perlu cek",
]
# Kategori awal ditebak dari label tim (urutan penting: yang paling spesifik dulu). Hasil disimpan di
# topic_categories.csv dengan sumber "otomatis"; tim boleh mengedit kolom kategori lalu mengubah sumber jadi "tim".
CATEGORY_OVERRIDE = {
    "harga dan pasar smartphone": "Gawai & smartphone",
    "tablet, laptop, dan tren pasar pc": "Gawai & smartphone",
    "persaingan smartphone samsung dan apple": "Gawai & smartphone",
    "ekonomi digital dan transportasi online": "Aplikasi & platform",
    "tips laptop dan hp": "Gawai & smartphone",
    "layanan antiscam indosat": "Keamanan siber",
    "kasus pengadaan chromebook": "Bisnis, pasar & geopolitik",
    "aplikasi streaming dan hiburan digital": "Aplikasi & platform",
    "transformasi digital dan inovasi bisnis": "Telekomunikasi & infrastruktur",
    "fitur gmail dan privasi google": "Aplikasi & platform",
    "keamanan whatsapp dan data pribadi": "Aplikasi & platform",
}
CATEGORY_RULES = [
    ("Campuran / perlu cek", r"campuran"),
    ("Non-teknologi / kontaminasi", r"nonteknologi|rumus geometri|piala dunia|menonton pertandingan|sepak bola|ucapan"
                                    r"|twibbon|epstein|kesejahteraan|penerbangan dan kecelakaan|promo|redeem|hajar aswad"),
    ("Game & esports", r"game|esports|\bmpl\b|gta|konsol"),
    ("Bisnis, pasar & geopolitik", r"persaingan|nvidia|politik|konflik|militer|miliarder|kekayaan|krisis|skandal"
                                   r"|elon musk|saham|bisnis|kripto|tokoh|pasar smartphone|perkembangan teknologi china"),
    ("Sains & lingkungan", r"sains|cuaca|iklim|gempa|gerhana|fenomena|penelitian|penemuan|bumi|antariksa|astronomi"
                           r"|nasa|sungai|lingkungan|fosil|ilmiah|inovasi baterai"),
    ("Keamanan siber", r"siber|penipuan|antiscam|celah keamanan|privasi|data pribadi|identitas|jejak digital"),
    ("Gawai & smartphone", r"laptop|tablet|\bpc\b"),
    ("AI & komputasi", r"\bai\b|chatgpt|generatif"),
    ("Regulasi & kebijakan digital", r"regulasi|kebijakan|registrasi sim|pengawasan media sosial|perlindungan"),
    ("Telekomunikasi & infrastruktur", r"5g|jaringan|telekomunikasi|telkom|infrastruktur|operator|internet"
                                       r"|ekosistem digital|transformasi digital|pusat data|konektivitas|kuota"),
    ("Aplikasi & platform", r"whatsapp|aplikasi|gmail|google|instagram|platform|dompet|windows|layanan|transfer file|tips"),
    ("Gawai & smartphone", r"."),
]


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def num(s, nd=4):
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None
    if v != v:
        return None
    return round(v, nd)


def flag(s):
    return str(s).strip().lower() == "true"


def guess_category(label):
    low = label.lower().strip()
    if low in CATEGORY_OVERRIDE:
        return CATEGORY_OVERRIDE[low]
    for cat, pat in CATEGORY_RULES:
        if re.search(pat, low):
            return cat
    return "Campuran / perlu cek"


def tkey(r):
    return (r["portal"], r["model"], int(r["topic"]))


def rank_avg(a):
    """Peringkat rata-rata (1 = terkecil), seperti pandas rank(method='average')."""
    order = sorted(range(len(a)), key=lambda i: a[i])
    out = [0.0] * len(a)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and a[order[j + 1]] == a[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def spearman(a, b):
    if len(a) < 3 or len(set(a)) < 2 or len(set(b)) < 2:
        return None
    ra, rb = rank_avg(a), rank_avg(b)
    ma, mb = statistics.fmean(ra), statistics.fmean(rb)
    num_ = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num_ / den if den else None


def labels():
    """Label final tim + keyakinan pelabel (Certain/Likely) dan alasannya, dari labeling_sheet.csv."""
    out = {}
    for r in read_csv(DATA / "labeling_sheet.csv"):
        label = (r.get("label") or "").strip()
        note = (r.get("keterangan") or "").strip()
        conf, _, why = note.partition(" · ")
        out[tkey(r)] = dict(label=label, lc=conf.strip() or None, ln=why.strip(),
                            titles=[t.strip() for t in r["example_titles"].split(" || ") if t.strip()])
    return out


def categories(label_map):
    """Kategori dari topic_categories.csv (bisa diedit tim). Dibuat sekali dari label bila belum ada."""
    if not CATEGORY_FILE.exists():
        with open(CATEGORY_FILE, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["portal", "model", "topic", "label", "kategori", "sumber"])
            for key in sorted(label_map, key=lambda k: (PORTALS.index(k[0]), [m[0] for m in MODELS].index(k[1]), k[2])):
                w.writerow([*key, label_map[key]["label"], guess_category(label_map[key]["label"]), "otomatis"])
    cats, auto = {}, 0
    for r in read_csv(CATEGORY_FILE):
        if r["kategori"] not in CATEGORIES:
            raise SystemExit(f"{CATEGORY_FILE.name}: kategori tidak dikenal '{r['kategori']}' "
                             f"({r['portal']}/{r['model']}/{r['topic']}). Pilihan: {CATEGORIES}")
        cats[tkey(r)] = r["kategori"]
        auto += r["sumber"] == "otomatis"
    return cats, auto


def stopwords():
    words = {w.strip() for w in open(DATA / "stopwords_id.txt", encoding="utf-8") if w.strip()}
    return sorted(words | {w.replace("-", "") for w in words})


def kendall(fit_w):
    """Kendall W atas peringkat portal menurut rata-rata ρΔ pada istilah yang diuji di SEMUA model (seperti notebook)."""
    models = [m[0] for m in MODELS]
    by = defaultdict(lambda: defaultdict(dict))
    for r in fit_w:
        if r["rd"] is not None:
            by[r["p"]][r["m"]][r["t"]] = r["rd"]
    common, mean_rd = {}, {}
    for p in PORTALS:
        sets = [set(by[p][m]) for m in models]
        ct = set.intersection(*sets) if all(sets) else set()
        common[p] = sorted(ct)
        mean_rd[p] = {m: (statistics.fmean(by[p][m][t] for t in ct) if ct else None) for m in models}
    ports = [p for p in PORTALS if common[p]]
    ranks = {p: {} for p in ports}
    for m in models:
        col = rank_avg([-mean_rd[p][m] for p in ports])      # peringkat 1 = ρΔ tertinggi
        for p, rk in zip(ports, col):
            ranks[p][m] = rk
    n, m_ = len(ports), len(models)
    R = [sum(ranks[p].values()) for p in ports]
    Rm = statistics.fmean(R)
    W = 12 * sum((r - Rm) ** 2 for r in R) / (m_ ** 2 * (n ** 3 - n)) if n >= 3 else None
    return dict(W=None if W is None else round(W, 3), ranks=ranks, common=common)


def build():
    lab = labels()
    cats, cats_auto = categories(lab)
    mapping = {tkey(r): r for r in read_csv(DATA / "topic_term_mapping.csv")}
    topic_rows = read_csv(DATA / "topics.csv")

    funnel = [{k: (v if k == "portal" else int(v)) for k, v in r.items()} for r in read_csv(DATA / "funnel.csv")]
    n_bal = min(r["clean"] for r in funnel)

    # ---- dokumen: porsi bulanan per topik, outlier, rentang tanggal
    tot = defaultdict(int)           # (portal, model, bulan) -> semua dokumen
    cnt = defaultdict(int)           # (portal, model, topik, bulan) -> dokumen
    outlier, dates = defaultdict(int), []
    for r in read_csv(DATA / "doc_topics.csv"):
        mo = r["date"][:7]
        dates.append(r["date"])
        tot[(r["portal"], r["model"], mo)] += 1
        cnt[(r["portal"], r["model"], int(r["topic"]), mo)] += 1
        if int(r["topic"]) == -1:
            outlier[f'{r["portal"]}|{r["model"]}'] += 1
    months = sorted({k[2] for k in tot})
    share = {f"{p}|{m}|{t}": [round(cnt[(p, m, t, mo)] / tot[(p, m, mo)], 4) if tot[(p, m, mo)] else 0.0 for mo in months]
             for (p, m, t, _mo) in {(k[0], k[1], k[2], k[3]) for k in cnt} if t >= 0}

    topics = []
    for r in topic_rows:
        key = tkey(r)
        mp, lb = mapping[key], lab[key]
        topics.append(dict(
            p=key[0], m=key[1], t=key[2],
            kw=[k.strip() for k in r["keywords"].split("|")], n=int(r["n_docs"]),
            label=lb["label"], lc=lb["lc"], ln=lb["ln"], cat=cats[key], titles=lb["titles"],
            term=mp["term"] or None, ws=num(mp["wscore"]), matched=[x for x in mp["matched"].split("|") if x],
        ))

    # ---- Google Trends: bulanan + mingguan
    trm, trw, terms = defaultdict(dict), {}, []
    for r in read_csv(DATA / "trends.csv"):
        trm[r["term"]][r["month"][:7]] = num(r["interest"], 3)
    weekly = read_csv(DATA / "trends_weekly_aligned.csv")
    weeks = [r["date"] for r in weekly]
    for t in weekly[0]:
        if t != "date":
            terms.append(t)
            trw[t] = [num(r[t], 2) or 0.0 for r in weekly]
    trends_m = {t: [trm[t].get(mo, 0.0) for mo in months] for t in terms}

    # ---- uji kelayakan istilah (sama dengan notebook): minat >= 0,5 di >= 6 bulan dan deret tidak konstan
    mapped_topics = defaultdict(int)
    for t in topics:
        if t["term"]:
            mapped_topics[t["term"]] += 1
    fit_rows = read_csv(DATA / "term_rho.csv")
    tested = defaultdict(int)
    for r in fit_rows:
        if r["resolution"] == "mingguan" and r["lag"] == "0" and num(r["rho"]) is not None:
            tested[r["term"]] += 1
    qc = []
    for t in terms:
        v = [trm[t].get(mo, 0.0) for mo in months]
        qc.append(dict(term=t, mean=round(statistics.fmean(v), 2), max=round(max(v), 2),
                       mo05=sum(x >= 0.5 for x in v), viable=sum(x >= 0.5 for x in v) >= 6 and len(set(v)) > 1,
                       rt=None if spearman(list(range(len(weeks))), trw[t]) is None
                       else round(spearman(list(range(len(weeks))), trw[t]), 2),
                       nt=mapped_topics.get(t, 0), tested=tested.get(t, 0)))

    # ---- hasil korelasi (satu baris per portal x model x istilah)
    fit = {"mingguan": {}, "bulanan": {}}
    for r in fit_rows:                                   # lag 0 dulu, lalu lag ±1 (urutan berkas tidak dijamin)
        if int(r["lag"]) == 0:
            k = (r["portal"], r["model"], r["term"])
            fit[r["resolution"]][k] = dict(
                p=k[0], m=k[1], t=k[2], tp=[int(x) for x in r["topics"].split("|") if x], st=r["status"],
                n=int(r["n"] or 0), r=num(r["rho"]), pv=num(r["p"]), rd=num(r["rho_diff"]), pd=num(r["p_diff"]),
                q=num(r["q_bh"]), qd=num(r["q_bh_diff"]), sk=flag(r["selaras_kuat"]), bl=flag(r["berlawanan"]), lg={})
    for r in fit_rows:
        k = (r["portal"], r["model"], r["term"])
        if int(r["lag"]) != 0 and k in fit[r["resolution"]]:
            fit[r["resolution"]][k]["lg"][r["lag"]] = [num(r["rho"]), num(r["rho_diff"]), num(r["q_bh"]),
                                                       num(r["q_bh_diff"]), int(r["n"] or 0)]
    fit = {res: sorted(v.values(), key=lambda x: (PORTALS.index(x["p"]), x["m"], x["t"])) for res, v in fit.items()}

    # ---- porsi per istilah (garis berita di grafik Minat publik)
    ts = defaultdict(lambda: {"mingguan": {}, "bulanan": {}})
    for r in read_csv(DATA / "term_share.csv"):
        ts[f'{r["portal"]}|{r["model"]}|{r["term"]}'][r["resolution"]][r["period"]] = round(float(r["share"]), 4)
    tshare = {k: dict(w=[v["mingguan"].get(w, 0.0) for w in weeks], m=[v["bulanan"].get(mo, 0.0) for mo in months])
              for k, v in ts.items()}

    # ---- ringkasan agenda per portal x model x resolusi x lag
    summary = [dict(p=r["portal"], m=r["model"], res=r["resolution"], lag=int(r["lag"]), nt=int(r["n_terms"]),
                    nu=int(r["n_tidak_layak"]), nr=int(r["n_with_rho"]), rho=num(r["rho_mean"]),
                    rd=num(r["rho_diff_mean"]), sig=int(r["n_sig_q05"]), sigd=int(r["n_sig_diff_q05"]),
                    sk=int(r["n_selaras_kuat"]), bl=int(r["n_berlawanan"])) for r in read_csv(DATA / "agenda_fit_summary.csv")]
    kw = kendall(fit["mingguan"])

    # ---- kualitas model: konfigurasi terpilih, 3 seed, perplexity, konfigurasi ditolak
    ev = []
    for r in read_csv(DATA / "model_eval.csv"):
        ev.append(dict(p=r["portal"], m=r["model"], k=int(r["n_topics"]), npmi=num(r["npmi_mean"]), umass=num(r["umass_mean"]),
                       div=num(r["diversity"]), tq=num(r["tq"]), out=num(r["outlier_pct"], 2), mx=num(r["max_topic_share"]),
                       params=r["params"]))
    sg = defaultdict(list)
    for r in read_csv(DATA / "seed_eval.csv"):
        sg[(r["portal"], r["model"])].append(float(r["tq"]))
    seed = [dict(p=p, m=m, tq=round(statistics.fmean(v), 4), sd=round(statistics.stdev(v) if len(v) > 1 else 0.0, 4))
            for (p, m), v in sg.items()]
    verdict = []
    for p in PORTALS:
        rows = sorted((s for s in seed if s["p"] == p), key=lambda s: -s["tq"])
        a, b = rows[0], rows[1]
        gap, noise = a["tq"] - b["tq"], max(a["sd"], b["sd"])
        verdict.append(dict(p=p, best=a["m"], second=b["m"], gap=round(gap, 4), sd=round(noise, 4), ok=gap > noise))
    perplexity = [dict(p=r["portal"], m=r["model"], v=round(float(r["perplexity"]))) for r in read_csv(DATA / "perplexity.csv")]
    tuning = read_csv(DATA / "tuning_results.csv")
    rejected = [dict(p=r["portal"], m=r["model"], why=r["alasan_tolak"], params=r["params"]) for r in tuning if flag(r["ditolak"])]

    # ---- error analysis / linguistik (ringkas)
    off = defaultdict(float)
    for r in read_csv(DATA / "error_analysis.csv"):
        if r["kode"] == "E3":
            off[r["model"]] += float(r["nilai"])
    offdomain = {m[0]: round(100 * off[m[0]] / len(PORTALS), 2) for m in MODELS}
    ling = defaultdict(list)
    for r in read_csv(DATA / "linguistic_analysis.csv"):
        ling[r["kode"]].append(r)
    english = [float(r["nilai"]) for r in ling["L3"]]
    entity = [float(r["nilai"]) for r in ling["L4"] if r["item"].startswith("nama diri")]
    bigram = {r["model"]: round(float(r["nilai"]), 2) for r in ling["L7"]}
    register = {r["portal"]: r["keterangan"].split(", ")[:6] for r in ling["L5"]}
    poly = defaultdict(dict)
    for r in ling["L2"]:
        if r["item"] in ("air", "mega", "fire", "galaxy"):
            poly[r["item"]][r["portal"]] = r["keterangan"].split(", ")[:4]
    stats = {r["portal"]: dict(chars=int(r["median_chars"]), tokens=float(r["mean_tokens"]))
             for r in read_csv(DATA / "portal_stats.csv")}
    main = max((m[0] for m in MODELS), key=lambda m: statistics.fmean(e["tq"] for e in ev if e["m"] == m))

    data = dict(
        built=datetime.date.today().isoformat(), window=[min(dates), max(dates)], N=n_bal,
        portals=PORTALS, months=months, weeks=weeks, main=main,
        models=[dict(k=k, l=l, f=f) for k, l, f in MODELS],
        categories=CATEGORIES, cats_auto=cats_auto,
        topics=topics, share=share, outlier=dict(outlier),
        eval=ev, seed=seed, verdict=verdict, perplexity=perplexity, rejected=rejected, n_config=len(tuning),
        fit=fit, tshare=tshare, summary=summary, kendall=kw, qc=qc,
        trendsW=trw, trendsM=trends_m, terms=terms,
        funnel=funnel, stats=stats, stop=stopwords(), offdomain=offdomain,
        ling=dict(english=[min(english), max(english)], entity=[round(min(entity), 1), round(max(entity), 1)],
                  bigram=bigram, register=register, poly=poly),
    )
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = (WEB / "template.html").read_text(encoding="utf-8")
    marker = "/*__DATA__*/null"
    if marker not in html:
        raise SystemExit("template.html: penanda data tidak ditemukan")
    (WEB / "index.html").write_text(html.replace(marker, payload), encoding="utf-8")

    n_final = sum(bool(t["label"]) for t in topics)
    print(f"index.html: {len(topics)} topik · label tim {n_final}/{len(topics)} · "
          f"kategori otomatis {cats_auto}/{len(topics)} · model utama {main} · Kendall W {kw['W']} · "
          f"istilah layak {sum(q['viable'] for q in qc)}/{len(qc)}")


if __name__ == "__main__":
    build()
