# Rancangan Notebook: Topic Modelling Berita Teknologi 5 Portal Indonesia dan Kesesuaiannya dengan Agenda Publik (Google Trends)

Dokumen ini menjelaskan rancangan `uas-topic-modelling-revisi.ipynb` dari awal sampai akhir, meliputi:
- apa yang ingin dijawab,
- metode di tiap tahap,
- alasan memilih metode itu,
- keluaran yang dihasilkan.

Rancangan ini **disusun berdasarkan feedback dosen**. Setiap keputusan metode di bawah ditautkan ke poin feedback yang dijawabnya (tabel di Bagian 0).

Isi dokumen mengikuti notebook versi sekarang: **8 model** (3 baseline + 5 hybrid). Susunan ini sengaja dipilih karena memenuhi feedback "tambahkan metode terutama hybrid (min:5)" dalam **kedua tafsiran**, yaitu minimal 5 metode total **dan** minimal 5 metode hybrid.

---

## 0. Peta feedback dosen → rancangan

| # | Feedback dosen | Jawaban dalam rancangan | Lokasi di notebook / dokumen ini |
|---|---|---|---|
| F1 | Judul tidak sesuai latar belakang; urgensi lemah | Rumusan masalah dan 3 RQ dibangun dari teori agenda-setting. Judul paper perlu memuat kedua sisi: *topic modelling* berita **dan** kesesuaian dengan agenda publik (Google Trends) | Bagian 1 (latar belakang + RQ); judul disesuaikan di paper |
| F2 | Justifikasi metode harus dengan rujukan pembanding | Setiap model diberi alasan dan rujukan primer. Hybrid dibandingkan langsung dengan baseline-nya (CombinedTM vs LDA, LDA-BERT vs BERTopic) | Bagian 7.1–7.2, daftar rujukan |
| F3 | Alasan memilih 5 sumber berita | Kriteria pemilihan portal dijelaskan | Bagian 1 ("Alasan 5 portal") |
| F4 | Flowchart wajib Start/End dengan istilah NLP; "penyeimbang" itu proses apa | Flowchart baru dengan Start/End dan istilah baku (*preprocessing*, *feature extraction*, *topic modelling*, *hyperparameter tuning*). "Penyeimbang" diganti **stratified undersampling** dan dijelaskan | Sel Metode (`gambar1_alur_penelitian_revisi.png`); Bagian 2 dan 4.3 |
| F5 | Alasan 30 keyword | Batas 5 istilah per permintaan Trends + jangkar → 8 permintaan; 8 kategori rubrik; QC istilah dengan data | Bagian 9.1 |
| F6 | Pseudocode yang benar | Algoritma 1 ditulis ulang dalam format pseudocode baku (Input/Output, prosedur bernomor) | Sel Metode (Algoritma 1) |
| F7 | Rumus Spearman + rujukan + alasan | Rumus ρ, 5 alasan memilih Spearman, rujukan Spearman (1904), McCombs & Shaw (1972), BH (1995) | Bagian 9.4 |
| F8 | Angka di atas line chart EDA (jika tidak ruwet) | Volume bulanan dipecah per portal (*small multiples*) supaya angka di setiap titik tetap terbaca | Bagian 5 (EDA-1) |
| F9 | **Eksperimen 3 metode sangat kurang; tambah metode terutama hybrid (min:5) dan hyperparameter tuning** | **3 baseline + 5 hybrid = 8 model** dalam desain ablasi titik penyuntikan embedding. Semuanya di-*tuning* dengan *grid search* berbiaya sama (10 konfigurasi per portal), dipilih memakai TQ = NPMI × diversity, lalu diuji ulang dengan 3 seed | Bagian 7 (inti eksperimen) |
| F10 | Wordcloud dipisah per portal dan dijelaskan; semua gambar dan tabel dijelaskan | Satu gambar wordcloud per portal (3 topik teratas). Setiap gambar dan tabel diikuti paragraf penjelasan | Bagian 8.2; sel markdown setelah setiap grafik |
| F11 | Gambar tidak boleh blur | Semua gambar disimpan **300 dpi** | Seluruh sel visualisasi |
| F12 | Diskusi tanpa subbab | Ditangani di paper: bab Diskusi ditulis sebagai paragraf mengalir. Notebook menyediakan bahannya (Bagian 8 dan 9) | Paper |
| F13 | Tambahkan teori media massa | Agenda-setting, gatekeeping, dan nilai berita menjadi dasar RQ3 dan dasar menafsirkan perbedaan antarportal | Bagian 1, 9.5 |

**Prioritas:** F9 adalah perubahan terbesar dan menentukan bentuk notebook, jadi Bagian 7 dirancang paling rinci. Poin lain (F4–F8, F10–F11) adalah perbaikan penyajian yang sudah diterapkan di notebook.

---

## 1. Latar belakang singkat dan pertanyaan penelitian

**Teori dasar.** Teori *agenda-setting* (McCombs & Shaw, 1972) menyatakan bahwa media massa tidak menentukan *apa yang dipikirkan* publik, tetapi *apa yang dipikirkan tentang* sesuatu. Isu yang sering diberitakan cenderung dianggap penting oleh publik.

