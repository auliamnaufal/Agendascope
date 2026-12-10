# UAS NLP — Topic Modelling Portal Berita Teknologi + Kesesuaian Agenda

Notebook ini menjalankan rencana `RENCANA_UAS_6_SUMBER.md` untuk 5 portal: Kompas, CNBC Indonesia, detikInet,
Suara, dan Liputan6 (rubrik teknologi, 2026):

1. **Muat & validasi** CSV tiap portal (skema `date,link,title,text,source`).
2. **Pembersihan seragam** (boilerplate per portal + umum), buang duplikat (ID URL, judul ternormalisasi),
   filter teks < 600 karakter, jendela waktu = irisan rentang semua portal. Funnel dicatat.
3. **Penyeimbangan**: N = jumlah dokumen portal terkecil; subsampel berstrata per bulan, seed 42.
4. **Tokenisasi** tanpa stemming (stopword Indonesia NLTK + istilah berita/portal).
5. **EDA**: volume bulanan, funnel, panjang teks, kata teratas per portal (dengan insight otomatis).
6. **Modelling per portal** dengan k = 12 untuk semua: LDA (Count), NMF (TF-IDF, ngram 1–2, `min_df=5`,
   `max_df=0.5`), BERTopic (embedding `BAAI/bge-m3`, `max_seq_length=2048`, HDBSCAN `min_cluster_size=30`,
   dirapatkan ke tepat 12 topik di luar outlier, kosakata kata kunci sama dengan LDA/NMF).
7. **Evaluasi**: coherence `u_mass`, topic diversity, % outlier BERTopic + grafik dan wordcloud topik.
8. **Ekspor** tabel topik, topik per dokumen, lembar pelabelan.
9. **Kesesuaian agenda**: Spearman ρ antara porsi bulanan topik dan minat Google Trends (data dibekukan),
   divisualkan sebagai bar per portal, heatmap portal × istilah, dan grafik tren.

**Input Kaggle yang dibutuhkan:** dataset Kompas (`kompas.csv`), CNBC (`cnbc.csv`), Suara (`suara.csv`),
Detik (`detik*.csv`), Liputan6 (`liputan6*.csv`), Google Trends (`trends.csv`). Portal yang berkasnya tidak
ditemukan dilewati dan dicatat di tabel status.
**Accelerator:** GPU T4 (untuk embedding bge-m3). **Internet:** on (unduh model + paket).

Kode di bawah disusun dari modul `pipeline/uas/*.py` yang diuji dengan pytest di repositori kelompok.
