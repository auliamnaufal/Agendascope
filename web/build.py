#!/usr/bin/env python3
"""Bangun web/index.html (satu berkas, offline) dari output notebook di results/.

Jalankan ulang setiap kali label final, kategori, atau trends.csv berubah:
    python3 web/build.py
"""
import csv
import datetime
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data_final"   # satu folder data final (label, trends, ρ, eval, topik)
WEB = ROOT / "web"
PORTALS = ["kompas", "cnbc", "detik", "liputan6", "suara"]
MODELS = ["nmf", "lda", "bertopic"]
CATEGORY_FILE = DATA / "topic_categories.csv"

# Taksonomi tetap untuk agregasi BI. Urutan = urutan tampilan.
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
# Kategori awal ditebak dari saran label panduan (urutan penting: yang paling spesifik dulu).
CATEGORY_RULES = [
    ("Campuran / perlu cek", r"campuran|cek manual|salah kumpul"),
    ("Non-teknologi / kontaminasi", r"\[|advertorial|twibbon|matematika|piala dunia"),
    ("AI & komputasi", r"^ai\b|ai generatif"),
    ("Bisnis, pasar & geopolitik", r"perang|musk|miliarder|kekayaan|politik|bisnis teknologi|nvidia|krisis"
                                   r"|pasar|konflik|ekonomi|konglomerat|valuasi|geopolitik"),
    ("Game & esports", r"game|esports|redeem|\bmpl\b"),
    ("Keamanan siber", r"siber|penipuan|data pribadi"),
    ("Telekomunikasi & infrastruktur", r"5g|operator|jaringan|data center|telkom|infrastruktur|transformasi digital"),
    ("Regulasi & kebijakan digital", r"regulasi|komdigi|registrasi sim|ojek online"),
    ("Aplikasi & platform", r"whatsapp|aplikasi|instagram|platform|kreator|e-commerce|medsos"),
    ("Gawai & smartphone", r"iphone|apple|samsung|galaxy|xiaomi|oppo|vivo|huawei|honor|\bhp\b|kamera"
                           r"|laptop|tablet|smartwatch|smart tv|\bram\b|wifi|gadget"),
    ("Sains & lingkungan", r"sains|bmkg|cuaca|bencana|kesehatan|fosil|medis|sejarah"),
]


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def num(s):
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None
    return None if v != v else v  # NaN -> None


def guess_category(label):
    low = label.lower()
    for cat, pat in CATEGORY_RULES:
        if re.search(pat, low):
            return cat
    return "Campuran / perlu cek"


def labels():
    """Hanya label final tim: labeling_sheet.label, lalu label_final_tim di panduan. Saran tidak dipakai."""
    out = {}
    guide = DATA / "labeling_guide_sheet.csv"
    if guide.exists():
        for r in read_csv(guide):
            final = (r.get("label_final_tim") or "").strip()
            if final:
                out[(r["portal"], r["model"], int(r["topic"]))] = final
    for r in read_csv(DATA / "labeling_sheet.csv"):
        final = (r.get("label") or "").strip()
        if final:
            out[(r["portal"], r["model"], int(r["topic"]))] = final
    return out


def categories(topic_rows):
    """Kategori dibaca dari topic_categories.csv (bisa diedit tim; ubah kolom sumber jadi 'tim').

    Bila berkas belum ada, dibuat sekali dari saran_label panduan dengan sumber 'otomatis'.
    """
    if not CATEGORY_FILE.exists():
        saran = {(r["portal"], r["model"], int(r["topic"])): r["saran_label"]
                 for r in read_csv(DATA / "labeling_guide_sheet.csv")}
        with open(CATEGORY_FILE, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["portal", "model", "topic", "saran_label", "kategori", "sumber"])
            for r in topic_rows:
                key = (r["portal"], r["model"], int(r["topic"]))
                w.writerow([*key, saran[key], guess_category(saran[key]), "otomatis"])
    cats, auto = {}, 0
    for r in read_csv(CATEGORY_FILE):
        if r["kategori"] not in CATEGORIES:
            raise SystemExit(f"{CATEGORY_FILE.name}: kategori tidak dikenal '{r['kategori']}' "
                             f"({r['portal']}/{r['model']}/{r['topic']}). Pilihan: {CATEGORIES}")
        cats[(r["portal"], r["model"], int(r["topic"]))] = r["kategori"]
        auto += r["sumber"] == "otomatis"
    return cats, auto