Dua konsep pendukung menjelaskan kenapa tiap portal bisa berbeda:
- **gatekeeping** (Shoemaker & Vos, 2009): redaksi menyaring peristiwa yang layak diberitakan;
- **nilai berita** (Galtung & Ruge, 1965).

Di sisi publik, volume pencarian Google Trends sudah dipakai sebagai ukuran perhatian publik terhadap suatu isu (Ripberger, 2011).

**Masalah.** Berita teknologi Indonesia terbit ribuan artikel per bulan, sehingga topiknya tidak bisa dibaca manual satu per satu. Karena itu dibutuhkan *topic modelling* untuk merangkum agenda media secara otomatis. Lalu, agar hasilnya dapat dibandingkan dengan agenda publik, topik itu perlu diubah menjadi deret waktu bulanan.

**Pertanyaan penelitian (RQ):**

| Kode | Pertanyaan | Dijawab di bagian notebook |
|---|---|---|
| RQ1 | Topik teknologi apa yang mendominasi pemberitaan di tiap portal (Kompas, CNBC, Suara, Detik, Liputan6)? | 7–9 (modelling, kata kunci, wordcloud) |
| RQ2 | Model mana yang menghasilkan topik paling koheren dan beragam, dan apakah model hybrid (leksikal + semantik) lebih baik daripada baseline? | 7c–8 (tuning dan evaluasi) |
| RQ3 | Sejauh mana porsi topik bulanan media sejalan dengan minat publik di Google Trends, dan apakah kesesuaiannya berbeda antarportal? | 10–11 (Spearman ρ) |

**Lingkup data:** 5 portal berita teknologi, periode 1 Januari sampai 30 November 2026. Setelah penyeimbangan, setiap portal berisi 3.907 dokumen.

**Alasan 5 portal (F3).** Usulan kriteria berikut **wajib disesuaikan dengan alasan kelompok yang sebenarnya**:
1. Kelimanya portal daring nasional berjangkauan luas yang memiliki **rubrik teknologi khusus**: Kompas Tekno, CNBC Indonesia Tech, Suara Tekno, detikInet, dan Liputan6 Tekno.
2. Karakter redaksinya beragam: media arus utama (Kompas), media ekonomi/bisnis (CNBC), dan portal berita umum bervolume tinggi (Detik, Liputan6, Suara). Keragaman ini memungkinkan perbandingan *gatekeeping* antarredaksi.
3. Arsip artikelnya dapat dikumpulkan lengkap untuk seluruh periode Januari sampai November 2026, sehingga deret bulanannya utuh.
4. Lima portal cukup untuk membandingkan agenda antarmedia, tetapi masih memungkinkan setiap portal dimodelkan dan di-*tuning* terpisah dengan 8 model dalam batas komputasi Kaggle (GPU T4).

Bila tersedia, tambahkan data jangkauan pembaca (misalnya peringkat Similarweb atau laporan Reuters Digital News Report Indonesia) sebagai rujukan pendukung kriteria 1.

---

## 2. Alur besar

```
Start
 → Muat CSV 5 portal
 → Pembersihan teks (boilerplate, duplikat, panjang, jendela waktu)
 → Stratified undersampling (N sama per portal, proporsional per bulan)
 → Tokenisasi + stopword (tanpa stemming)
 → EDA
 → Ekstraksi fitur: BoW, TF-IDF, embedding dokumen (bge-m3)
 → Hyperparameter tuning 8 model × 5 portal, pilih konfigurasi terbaik menurut TQ
 → Evaluasi (NPMI, u_mass, diversity, TQ) + wordcloud per portal
 → Ekspor topik dan topik per dokumen
 → Porsi topik bulanan ↔ Google Trends (Spearman ρ + koreksi BH)
End
```

Flowchart lengkap dengan simbol Start/End ada di sel **Metode** (`gambar1_alur_penelitian_revisi.png`). Pseudocode-nya ada di **Algoritma 1**.

---

## 3. Persiapan (Bagian 0–1 notebook)

| Komponen | Isi | Alasan |
|---|---|---|
| Instalasi paket | `bertopic`, `umap-learn`, `sentence-transformers`, `wordcloud` (hanya bila belum ada) | Kaggle tidak menyediakan semuanya secara bawaan |
| Konfigurasi | `SEED = 42`, `TOP_N = 10` kata kunci per topik, `MIN_CHARS = 600`, jendela 2026-01-01 sampai 2026-11-30, grid tuning | Semua konstanta **dibekukan sebelum modelling** agar hasil bisa direproduksi dan tidak "disetel" setelah melihat hasil |
| Modul pipeline | Fungsi loading, cleaning, corpus, balance, tokens, model, evaluasi, export, agenda, visualisasi | Satu fungsi per langkah membuat alur mudah diuji dan dijelaskan |
| Stopword (820 kata) | NLTK *indonesian* + nama portal + frasa khas berita ("baca juga", "simak") + nama hari/bulan + kata fungsi bahasa Inggris | Stopword umum saja tidak cukup untuk teks berita. Tanpa daftar tambahan, topik akan dipenuhi kata seperti "kompas", "jakarta", atau "senin" |
| Sakelar `SMOKE` | Uji cepat dengan data kecil | Memastikan seluruh notebook berjalan sebelum run penuh di GPU |

