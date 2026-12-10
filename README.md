# Kesesuaian Agenda Lima Portal Berita Teknologi Indonesia dengan Google Trends

Perbandingan tujuh cara pemodelan topik (LSA, NMF, PLSA, LDA, BERTopic, CombinedTM, BERTopic-KMeans) pada 19.535 artikel teknologi dari Kompas, CNBC Indonesia, detikInet, Suara, dan Liputan6 (2026-01-01 → 2026-11-16), lalu pengukuran kedekatan agenda tiap portal dengan minat pencarian publik (Spearman ρ dan ρΔ, mingguan).

**Dasbor (GitHub Pages):** https://auliamnaufal.github.io/uas-nlp-agenda-teknologi/

Dasbor berupa satu berkas HTML tanpa CDN. Halaman "Coba artikel" memuat model NMF dari `web/demo_model/` (±9 MB, hanya saat halaman dibuka); bila `index.html` dibuka langsung dari disk, halaman itu memakai pencocokan kata kunci yang lebih kasar.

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
| `uas-topic-modelling-revisi.ipynb` | Pipeline V4: pembersihan, penyeimbangan, 7 model + tuning (10 konfigurasi per model per portal), 3 seed, perplexity, error analysis, analisis linguistik, kesesuaian agenda mingguan. Dijalankan di Kaggle. |
| `uas-topic-modelling.ipynb` | Notebook versi 3 (3 model, k = 12), disimpan sebagai arsip. |
| `web/` | Dasbor: `build.py` (penyusun), `template.html` (tampilan), `index.html` (hasil), `demo_model/` (NMF per portal untuk "Coba artikel"). |
| `data_final/` | Sumber angka dasbor (hasil notebook V4 + label tim) dan `README.md`. |
| `google_trend/` | Bukti unduhan Trends: `trends.csv`, `trends_weekly_aligned.csv`, `trends_meta.json`, `trends_anchor_qc.csv`, `trends_raw/`. |
| `paper/` | Naskah versi 3 (belum diperbarui ke V4). |
| `data/`, `results/` | **Tidak diunggah**: korpus mentah, embedding, keluaran mentah (ukuran dan hak cipta). |

## Reproduksi

```bash
python3 web/build.py        # data_final/ -> web/index.html
```

Hanya memakai pustaka standar Python 3. Untuk menghitung ulang model, buka `uas-topic-modelling-revisi.ipynb` di Kaggle dengan dataset korpus mentah (tidak disertakan) dan GPU aktif.

## Angka kunci (V4)

- 28.666 artikel mentah → 28.271 bersih → **19.535 dianalisis** (3.907 per portal).
- 7 model × 5 portal = 35 model akhir, **412 topik** (k = 6–20 hasil tuning; 350 konfigurasi dicoba, 5 ditolak). 412/412 topik berlabel tim.
- Kualitas (TQ = NPMI × diversity, rata-rata 3 seed): NMF 0,317 · BERTopic 0,287 · CombinedTM 0,255 · BERTopic-KMeans 0,250 · LSA 0,181 · LDA 0,180 · PLSA 0,174. NMF = model utama.
- 21 dari 30 istilah Trends layak diuji; 14 punya topik terpetakan. Mingguan (47 pekan), lag 0: 175 uji, 24 lolos pada ρ, 3 pada ρΔ, **0 selaras kuat**, 2 berlawanan arah.
- Urutan portal tidak stabil antarmodel (Kendall W = 0,37).

## Batasan

- ρ adalah **kecenderungan**, bukan bukti kausal. Pekan pertama dan terakhir tidak penuh; Google Trends mengukur minat pencarian, bukan kepentingan isu.
- Pemetaan topik → istilah memakai irisan token kata kunci dan belum diperiksa manusia; kelompok tema di dasbor (`data_final/topic_categories.csv`) masih otomatis.
- Stabilitas 3 seed hanya diuji untuk TQ. Perplexity CombinedTM tidak valid (embedding dokumen utuh ikut masuk saat penilaian).
- Lembar penilaian manusia (`data_final/manual_checks/`) belum diisi.

Teks berita tetap milik masing-masing portal. Repositori ini memuat turunan (label, topik, agregat), bukan korpus mentah.
