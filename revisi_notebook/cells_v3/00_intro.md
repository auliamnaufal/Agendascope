# UAS NLP — Topic Modelling Portal Berita Teknologi + Kesesuaian Agenda (revisi)

**Revisi setelah masukan dosen.** Perubahan dari versi 3:

| Masukan | Perubahan di notebook ini |
|---|---|
| Eksperimen 3 metode kurang; tambah ≥5 hybrid + tuning | 8 model: 3 baseline (LDA, NMF, BERTopic) + **5 hybrid** (CombinedTM, ZeroShotTM, ETM, LDA-BERT, BERTopic-KMeans), disusun sebagai **desain ablasi** titik penyuntikan embedding (§7). Setiap model di-*tuning* dengan **anggaran sama, 10 konfigurasi per portal** (grid di §1), dipilih dengan *topic quality* TQ = NPMI × diversity yang ditetapkan sebelum analisis Trends. |
| Validitas analisis agenda | Unit analisis = **istilah** (topik ber-istilah sama digabung); **ρΔ** pada selisih antarperiode untuk menyingkirkan korelasi semu akibat tren; resolusi **mingguan** (±47 titik) sebagai analisis utama, bulanan sebagai pembanding. |
| Bias evaluasi dan kata kunci | Kata kunci **bebas tumpang tindih** unigram/bigram (NPMI tidak menggelembung; `npmi_raw` tetap dilaporkan); **stopword domain** dan penggabungan frasa (`amerika serikat`, `dolar AS`). |
| Keandalan hasil eksperimen | Konfigurasi terbaik dilatih ulang dengan **3 seed** (mean ± sd) dan diberi kriteria gagal; **uji robustnes** urutan portal antarmodel (Kendall W); lembar **word intrusion** untuk validasi manusia. |
| Metrik | Ditambah **NPMI** (Bouma, 2009; Lau dkk., 2014) dan **TQ** (Dieng dkk., 2020) di samping u_mass dan diversity. |
| Line chart tanpa angka | Volume bulanan digambar per portal (*small multiples*) dengan angka di atas tiap titik. |
| Wordcloud kecil, portal tidak jelas | Wordcloud dipecah **satu gambar per portal**, resolusi besar, judul memuat nama portal + kata kunci. |
| Gambar blur | Semua gambar disimpan **300 dpi**. |
| Flowchart & istilah NLP | Gambar alur dengan Start/End dan tahap NLP baku (§0b), "penyeimbangan" diganti *stratified undersampling*. |
| Pseudocode membingungkan | Algoritma 1 ditulis ulang dalam format pseudocode baku (§0b). |
| Spearman tanpa rumus/alasan | Rumus, rujukan, dan alasan pemilihan di §10. |
| 30 keyword tanpa alasan | Dasar pemilihan + uji kualitas tiap istilah dan cakupan topik di §10. |

Alur: muat CSV 5 portal → *preprocessing* (cleaning, deduplikasi, filter panjang, jendela waktu, *stratified undersampling*, tokenisasi) → EDA → *feature extraction* (BoW, TF-IDF, embedding `BAAI/bge-m3`) → *topic modelling* + *hyperparameter tuning* → evaluasi → ekspor → kesesuaian agenda (Spearman ρ vs Google Trends).

Input Kaggle: dataset Kompas (`kompas.csv`), CNBC (`cnbc.csv`), Suara (`suara.csv`), Detik (`detik*.csv`), Liputan6 (`liputan6*.csv`), Google Trends (`trends.csv` dan `trends_weekly_aligned.csv`). **Accelerator: GPU T4** (embedding bge-m3 dan model neural). **Internet: on**. Perkiraan waktu run penuh ±1,5–2,5 jam.

> Catatan: karena jumlah topik sekarang hasil *tuning*, nomor topik dan label lama (`labeling_guide_sheet.csv`) **tidak berlaku lagi** — label perlu diisi ulang dari `labeling_sheet.csv` hasil run ini.