---

## 4. Penyiapan data (Bagian 2–5)

### 4.1 Muat dan validasi data
- **Metode:** membaca CSV setiap portal dengan skema `date, link, title, text, source`. Portal yang berkasnya tidak ditemukan dicatat di tabel status.
- **Alasan:** pengecekan skema di awal mencegah kesalahan diam-diam, misalnya kolom tanggal yang salah format.

### 4.2 Pembersihan teks (funnel)

Urutan langkah:

| Langkah | Metode | Alasan |
|---|---|---|
| 1. Hapus boilerplate | Regex khusus per portal (awal teks, baris utuh, akhir teks), misalnya "KOMPAS.com –" dan "Baca juga:" | Boilerplate muncul di hampir semua artikel satu portal. Kalau dibiarkan, ia membentuk topik palsu dan merusak perbandingan antarportal |
| 2. Duplikat ID | URL kanonik (tanpa skema, query, `www.`, `/` akhir) | Artikel yang sama sering tersimpan dengan URL sedikit berbeda |
| 3. Duplikat judul | Judul yang dinormalisasi | Artikel yang dimuat ulang atau diperbarui akan menggelembungkan porsi topik |
| 4. Filter panjang | Buang teks < 600 karakter | Teks pendek (galeri foto, video, teaser) tidak punya cukup kata untuk ditentukan topiknya |
| 5. Jendela waktu | Ambil irisan periode semua portal | Semua portal harus diamati pada bulan yang sama agar deret waktunya sebanding |

**Keluaran:** tabel funnel (jumlah artikel yang tersisa di setiap langkah) dan daftar artikel yang dibuang beserta alasannya.

### 4.3 Penyeimbangan: *stratified undersampling*

Ini proses **"penyeimbang"** yang ditanyakan dosen.

- **Metode:**
  - Setiap portal dipangkas menjadi **N = jumlah dokumen bersih portal terkecil**, yaitu 3.907.
  - Jatah setiap bulan sebanding dengan volume asli bulan itu, dihitung dengan metode *largest remainder*. Setiap bulan mendapat minimal 1 dokumen.
  - Sampel diambil acak dengan seed 42.
- **Alasan:**
  1. Portal besar tidak boleh mendominasi perbandingan. Setiap portal memiliki bobot yang sama.
  2. Pola bulanan asli setiap portal tetap terjaga, sehingga porsi topik bulanan yang nanti dikorelasikan dengan Trends tidak terdistorsi.
  3. Undersampling dipilih, bukan oversampling, karena menduplikasi artikel akan menggelembungkan topik tertentu secara buatan.

### 4.4 Tokenisasi
- **Metode:**
  - Huruf kecil dan pola token alfanumerik; kata bertanda hubung digabung.
  - Buang token yang hanya berisi angka dan buang stopword.
  - **Tanpa stemming.**
- **Stopword domain dan penggabungan frasa:**
  - Pemeriksaan kata kunci uji awal menemukan token yang tidak membawa topik:
    - satuan spesifikasi (`mp`, `gb`, `mah`, …),
    - mata uang (`rp`, `usd`),
    - akhiran tingkatan produk (`pro`, `max`, `ultra`, …),
    - `as` dari "Amerika Serikat" / "dolar AS".
  - Token-token ini dibuang.
  - Frasa `amerika serikat` dan `dolar as` digabung dulu menjadi satu token (`amerikaserikat`, `dolaras`), supaya maknanya tidak hilang.
- **Alasan tanpa stemming:**
  - Stemmer bahasa Indonesia (misalnya Sastrawi) sering memotong istilah teknologi dan nama merek secara keliru.
  - Studi pada topic model menunjukkan stemming tidak memperbaiki koherensi dan dapat menurunkan keterbacaan kata kunci (Schofield & Mimno, 2016).
  - Kata kunci topik juga harus bisa dicocokkan langsung dengan istilah Google Trends, misalnya "pinjol" dan "mobil listrik".

---

## 5. EDA (Bagian 6)

Setiap grafik diberi angka dan paragraf penjelasan.

| Grafik | Isi | Yang ingin diketahui |
|---|---|---|
| EDA-1 Volume bulanan | Satu panel kecil per portal, dengan angka di setiap titik | Apakah ada bulan yang kosong atau melonjak, sehingga dapat memengaruhi porsi topik? |
| EDA-2 Funnel | Jumlah dokumen per tahap pembersihan | Berapa banyak data yang hilang dan karena apa |
| EDA-3 Panjang teks | Boxplot per portal, dengan median | Apakah gaya penulisan antarportal (pendek vs panjang) berbeda? |
| EDA-4 Kata teratas | 12 kata dengan persentase dokumen terbanyak per portal | Gambaran awal agenda tiap portal sebelum modelling |

---

## 6. Ekstraksi fitur (Bagian 7a)

Setiap portal dimodelkan **terpisah**, karena tujuan penelitian adalah membandingkan agenda antarportal.