def trends():
    for path in (DATA / "trends.csv", ROOT / "data" / "trends.csv"):
        if path.exists():
            out = {}
            for r in read_csv(path):
                v = num(r["interest"])
                if v is not None:
                    out.setdefault(r["term"], {})[str(r["month"])[:7]] = v
            return out
    return None


def stopwords():
    words = {w.strip() for w in open(DATA / "stopwords_id.txt", encoding="utf-8") if w.strip()}
    return sorted(words | {w.replace("-", "") for w in words})  # sama dengan load_stopwords()


def build():
    topic_rows = read_csv(DATA / "topics.csv")
    labs = labels()
    cats, cats_auto = categories(topic_rows)
    titles = {(r["portal"], r["model"], int(r["topic"])): r["example_titles"].split(" || ")
              for r in read_csv(DATA / "labeling_sheet.csv")}
    mapping = {(r["portal"], r["model"], int(r["topic"])): r for r in read_csv(DATA / "topic_term_mapping_rho.csv")}

    funnel = [{k: (v if k == "portal" else int(v)) for k, v in r.items()} for r in read_csv(DATA / "funnel.csv")]
    n_bal = min(r["clean"] for r in funnel)

    topics = []
    for r in topic_rows:
        key = (r["portal"], r["model"], int(r["topic"]))
        mp = mapping[key]
        topics.append(dict(
            p=key[0], m=key[1], t=key[2],
            kw=[k.strip() for k in r["keywords"].split("|")],
            n=int(r["n_docs"]),
            label=labs.get(key, ""),
            cat=cats[key],
            titles=titles.get(key, []),
            term=mp["term"] or None, wscore=num(mp["wscore"]),
            matched=[m for m in mp["matched"].split("|") if m],
            rho=num(mp["rho"]), pv=num(mp["p"]), q=num(mp["q_bh"]), nm=int(mp["n_months"] or 0),
        ))

    share, months = {}, set()
    for r in read_csv(DATA / "topic_monthly_share.csv"):
        months.add(r["month"])
        share.setdefault(f'{r["portal"]}|{r["model"]}|{r["topic"]}', {})[r["month"]] = float(r["share"])
    months = sorted(months)
    share = {k: [v.get(m, 0.0) for m in months] for k, v in share.items()}

    outlier = {}
    for p in PORTALS:
        for m in MODELS:
            used = sum(t["n"] for t in topics if t["p"] == p and t["m"] == m)
            outlier[f"{p}|{m}"] = n_bal - used

    dates = [r["date"] for r in read_csv(DATA / "doc_topics.csv") if r["date"]]
    facts_path = ROOT / "paper" / "data" / "facts.json"
    facts = None
    if facts_path.exists():
        f = json.load(open(facts_path, encoding="utf-8"))
        facts = dict(median_chars=f.get("median_chars"), mean_tokens=f.get("mean_tokens"))

    data = dict(
        built=datetime.date.today().isoformat(),
        window=[min(dates), max(dates)],
        N=n_bal, portals=PORTALS, months=months, categories=CATEGORIES, cats_auto=cats_auto,
        topics=topics, share=share, outlier=outlier,
        eval=[dict(p=r["portal"], m=r["model"], umass=num(r["umass_mean"]), div=num(r["diversity"]),
                   out=num(r["outlier_pct"])) for r in read_csv(DATA / "model_eval.csv")],
        summary=[dict(p=r["portal"], m=r["model"], mean=num(r["rho_mean"]), median=num(r["rho_median"]),
                      n=int(r["n_with_rho"]), sig=int(r["n_sig_q05"])) for r in read_csv(DATA / "agenda_fit_summary.csv")],
        funnel=funnel, stop=stopwords(), trends=trends(), facts=facts,
    )
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = (WEB / "template.html").read_text(encoding="utf-8")
    marker = "/*__DATA__*/null"
    if marker not in html:
        raise SystemExit("template.html: penanda data tidak ditemukan")
    (WEB / "index.html").write_text(html.replace(marker, payload), encoding="utf-8")

    n_final = sum(bool(t["label"]) for t in topics)
    print(f"index.html: {len(topics)} topik · label final {n_final}/{len(topics)} · "
          f"kategori otomatis {cats_auto}/{len(topics)} · trends {'ADA' if data['trends'] else 'belum ada'}")


if __name__ == "__main__":
    build()
