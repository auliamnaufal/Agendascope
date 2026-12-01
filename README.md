# Kesesuaian Agenda Lima Portal Berita Teknologi Indonesia dengan Google Trends

Perbandingan LDA, NMF, dan BERTopic pada 19.535 artikel teknologi dari Kompas, CNBC Indonesia, detikInet, Suara, dan Liputan6 (2026-01-01 → 2026-11-16), lalu pengukuran kedekatan agenda tiap portal dengan minat pencarian publik (Spearman ρ).

**Dasbor (GitHub Pages):** https://auliamnaufal.github.io/uas-nlp-agenda-teknologi/

Dasbor berupa satu berkas HTML tanpa CDN, tanpa server, dan tanpa pemasangan. Unduh `web/index.html`, lalu buka dengan peramban.

## Tim

| Nama | NIM |
|---|---|
| Permata Nabila Balqis | 164231109 |
| Erin Josephine Manik | 164241039 |
| Veronika Rizki Kinanthi Arta S | 164241059 |
| Fakhrina Maulidah | 164241064 |
| Muhammad Naufal Aulia | 164241069 |

Teknologi Sains Data, Fakultas Teknologi Maju dan Multidisiplin, Universitas Airlangga — UAS NLP, Semester 5, 2026.

## Isi repositori

| Jalur | Isi |
|---|---|
| `uas-topic-modelling.ipynb` | Seluruh pipeline: pembersihan, penyeimbangan, LDA/NMF/BERTopic, u_mass, pemetaan istilah, ρ, BH, ekspor data. Dijalankan di Kaggle (T4 ×2). |
| `web/` | Dasbor: `build.py` (penyusun), `template.html` (tampilan), `index.html` (hasil, satu berkas). |
| `data_final/` | Sumber angka untuk paper dan dasbor (16 berkas + `README.md`). |
| `google_trend/` | Bukti unduhan Trends: `trends.csv`, `trends_meta.json`, `trends_anchor_qc.csv`, `trends_raw/`. |
| `paper/` | Naskah (`sections/`), `build_docx.py`, `Final_Paper.docx`, `fig/`, `meta.json`, rencana revisi. |
| `data/` | **Tidak diunggah**: korpus mentah satu portal (ukuran dan hak cipta). |
| `results/` | **Tidak diunggah**: parquet korpus, embedding, keluaran mentah (114 MB). |

## Reproduksi

```bash
python3 web/build.py        # data_final/ -> web/index.html
python3 paper/build_docx.py # paper/sections/ -> paper/Final_Paper.docx
```

Keduanya hanya memakai pustaka standar Python 3. Untuk menghitung ulang model, buka `uas-topic-modelling.ipynb` di Kaggle dengan dataset korpus mentah (tidak disertakan) dan GPU aktif.

## Angka kunci

- 28.666 artikel mentah → 28.271 bersih → **19.535 dianalisis** (3.907 per portal).
- 15 model (3 model × 5 portal), k = 12, seed 42 → **180 topik**; 175/180 berlabel tim.
- u_mass: LDA −1,401 · NMF −1,258 · BERTopic −1,441; keragaman 0,790 / 0,910 / 0,888; outlier 0 / 0 / 21,9%.
- 94 topik terpetakan ke 1 dari 30 istilah Trends; **3** berkorelasi signifikan setelah koreksi BH.
- Rerata ρ per portal: detikInet +0,143 · Liputan6 +0,134 · Kompas +0,093 · CNBC +0,009 · Suara −0,053.

## Batasan

- ρ adalah **kecenderungan**, bukan bukti kausal. Dengan 11 titik bulanan, satu uji memerlukan |ρ| ≈ 0,62.
- Pemetaan topik → istilah memakai irisan token kata kunci; 73 dari 94 topik terpetakan lewat satu kata kunci. Urutan portal tidak stabil di bawah aturan pemetaan yang lebih ketat; hanya tema AI yang bertahan di kelima portal.
- u_mass hanya sebanding antarmodel dalam portal yang sama.

Teks berita tetap milik masing-masing portal. Repositori ini memuat turunan (label, topik, agregat), bukan korpus mentah.