| Representasi | Metode | Dipakai oleh | Alasan |
|---|---|---|---|
| **BoW** (hitungan kata) | `CountVectorizer`, unigram + bigram, `min_df = 5`, `max_df = 0.5` | LDA, CombinedTM, ETM, LDA-BERT | LDA mengasumsikan data berupa hitungan kata. Bigram menangkap frasa seperti "mobil listrik" dan "data pribadi". `min_df` membuang kata langka, `max_df` membuang kata yang terlalu umum |
| **TF-IDF** | Kosakata yang sama dengan BoW | NMF | NMF bekerja lebih baik pada bobot yang menurunkan kata umum |
| **BoW neural** | 3.000 kata/bigram dengan frekuensi dokumen tertinggi | Model neural (VAE) | Kosakata besar membuat model neural lambat dan tidak stabil pada ~3.900 dokumen |
| **Embedding dokumen** | `BAAI/bge-m3` (1.024 dimensi, maksimal 2.048 token) | BERTopic, CombinedTM, ZeroShotTM, LDA-BERT, BERTopic-KMeans | Multibahasa (termasuk bahasa Indonesia) dan mampu membaca teks panjang, sehingga artikel berita tidak terpotong. Hasilnya di-cache agar tidak dihitung ulang |

---

## 7. Topic modelling dan hyperparameter tuning (Bagian 7b–7c)

### 7.1 Kenapa beberapa model, dan kenapa hybrid

Dua keluarga baseline punya kelemahan yang saling berlawanan:

| | LDA / NMF (leksikal) | BERTopic (semantik) |
|---|---|---|
| Kekuatan | Kata kunci jelas; satu dokumen bisa memuat beberapa topik | Memahami makna dan sinonim |
| Kelemahan | Tidak memahami sinonim maupun konteks | Satu dokumen hanya masuk satu cluster; ada dokumen *outlier*; jumlah topik sulit dikendalikan |

**Model hybrid** menggabungkan keduanya. Pertanyaan eksperimennya adalah: *di titik mana embedding sebaiknya disuntikkan ke topic model, dan apakah penyuntikan itu meningkatkan kualitas topik?*

### 7.2 Daftar model

| # | Model | Keluarga | Cara kerja | Alasan dipilih |
|---|---|---|---|---|
| 1 | **LDA** (Blei, Ng & Jordan, 2003) | Baseline, generatif, BoW | Dokumen adalah campuran topik; topik adalah distribusi kata. Dilatih dengan *variational Bayes* (sklearn) | Standar emas topic modelling dan acuan perbandingan semua model |
| 2 | **NMF** (Lee & Seung, 1999) | Baseline, faktorisasi, TF-IDF | Matriks dokumen-kata difaktorkan menjadi W (dokumen-topik) × H (topik-kata) | Deterministik dan cepat; di teks pendek atau menengah sering lebih koheren daripada LDA |
| 3 | **BERTopic** (Grootendorst, 2022) | Baseline, clustering, embedding | Embedding → UMAP (reduksi dimensi) → HDBSCAN (clustering) → c-TF-IDF (kata kunci per cluster) | Wakil pendekatan berbasis embedding yang paling banyak dipakai |
| 4 | **CombinedTM** (Bianchi, Terragni & Hovy, 2021) | Hybrid, generatif | Encoder VAE (ProdLDA; Srivastava & Sutton, 2017) menerima **BoW + embedding**, lalu decoder merekonstruksi BoW | Hybrid paling mapan; langsung menguji "LDA + makna" |
| 5 | **ZeroShotTM** (Bianchi dkk., 2021, EACL) | Hybrid, generatif | Seperti CombinedTM, tetapi inputnya **embedding saja** | Ablasi CombinedTM: seberapa besar peran input BoW? |
| 6 | **ETM** (Dieng, Ruiz & Blei, 2020) | Hybrid, generatif | Distribusi topik-kata dibentuk dari **embedding kata** × vektor topik | Menyuntikkan makna di sisi kata, bukan di sisi dokumen. *Di-tuning dalam dua varian: standar (sesuai makalah) dan modifikasi (skala yang dipelajari + bias frekuensi latar, agar tidak kolaps). Varian yang terpilih dilaporkan terbuka* |
| 7 | **LDA-BERT** | Hybrid, clustering | [γ · θ_LDA ; embedding] → autoencoder 32 dimensi → K-Means → c-TF-IDF | Kebalikan CombinedTM: informasi LDA dimasukkan ke dalam clustering embedding. *Rujukan perlu dicek ulang* |
| 8 | **BERTopic-KMeans** | Hybrid/varian, clustering | BERTopic dengan K-Means menggantikan HDBSCAN | Semua dokumen mendapat topik (tanpa *outlier*), dan jumlah topik dapat disamakan dengan model lain. Ini penting karena porsi bulanan dihitung dari seluruh dokumen |

Model neural (4–6) ditulis langsung di PyTorch dengan prior Laplace-Dirichlet, BatchNorm, dan 80 epoch.

### 7.3 Hyperparameter tuning

- **Metode:** *grid search* untuk setiap portal × model × konfigurasi.

| Model | Grid | Jumlah konfigurasi |
|---|---|---|
| LDA | k ∈ {8, 10, 12, 15, 20} × doc_topic_prior ∈ {1/k, 0,1} | 10 |
| NMF | k × beta_loss ∈ {frobenius, kullback-leibler} | 10 |
| BERTopic | n_neighbors ∈ {15, 30} × min_cluster_size ∈ {10, 15, 30, 50, 80} (topik dirapatkan ke ≤ 20) | 10 |
| CombinedTM, ZeroShotTM | k × lebar encoder ∈ {100, 200} | 10 |
| ETM | k × varian ∈ {standar, modifikasi} | 10 |
| LDA-BERT | k × γ ∈ {5, 15} | 10 |
| BERTopic-KMeans | k × n_neighbors ∈ {15, 30} | 10 |

**Anggaran tuning sama untuk semua model**, sehingga tidak ada model yang diuntungkan karena dicoba lebih banyak.

**Uji kestabilan:** konfigurasi terbaik setiap model stokastik dilatih ulang dengan seed 42, 7, dan 2026, lalu dilaporkan mean ± sd. NMF deterministik, jadi cukup satu run.
- *Kriteria gagal:* model terbaik di suatu portal hanya boleh diklaim lebih unggul bila selisih TQ-nya dengan runner-up lebih besar dari sd antar-seed.
- Bila tidak, kedua model dinyatakan tidak dapat dibedakan.

- **Kriteria pemilihan:** **TQ = NPMI × diversity** (*topic quality*; Dieng dkk., 2020).
- **Alasan kriteria ini:**
  - NPMI saja bisa tinggi meskipun semua topik mirip satu sama lain.
  - Diversity saja bisa tinggi meskipun topiknya acak.
  - Perkalian keduanya menuntut topik yang koheren **dan** berbeda satu sama lain.
  - Kriteria ditetapkan **sebelum** melihat korelasi dengan Trends, supaya model tidak dipilih karena "korelasinya bagus".
- **Alasan tuning:** jumlah topik k sangat memengaruhi hasil, dan k yang "benar" untuk setiap portal tidak diketahui sebelumnya. Membandingkan model pada satu k tetap tidak adil bagi model yang optimal di k lain.

---

## 8. Evaluasi, interpretasi, dan ekspor (Bagian 8–9)

### 8.1 Metrik

| Metrik | Rumus/ide | Arti | Rujukan |
|---|---|---|---|
| **NPMI** | Rata-rata PMI ternormalisasi antarpasangan kata kunci dalam dokumen (−1 sampai 1), dihitung pada kata kunci **bebas tumpang tindih** (unigram dan bigram yang memuatnya tidak boleh sama-sama jadi kata kunci, karena pasti muncul bersama dan menggelembungkan NPMI; pada uji awal terjadi pada 8,3% pasangan kata NMF vs 1–2,5% model lain). `npmi_raw` tanpa aturan ini tetap dilaporkan | Koherensi: apakah kata kunci satu topik memang sering muncul bersama? Berkorelasi baik dengan penilaian manusia | Bouma (2009); Lau, Newman & Baldwin (2014) |
| **u_mass** | log rasio ko-okurensi bersyarat (≤ 0, makin dekat 0 makin baik) | Koherensi versi lain, sebagai pembanding | Mimno dkk. (2011) |
| **Diversity** | Proporsi kata unik di antara 10 kata kunci semua topik | Seberapa sedikit topik saling tumpang tindih | Dieng dkk. (2020) |
| **TQ** | NPMI × diversity | Kriteria tuning | Dieng dkk. (2020) |
| **Outlier %** | Persentase dokumen tanpa topik (BERTopic-HDBSCAN) | Seberapa banyak dokumen yang tidak terwakili | — |

### 8.2 Keluaran evaluasi
- Tabel konfigurasi terbaik untuk setiap portal × model, beserta rata-rata per model, yang **menjawab RQ2**.
- **Kurva tuning:** TQ terhadap konfigurasi, untuk melihat kestabilan model terhadap pilihan hyperparameter.
- **Heatmap 2×2** (TQ, NPMI, u_mass, diversity). Nilai terbaik ditebalkan, dan ada garis pemisah baseline | hybrid.
- **Wordcloud per portal** untuk 3 topik teratas dari model terbaik, masing-masing dengan penjelasan. Bagian ini **menjawab RQ1**. Wordcloud dipisah per portal sesuai feedback, agar agenda tiap portal terlihat jelas.

### 8.3 Ekspor
Berkas yang diekspor:
- `topics.csv` (kata kunci per topik),
- `doc_topics.csv` (topik setiap dokumen),
- lembar pelabelan topik untuk tim,
- `model_eval.csv`,
- `tuning_results.csv`.

Pelabelan topik dilakukan manusia (tim), karena label otomatis belum tentu sesuai konteks berita Indonesia.

---

## 9. Kesesuaian agenda media dengan agenda publik (Bagian 10–11)

### 9.1 Data Google Trends
- **Metode:**
  - `pytrends`, wilayah Indonesia, 1 Januari sampai 21 November 2026.
  - Data mingguan dirata-ratakan per bulan, sehingga diperoleh 11 titik.
  - Data **dibekukan** di `trends.csv` dan tidak diunduh ulang.
- **30 istilah dalam 8 kategori:** AI & robotika; gawai & merek; konektivitas & antariksa; keamanan & regulasi digital; ekonomi digital & platform; aplikasi & layanan; kripto; kendaraan listrik.
- **Alasan 30 istilah:**
  - Trends hanya membandingkan maksimal 5 istilah per permintaan dan menormalkan setiap permintaan secara terpisah.
  - Karena itu setiap permintaan berisi 4 istilah + 1 **jangkar** (`internet`) untuk menyamakan skala. 30 istilah = 8 permintaan.
  - Jumlah ini memberi 3–5 istilah per kategori tanpa menambah galat penyelarasan jangkar.
  - *Narasi ini perlu disesuaikan dengan alasan yang benar-benar dipakai kelompok.*
- **QC istilah:**
  - Istilah dengan minat terlalu rendah ditandai tidak layak dikorelasikan.
  - Dihitung juga persentase topik yang berhasil dipetakan ke salah satu istilah.

### 9.2 Pemetaan topik ke istilah
- **Metode:** setiap topik dipetakan ke **satu** istilah secara mekanis, berdasarkan skor irisan token antara 10 kata kunci topik dan istilah Trends. Kata kunci yang lebih atas diberi bobot lebih besar. Skor < 1 berarti topik tidak dipetakan.
- **Alasan:** pemetaan otomatis yang aturannya ditetapkan di awal menghindari bias peneliti memilih pasangan yang "kebetulan cocok".

### 9.3 Porsi berita per istilah (unit analisis = istilah)
- **Metode:**
  - Semua topik yang terpetakan ke istilah yang sama digabung.
  - Porsi istilah t pada periode b = jumlah dokumen yang topiknya terpetakan ke t ÷ jumlah dokumen periode b.
  - Setiap portal × model × istilah menghasilkan **tepat satu** ρ.
- **Alasan:**
  - Pada uji awal, 24% topik terpetakan ke `ai`, dan di beberapa model ada dua topik yang terpetakan ke istilah yang sama.
  - Kalau tiap topik dikorelasikan sendiri, ρ-nya tidak independen karena dibandingkan dengan deret Trends yang sama, dan istilah populer terhitung berkali-kali.
  - Proporsi dipakai, bukan jumlah mentah, agar tidak terpengaruh perbedaan volume artikel antarperiode.

### 9.4 Korelasi Spearman: level dan selisih, mingguan dan bulanan

$$\rho = 1 - \frac{6\sum_{b=1}^{n} d_b^{2}}{n\,(n^{2}-1)}, \qquad d_b = \operatorname{rank}(s_b) - \operatorname{rank}(x_b)$$

Keterangan: $s_b$ = porsi berita istilah pada periode b, $x_b$ = minat Trends pada periode b, n = jumlah periode.

**Alasan memakai Spearman, bukan Pearson:**
1. Normalitas data tidak terjamin. Spearman nonparametrik.
2. Skala kedua deret berbeda (proporsi 0–1 vs indeks relatif 0–100). Yang bermakna hanyalah urutan naik-turunnya.
3. Hubungan yang dicari bersifat monoton, belum tentu linear.
4. Tahan terhadap pencilan, misalnya satu periode dengan lonjakan peluncuran produk.
5. Sejalan dengan tradisi agenda-setting yang memakai korelasi peringkat (McCombs & Shaw, 1972).

**ρΔ: korelasi pada selisih antarperiode.**

$$\rho_\Delta = \rho_{\text{Spearman}}(\Delta s_b, \Delta x_b), \qquad \Delta s_b = s_b - s_{b-1}$$

- **Alasan:** banyak istilah Trends punya tren kuat sepanjang 2026, misalnya `laptop` (ρ terhadap waktu = 0,92), `ai` (0,75), dan `bitcoin` (−0,82). Kalau porsi berita juga bertren, ρ level bisa tinggi walaupun naik-turunnya tidak sinkron. Ini korelasi semu akibat tren bersama (Granger & Newbold, 1974).
- ρΔ hanya mengukur apakah **perubahan** dari periode ke periode searah.
- Istilah dinyatakan **selaras kuat** hanya bila ρ dan ρΔ sama-sama signifikan (q < 0,05) dan arahnya sama.

**Resolusi mingguan sebagai analisis utama.**
- **Alasan:** dengan n = 11 bulan, ρ baru signifikan bila |ρ| ≥ 0,60. Pada uji awal hanya 7% korelasi yang signifikan, hampir sama dengan tingkat kebetulan (5%).
- Google Trends aslinya mingguan (±47 titik, `trends_weekly_aligned.csv`). Dengan n ini ambang signifikansinya turun ke |ρ| ≥ 0,29.
- Analisis bulanan tetap dilaporkan sebagai pembanding.

**Syarat:** minimal 20 minggu (atau 6 bulan) dengan deret yang tidak konstan.

**Koreksi uji berganda:** p-value ρ dan ρΔ masing-masing dikoreksi dengan **Benjamini–Hochberg** (1995) per portal × model. Alasannya, banyak istilah diuji sekaligus, sehingga tanpa koreksi sebagian korelasi akan "signifikan" hanya karena kebetulan.

### 9.5 Visualisasi dan jawaban RQ3

| Grafik | Isi |
|---|---|
| Heatmap ringkasan | Rata-rata ρ level dan ρΔ per portal × model, berdampingan, sehingga terlihat berapa bagian keselarasan yang berasal dari tren bersama |
| Heatmap ρΔ per istilah | Istilah mana yang paling selaras dengan minat publik (* = selaras kuat) |
| Grafik garis agenda | Porsi berita per istilah vs minat Trends mingguan (z-score) untuk 3 istilah dengan ρΔ tertinggi di setiap portal |

**Cara membaca hasilnya:**
- ρ positif dan signifikan: agenda media dan publik bergerak bersama.
- ρ mendekati 0: tidak ada keselarasan.
- ρ negatif: media dan publik bergerak berlawanan.

**Batasan:** korelasi **tidak membuktikan arah sebab-akibat**, yaitu apakah media yang memengaruhi publik atau sebaliknya. Arah hubungan membutuhkan analisis *lag* atau Granger dengan data yang lebih panjang.

---

## 10. Ringkasan: metode → pertanyaan yang dijawab

| Tahap | Metode utama | Menjawab |
|---|---|---|
| Pembersihan + penyeimbangan | Regex boilerplate, deduplikasi URL/judul, stratified undersampling | Prasyarat validitas semua RQ |
| EDA | Volume bulanan, funnel, panjang teks, kata teratas | Konteks data |
| Fitur | BoW, TF-IDF, embedding bge-m3 | Prasyarat modelling |
| Modelling + tuning | 8 model × grid search, kriteria TQ | RQ1, RQ2 |
| Evaluasi | NPMI, u_mass, diversity, TQ, wordcloud per portal | RQ1, RQ2 |
| Agenda | Pemetaan topik ke istilah, porsi bulanan, Spearman ρ + BH | RQ3 |

---

## 11. Penguatan rancangan agar tetap sesuai feedback (sudah diterapkan di notebook)

**Keputusan utama: pertahankan 3 baseline + 5 hybrid.** Alasannya, susunan ini memenuhi feedback F9 dalam tafsiran mana pun. Perbaikan berikut tidak mengurangi jumlah hybrid, tetapi membuat eksperimennya lebih kuat dan lebih mudah dijelaskan:

1. **Bingkai ablasi.** Di bab Metode, kelima hybrid disajikan sebagai jawaban atas satu pertanyaan: *di titik mana embedding disuntikkan ke topic model?*

   | Titik penyuntikan | Model |
   |---|---|
   | Input encoder (BoW + embedding) | CombinedTM |
   | Input encoder (embedding saja) | ZeroShotTM, sebagai ablasi CombinedTM |
   | Distribusi topik-kata (embedding kata) | ETM |
   | Ruang clustering (θ LDA + embedding) | LDA-BERT |
   | Algoritma clustering (K-Means pada embedding) | BERTopic-KMeans, sebagai varian BERTopic |

2. **ETM dua varian.** Varian standar (sesuai Dieng dkk., 2020) dan varian modifikasi (skala + log-frekuensi latar) dimasukkan sebagai hyperparameter. Tuning yang memilih; bila yang terpilih varian modifikasi, paper menyebutnya "ETM dengan modifikasi". (Sel `10b_hybrid.py`, `31_modelling.md`)
3. **Anggaran tuning sama:** 10 konfigurasi untuk setiap model. (Sel `03_config.py`, `16_settings.md`)
4. **3 seed** untuk model stokastik, dilaporkan mean ± sd, dengan kriteria gagal "selisih TQ > sd". (Sel `32c_seeds.py`, `34c_seed_table.py`, keluaran `seed_eval.csv`)
5. **Uji robustnes:** urutan portal menurut rata-rata ρ dibandingkan antarmodel dengan Kendall W. W < 0,7 berarti kesimpulan agenda bergantung model. (Sel `42a_robust.md`, `42b_robust.py`)
6. **Word intrusion test** (Chang dkk., 2009): lembar penilai tanpa nama model, kunci jawaban terpisah, dan fungsi `score_intrusion`. (Sel `38b_intrusion.py`, keluaran `word_intrusion_sheet.csv` dan `word_intrusion_key.csv`)

Flowchart (Gambar 1) dan Algoritma 1 juga diperbarui dengan langkah uji seed, word intrusion, dan uji robustnes.

**Perbaikan dari analisis hasil uji awal (juga sudah diterapkan):**

7. **Unit analisis = istilah.** Topik yang terpetakan ke istilah yang sama digabung, sehingga ada satu ρ per portal × model × istilah. (Sel `13b_agenda_term.py`, `40_agenda.py`)
8. **ρΔ (selisih antarperiode).** Menyingkirkan korelasi semu karena tren bersama. Status *selaras kuat* = ρ dan ρΔ sama-sama signifikan dan searah. (Sel `13b_agenda_term.py`, `39_agenda.md`)
9. **Resolusi mingguan** (±47 titik) sebagai analisis utama, bulanan sebagai pembanding. (Sel `40_agenda.py`; butuh `trends_weekly_aligned.csv` di dataset Kaggle)
10. **Kata kunci bebas tumpang tindih** untuk NPMI dan TQ. `npmi_raw` tetap dilaporkan. (Sel `09_classic.py`, `10_neural.py`, `11_evaluation.py`, `34_eval_table.py`)
11. **Stopword domain + penggabungan frasa.** (Sel `15b_domain_stop.py`, `24_tokenize.md`)

**Alternatif bila dosen menegaskan "min:5" = 5 metode total.** Rancangan bisa dipersempit menjadi **5 model** dengan dua sumbu:

|  | Generatif / faktorisasi | Clustering |
|---|---|---|
| **BoW (leksikal)** | LDA, NMF | — |
| **Embedding (semantik)** | CombinedTM (embedding → model generatif) | BERTopic (HDBSCAN/K-Means sebagai hyperparameter), LDA-BERT (θ LDA → clustering embedding) |

Dalam alternatif ini:
- ETM dihapus.
- BERTopic-KMeans dilebur menjadi opsi tuning BERTopic.
- ZeroShotTM dihapus.

Poin 3–6 di atas tetap berlaku.

**Yang perlu dipastikan ke dosen:** apakah "min:5" berarti minimal 5 metode **total** atau minimal 5 **hybrid**. Sampai ada jawaban, rancangan utama (8 model) dipakai karena aman untuk kedua tafsiran.

---

## Daftar rujukan

- Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate. *JRSS-B*, 57(1), 289–300.
- Bianchi, F., Terragni, S., & Hovy, D. (2021). Pre-training is a hot topic: Contextualized document embeddings improve topic coherence. *ACL 2021*.
- Bianchi, F., Terragni, S., Hovy, D., Nozza, D., & Fersini, E. (2021). Cross-lingual contextualized topic models with zero-shot learning. *EACL 2021*.
- Blei, D. M., Ng, A. Y., & Jordan, M. I. (2003). Latent Dirichlet allocation. *JMLR*, 3, 993–1022.
- Bouma, G. (2009). Normalized (pointwise) mutual information in collocation extraction. *GSCL*.
- Kendall, M. G., & Babington Smith, B. (1939). The problem of m rankings. *Annals of Mathematical Statistics*, 10(3), 275–287.
- Chang, J., Gerrish, S., Wang, C., Boyd-Graber, J., & Blei, D. (2009). Reading tea leaves: How humans interpret topic models. *NeurIPS*.
- Chen, J., dkk. (2024). M3-Embedding (BGE-M3): Multi-linguality, multi-functionality, multi-granularity text embeddings. *arXiv:2402.03216*.
- Dieng, A. B., Ruiz, F. J. R., & Blei, D. M. (2020). Topic modeling in embedding spaces. *TACL*, 8, 439–453.
- Granger, C. W. J., & Newbold, P. (1974). Spurious regressions in econometrics. *Journal of Econometrics*, 2(2), 111–120.
- Galtung, J., & Ruge, M. H. (1965). The structure of foreign news. *Journal of Peace Research*, 2(1), 64–91.
- George, L., & Sumathy, P. (2023). LDA-BERT. *(rujukan perlu dicek ulang)*
- Grootendorst, M. (2022). BERTopic: Neural topic modeling with a class-based TF-IDF procedure. *arXiv:2203.05794*.
- Lau, J. H., Newman, D., & Baldwin, T. (2014). Machine reading tea leaves: Automatically evaluating topic coherence and topic model quality. *EACL*.
- Lee, D. D., & Seung, H. S. (1999). Learning the parts of objects by non-negative matrix factorization. *Nature*, 401, 788–791.
- McCombs, M. E., & Shaw, D. L. (1972). The agenda-setting function of mass media. *Public Opinion Quarterly*, 36(2), 176–187.
- McInnes, L., Healy, J., & Melville, J. (2018). UMAP. *arXiv:1802.03426*.
- Mimno, D., Wallach, H., Talley, E., Leenders, M., & McCallum, A. (2011). Optimizing semantic coherence in topic models. *EMNLP*.
- Ripberger, J. T. (2011). Capturing curiosity: Using internet search trends to measure public attentiveness. *Policy Studies Journal*, 39(2), 239–259.
- Schmidt, R. C. (1997). Managing Delphi surveys using nonparametric statistical techniques. *Decision Sciences*, 28(3), 763–774.
- Schofield, A., & Mimno, D. (2016). Comparing apples to apple: The effects of stemmers on topic models. *TACL*, 4, 287–300.
- Shoemaker, P. J., & Vos, T. P. (2009). *Gatekeeping Theory*. Routledge.
- Spearman, C. (1904). The proof and measurement of association between two things. *American Journal of Psychology*, 15(1), 72–101.
- Srivastava, A., & Sutton, C. (2017). Autoencoding variational inference for topic models. *ICLR*.

> Sebelum dimasukkan ke paper, cek kembali detail bibliografi (nomor halaman, nama penulis lengkap) di sumber aslinya.
