# Rancangan Notebook Version 4: Topic Modelling Berita Teknologi 5 Portal dan Kesesuaiannya dengan Google Trends

Dokumen ini merancang `UAS_TOPIC_MODELLING_REVISI` **Version 4**. Rancangan disusun dari tiga sumber:
1. **hasil run Version 3**: apa yang berhasil, apa yang gagal, dan bug yang ditemukan;
2. **materi kelas** "Topic Modelling dan Document Clustering" (pertemuan 8): taksonomi model dan metrik evaluasi;
3. **rubrik penilaian UAS**: error analysis, interpretasi linguistik, dan demo inferensi.

Rancangan lama (`RANCANGAN_NOTEBOOK.md`, untuk v3) tetap disimpan sebagai arsip.

---

## 0. Ringkasan perubahan dari Version 3

| Bagian | Version 3 | Version 4 | Alasan |
|---|---|---|---|
| Model | 8 (3 baseline + 5 hybrid) | **7 (5 baseline + 2 hybrid)** | Menyesuaikan taksonomi materi kelas; buang model gagal |
| Dibuang | – | ETM, ZeroShotTM, LDA-BERT | ETM kolaps (TQ 0,086); ZeroShotTM dan LDA-BERT tidak menambah temuan baru |
| Ditambah | – | **LSA, PLSA** | Diajarkan di kelas (slide 10–20) |
| Metrik | NPMI, u_mass, diversity, TQ | + **perplexity** (model probabilistik) | Slide 37 |
| Prior Dirichlet | α ∈ {1/k, 0,1} | + eksperimen α terpisah | Slide 25–31 |
| Aturan pemilihan | TQ tertinggi | TQ tertinggi **dan** tidak ada topik berisi > 50% dokumen | BERTopic Kompas v3: satu topik berisi 90% dokumen |
| Stopword | 3 lapis | + token nama portal yang bocor (`detikinet`, dll.) | EDA v3 |
| Agenda: istilah | semua 30 diuji | **hanya istilah layak** yang diuji | Bug v3: "keamanan siber" (minat 0,00) masuk uji |
| Agenda: "selaras kuat" | ρ dan ρΔ searah | ρ > 0 **dan** ρΔ > 0 | Bug v3: ketiga hasil "selaras kuat" ternyata negatif |
| Agenda: model | semua model setara | **NMF utama**, model lain uji sensitivitas | Kendall W v3 = 0,32 |
| Agenda: lag | lag 0 | lag 0 utama; lag −1/+1 sekunder | Teori agenda-setting |
| Bagian baru | – | **Error analysis**, **interpretasi linguistik**, **ekspor model untuk demo** | Rubrik UAS |
| Word intrusion | 108 item | 50–60 item, 3 penilai, Fleiss' κ | Realistis diselesaikan tim |

**Catatan risiko (keputusan tim):** feedback dosen F9 berbunyi "tambah metode terutama hybrid (min:5)". V4 memakai 7 model dengan 2 hybrid, sehingga hanya memenuhi tafsiran "minimal 5 metode total". Laporan perlu menjelaskan alasannya: susunan mengikuti taksonomi kelas, dan v3 (5 hybrid) sudah menunjukkan bahwa 3 hybrid yang dibuang tidak lebih baik (lihat Bagian 7.4). Hasil v3 dilampirkan sebagai eksperimen pendahuluan.

---

## 1. Pertanyaan penelitian

| Kode | Pertanyaan | Bagian notebook |
|---|---|---|
| RQ1 | Topik teknologi apa yang mendominasi tiap portal? | 7–9 |
| RQ2 | Keluarga model mana (aljabar, probabilistik, neural, hybrid) yang menghasilkan topik paling koheren dan beragam? | 7–8 |
| RQ3 | Sejauh mana porsi topik media sejalan dengan minat publik di Google Trends, dan apakah berbeda antarportal? | 11 |

Bagian 9 (error analysis) dan 10 (interpretasi linguistik) menjelaskan **kenapa** hasil RQ1 dan RQ2 seperti itu.

---

## 2. Alur notebook

```
Start
 → 0. Paket dan modul
 → 1. Pengaturan run
 → 2. Muat dan validasi data
 → 3. Preprocessing: cleaning, deduplikasi, filter panjang, jendela waktu
 → 4. Stratified undersampling (N = portal terkecil)
 → 5. Tokenisasi (jalur leksikal) + teks utuh (jalur semantik)
 → 6. EDA
 → 7. Feature extraction + topic modelling + hyperparameter tuning (7 model)
 → 8. Evaluasi: coherence, diversity, TQ, perplexity, uji 3 seed, eksperimen α
 → 9. Error analysis
 → 10. Interpretasi linguistik
 → 11. Kesesuaian agenda dengan Google Trends
 → 12. Ekspor (CSV, model untuk demo, lembar word intrusion)
End
```

Flowchart Gambar 1 diperbarui: kotak "topic modelling" memuat 3 cabang keluarga (aljabar, probabilistik, neural) + hybrid, dan ada kotak baru "error analysis" sebelum "analisis agenda".

---

## 3. Preprocessing (Bagian 2–5)

Sebagian besar sama dengan v3. Perubahan ditandai **[baru]**.

### 3.1 Cleaning dan funnel
- Boilerplate per portal (lead, baris, tail), URL, e-mail, markdown: **sama dengan v3**.
- Deduplikasi (ID URL kanonik, judul ternormalisasi), filter < 600 karakter, jendela waktu irisan: **sama**.

### 3.2 Stratified undersampling
**Sama**: N = 3.907 per portal, jatah per bulan proporsional (largest remainder), seed 42.

### 3.3 Dua jalur teks
Ini **sudah berjalan di v3**, tetapi sekarang dijelaskan eksplisit di metodologi:

| Jalur | Isi | Dipakai oleh |
|---|---|---|
| Leksikal | lowercase, gabung tanda hubung, buang angka murni, stopword 3 lapis, penggabungan frasa (`amerikaserikat`, `dolaras`), tanpa stemming | LSA, NMF, PLSA, LDA, BoW CombinedTM, c-TF-IDF BERTopic |
| Semantik | `text_clean`: kalimat utuh, hanya boilerplate/URL dibuang, stopword **tidak** dibuang | embedding bge-m3 untuk BERTopic, BERTopic-KMeans, CombinedTM |

Alasan: model transformer butuh struktur kalimat utuh; model berbasis hitungan kata butuh kata bermakna saja.

### 3.4 Stopword **[baru: lapis 4]**
Tambahkan token nama portal dan redaksi yang lolos ke kosakata: `detikinet`, `detikcom`, `kompascom`, `cnbcindonesia`, `liputan6com`, `suaracom`. Sebelum dipakai, **periksa ulang daftar kata teratas EDA** (gambar `eda_4_kata_teratas.png`) untuk kata redaksi lain, misalnya `dikutip`, lalu putuskan berdasarkan data.

Kata off-domain (promo, kode redeem, ucapan) **tidak** dibuang. Kata itu bagian dari isi kanal dan dibahas di error analysis.

### 3.5 Tanpa stemming
Dipertahankan, dengan alasan tertulis: stemming bahasa Indonesia (Sastrawi) merusak nama merek dan produk (`galaxy`, `honor`, `s26`). Dampaknya (varian berimbuhan terpecah) diukur di Bagian 10.

---

## 4. EDA (Bagian 6)

Sama dengan v3: volume bulanan per portal, funnel, panjang teks, kata teratas. Tambahkan satu insight otomatis: "token redaksi yang tersisa setelah stopword lapis 4" (harus kosong).

---

## 5. Feature extraction (Bagian 7a)

| Fitur | Detail | Dipakai oleh |
|---|---|---|
| Bag-of-Words (Count) | unigram + bigram, `min_df=5`, `max_df=0.5` | PLSA, LDA, CombinedTM (3.000 kata df tertinggi), LSA/NMF (varian Count), acuan evaluasi |
| TF-IDF | kosakata sama dengan BoW | LSA, NMF |
| Embedding dokumen | BAAI/bge-m3, 1024 dimensi, teks utuh | BERTopic, BERTopic-KMeans, CombinedTM |

Embedding kata untuk ETM **tidak lagi dihitung** (hemat ±13 menit).

---

## 6. Taksonomi model (dijelaskan di notebook dan laporan)

Mengikuti taksonomi di slide 10 materi kelas:

```
Topic Models
├── Algebraic (aljabar linear: faktorisasi matriks)
│     ├── LSA ................ baseline
│     └── NMF ................ baseline
├── Probabilistic (model generatif: distribusi P(z|d) dan P(w|z))
│     ├── PLSA ............... baseline
│     └── LDA ................ baseline
├── Neural (representasi jaringan saraf / embedding)
│     └── BERTopic ........... baseline
└── Hybrid (menggabungkan dua keluarga)
      ├── CombinedTM ......... probabilistik + neural
      └── BERTopic-KMeans .... neural + clustering K-Means (k tetap) + c-TF-IDF leksikal
```

| Keluarga | Model | Cara kerja singkat | Representasi input | Rujukan |
|---|---|---|---|---|
| **Algebraic** | LSA | DTM → truncated SVD → X ≈ W·S·Pᵀ; topik = kolom W | TF-IDF / Count | Deerwester dkk. (1990) |
| **Algebraic** | NMF | X ≈ W·H dengan W, H ≥ 0; bobot non-negatif lebih mudah ditafsirkan daripada SVD | TF-IDF / Count | Lee & Seung (1999) |
| **Probabilistic** | PLSA | P(w\|d) = Σ_z P(w\|z)·P(z\|d), dipelajari dengan EM | Count | Hofmann (1999) |
| **Probabilistic** | LDA | Seperti PLSA, ditambah prior Dirichlet α (topik per dokumen) dan η (kata per topik) | Count | Blei, Ng & Jordan (2003) |
| **Neural** | BERTopic | embedding bge-m3 → UMAP → HDBSCAN → c-TF-IDF | embedding + Count | Grootendorst (2022) |
| **Hybrid** | CombinedTM | VAE (ProdLDA): encoder menerima BoW + embedding, decoder merekonstruksi BoW | Count + embedding | Bianchi, Terragni & Hovy (2021) |
| **Hybrid** | BERTopic-KMeans | pipeline BERTopic, HDBSCAN diganti K-Means; semua dokumen masuk topik | embedding + Count | Grootendorst (2022) |

### Tiga hal yang perlu dijelaskan di laporan
1. **CombinedTM bukan "CTM" di slide.** CTM di slide 10 adalah *Correlated Topic Model* (Blei & Lafferty, 2006), model probabilistik murni. CombinedTM adalah *Contextualized Topic Model*. Singkatannya mirip, jadi tulis nama lengkap.
2. **BERTopic memakai HDBSCAN, bukan HDP.** Slide 32 dan 34 menyebut HDP. Implementasi BERTopic (Grootendorst, 2022) memakai HDBSCAN. Keduanya sama-sama menentukan jumlah topik otomatis, tetapi caranya berbeda (clustering berbasis kepadatan vs proses Bayesian non-parametrik).
3. **Kenapa CombinedTM dan BERTopic-KMeans disebut hybrid.** CombinedTM: inti generatifnya probabilistik (ProdLDA), tetapi inferensinya memakai jaringan saraf dan embedding transformer. BERTopic-KMeans: clustering semantik di ruang embedding, tetapi kata kunci topik dihitung secara leksikal (c-TF-IDF) dan jumlah topik ditetapkan seperti model aljabar/probabilistik.

### Pertanyaan perbandingan (desain ablasi, disederhanakan)

| Perbandingan | Pertanyaan |
|---|---|
| LSA vs NMF | Apakah syarat non-negatif membuat topik lebih koheren? (sama-sama aljabar) |
| PLSA vs LDA | Apakah prior Dirichlet membantu? (sama-sama probabilistik) |
| NMF-KL vs PLSA | Pemeriksaan: NMF dengan galat KL setara PLSA (Gaussier & Goutte, 2005; Ding, Li & Peng, 2008). Hasilnya harus mirip |
| LDA vs CombinedTM | Apakah embedding transformer memperbaiki model probabilistik? |
| BERTopic vs BERTopic-KMeans | Apakah memaksa semua dokumen masuk topik (tanpa outlier) mengubah kualitas? |
| Antarkeluarga | Aljabar vs probabilistik vs neural vs hybrid, rata-rata TQ terbaik per keluarga |

---

## 7. Topic modelling dan hyperparameter tuning (Bagian 7b–7c)

### 7.1 Anggaran tuning
Tetap **10 konfigurasi per model per portal** (5 nilai k × 2 nilai hyperparameter kedua). `K_GRID = [8, 10, 12, 15, 20]`.

| Model | Hyperparameter 1 | Hyperparameter 2 | Catatan |
|---|---|---|---|
| LSA | k | input ∈ {TF-IDF, Count} | `TruncatedSVD`, deterministik (algoritma `arpack`) |
| NMF | k | galat β ∈ {Frobenius, Kullback–Leibler} | tetap seperti v3; varian KL dipakai untuk pemeriksaan kesetaraan PLSA |
| PLSA | k | tempered EM β ∈ {1,0, 0,9} | EM ditulis sendiri (numpy, matriks sparse), 100 iterasi; tempered EM dari Hofmann (1999) mengurangi overfitting |
| LDA | k | α ∈ {1/k, 0,1} | sama dengan v3 |
| BERTopic | n_neighbors ∈ {15, 30} | min_cluster_size ∈ {10, 15, 30, 50, 80} | sama dengan v3; dibatasi aturan tolak (7.2) |
| CombinedTM | k | lebar encoder ∈ {100, 200} | sama dengan v3, 80 epoch |
| BERTopic-KMeans | k | n_neighbors ∈ {15, 30} | sama dengan v3 |

**Kata kunci LSA:** SVD bisa memberi bobot negatif. Kata kunci diambil dari 10 bobot **positif** terbesar per komponen, dan dokumen ditempatkan pada komponen dengan nilai terbesar. Perbedaan ini sendiri adalah bahan diskusi: kelemahan tafsiran LSA adalah alasan NMF dikembangkan.

**PLSA dengan EM (sesuai slide 19):**
```
inisialisasi P(z|d), P(w|z) acak (seed)
ulangi 100 kali:
    E-step: P(z|d,w) ∝ P(w|z)·P(z|d)^β      (hanya untuk sel n(d,w) > 0)
    M-step: P(w|z) ∝ Σ_d n(d,w)·P(z|d,w)
            P(z|d) ∝ Σ_w n(d,w)·P(z|d,w)
```

### 7.2 Aturan pemilihan konfigurasi **[baru]**
Konfigurasi terbaik per (portal, model) = **TQ = NPMI × diversity tertinggi**, dengan syarat:
- tidak ada satu topik yang berisi lebih dari **50% dokumen**, dan
- jumlah topik minimal **5**.

Konfigurasi yang gagal tetap dicatat di `tuning_results.csv` dengan kolom `ditolak` dan alasannya. Aturan ini ditetapkan setelah melihat v3 (BERTopic Kompas: 5 topik, satu topik 90% dokumen), jadi **ditulis terbuka** di metodologi sebagai pelajaran dari eksperimen pendahuluan.

### 7.3 Uji kestabilan 3 seed
Sama dengan v3 (seed 42, 7, 2026). Model deterministik: LSA dan NMF. Model stokastik: PLSA, LDA, BERTopic, CombinedTM, BERTopic-KMeans. Kriteria gagal tetap: model terbaik hanya boleh diklaim unggul bila selisih TQ dengan runner-up > sd antar-seed terbesar keduanya.

### 7.4 Model yang dibuang dan hasil v3-nya (ditulis di laporan)
| Model | TQ rata-rata v3 | Alasan dibuang |
|---|---|---|
| ETM | 0,086 | Topik kolaps (diversity 0,22 di CNBC, topik berisi 0 dokumen); embedding kata dari encoder kalimat tidak cocok untuk ETM |
| ZeroShotTM | 0,259 | Ablasi CombinedTM; TQ setara CombinedTM (0,256). **Temuan:** input BoW hampir tidak menambah kualitas |
| LDA-BERT | 0,203 | Tidak mengungguli BERTopic yang menjadi pembandingnya |

### 7.5 Perkiraan waktu
v3: ±2 jam 45 menit. V4 membuang ETM (dan embedding katanya), ZeroShotTM, dan LDA-BERT, lalu menambah LSA (detik) dan PLSA (menit). Perkiraan V4: **±1,5–2 jam** di GPU T4.

---

## 8. Evaluasi (Bagian 8)

### 8.1 Metrik (sesuai slide 37)

| Metrik di slide | Implementasi | Arah | Dipakai untuk |
|---|---|---|---|
| Coherence | **NPMI** (Bouma, 2009; Lau dkk., 2014), kata kunci bebas tumpang tindih | makin tinggi makin baik, [−1, 1] | pemilihan (lewat TQ) |
| Coherence | **u_mass** (Mimno dkk., 2011) | makin dekat 0 makin baik | pelaporan |
| Diversity | proporsi kata unik di 10 kata kunci semua topik (Dieng dkk., 2020) | makin tinggi makin baik | pemilihan (lewat TQ) |
| Topic Coherence (gabungan) | **TQ = NPMI × diversity** | makin tinggi makin baik | **kriteria pemilihan** |
| Perplexity | held-out, lihat 8.2 | makin rendah makin baik | pelaporan, model probabilistik saja |
| (evaluasi manusia) | **word intrusion → model precision** (Chang dkk., 2009) | makin tinggi makin baik | validasi |

### 8.2 Perplexity **[baru]**
- Konfigurasi terbaik PLSA, LDA, dan CombinedTM dilatih ulang pada **90% dokumen** tiap portal (dibagi berstrata per bulan, seed 42), lalu perplexity dihitung pada **10% sisanya**:
  - LDA: `est.perplexity()` sklearn;
  - PLSA: *folding-in*, yaitu EM pada dokumen uji dengan P(w|z) dibekukan (Hofmann, 1999);
  - CombinedTM: batas atas dari ELBO.
- **LSA, NMF, BERTopic, BERTopic-KMeans tidak punya perplexity**, karena tidak menghasilkan distribusi probabilitas kata. Tulis ini di laporan.
- **Perplexity tidak dipakai untuk memilih model.** Alasan: Chang dkk. (2009) menunjukkan perplexity sering berlawanan dengan penilaian manusia, dan perplexity tidak bisa dihitung untuk semua model, sehingga tidak adil sebagai pembanding.

### 8.3 Eksperimen prior Dirichlet α **[baru]**
Ilustrasi slide 27–31, tidak dipakai untuk pemilihan model:
- LDA pada k terbaik per portal, α ∈ {0,01, 0,1, 1/k, 1}.
- Grafik: rata-rata **jumlah topik dengan bobot ≥ 0,1 per dokumen** vs α, dan TQ vs α.
- Insight yang diharapkan: α kecil → dokumen didominasi sedikit topik; α besar → topik lebih merata. Bandingkan dengan sifat berita (satu artikel biasanya satu isu utama).

### 8.4 Keluaran
1. Tabel konfigurasi terbaik (portal × model), dengan kolom **keluarga**.
2. Heatmap 4 metrik (7 model × 5 portal), dengan garis pemisah antarkeluarga.
3. **Tabel ringkasan per keluarga**: TQ rata-rata aljabar vs probabilistik vs neural vs hybrid (menjawab RQ2).
4. Tabel mean ± sd 3 seed dan putusan kriteria gagal.
5. Tabel perplexity (3 model probabilistik × 5 portal).
6. Grafik eksperimen α.
7. Wordcloud model acuan, satu gambar per portal (seperti v3).
8. NPMI mentah vs bersih (seperti v3).

---

## 9. Error analysis **[bagian baru]**

Tujuan: menjelaskan **di mana dan kenapa** model menghasilkan topik yang buruk. Setiap kategori punya angka dan contoh nyata.

| # | Kategori kesalahan | Cara mengukur | Contoh dari v3 yang perlu dicek ulang di v4 |
|---|---|---|---|
| E1 | **Topik tidak koheren** | 5 topik dengan NPMI terendah per model; tampilkan kata kunci + 3 judul contoh | topik campuran AI/bisnis/umum |
| E2 | **Topik redundan** | pasangan topik dalam satu model dengan Jaccard kata kunci ≥ 0,3 | dua topik AI di satu model (`ai, perusahaan, teknologi`) |
| E3 | **Kontaminasi off-domain** | porsi dokumen di topik non-teknologi (dari label tim) | promo Bank Mega/Transmart (detik), kode redeem FF/FC Mobile (Suara), ucapan Idul Fitri dan Piala Dunia (Kompas), materi geometri (Suara) |
| E4 | **Kegagalan struktural** | % outlier, porsi topik terbesar, jumlah topik kosong | outlier BERTopic CNBC 30%; mega-cluster Kompas 90% |
| E5 | **Dokumen ditempatkan dengan ragu** | 5 dokumen dengan bobot topik terbesar paling rendah per portal (model acuan) | artikel yang membahas dua isu sekaligus |
| E6 | **Ketidaksepakatan antarmodel** | ARI dan NMI antara penempatan topik NMF, LDA, CombinedTM, BERTopic-KMeans; contoh dokumen yang ditempatkan berbeda | – |
| E7 | **Kesalahan pemetaan topik → istilah Trends** | cek manual 30 pemetaan acak oleh tim; hitung **precision pemetaan** | topik bisnis chip dipetakan ke `ai` karena kata `ai` ikut muncul |
| E8 | **Kesalahan inferensi demo** | uji 10 artikel di luar korpus (5 teknologi, 5 non-teknologi); hitung berapa yang ditolak dengan benar | v3 web: berita harga beras dicocokkan ke "Krisis chip memori" |

Keluaran: tabel ringkasan E1–E8 + paragraf penjelasan per kategori. E7 dan E8 menghasilkan angka **precision** yang bisa disebut di laporan.

---

## 10. Interpretasi linguistik **[bagian baru]**

Tujuan: menjelaskan hasil model dari sisi bahasa Indonesia. Setiap poin punya hitungan otomatis + contoh.

| # | Fenomena | Cara mengukur | Contoh v3 |
|---|---|---|---|
| L1 | **Morfologi (tanpa stemming)** | % kata kunci yang punya varian berimbuhan di daftar kata kunci model yang sama (cek prefiks/sufiks: me-, di-, ber-, pe-, -kan, -an, -nya) | `perusahaan` / `perusahaannya`; `menghadirkan`, `dibekali` |
| L2 | **Ambiguitas makna (polisemi/homonimi)** | daftar kata kunci yang muncul di topik bertema berbeda + judul contohnya | `air` (air vs MacBook Air/iPhone Air), `mega` (Bank Mega), `fire` (Free Fire), `fc` (FC Mobile) |
| L3 | **Campur kode Indonesia–Inggris** | % kata kunci bahasa Inggris per portal (cek dengan daftar kata Inggris umum) | `smartphone`, `flagship`, `gaming`, `day sale`, `rank up`, `refresh rate` |
| L4 | **Nama entitas dan kode produk** | % kata kunci berupa merek/produk/kode alfanumerik per portal | `s26`, `fold8`, `17e`, `iqoo`, `onic`, `xlsmart` |
| L5 | **Ragam bahasa (register) per portal** | kata kunci khas per portal (seperti EDA) dikaitkan dengan gaya redaksi | CNBC ekonomi (`dolaras`, `miliar`, `triliun`); Suara listicle/SEO (`rp1`, `jutaan`, `kode redeem`); Kompas panduan (`cara`, `menghapus`) |
| L6 | **Artefak preprocessing** | daftar token hasil penggabungan frasa dan token angka-huruf di kata kunci | `dolaras`, `amerikaserikat`, `rp1` |
| L7 | **Unigram vs bigram** | % kata kunci berupa bigram per model; hubungan dengan NPMI mentah vs bersih | NMF paling banyak memilih bigram (selisih NPMI 0,038) |

Keluaran: tabel L1–L7 per portal + paragraf yang menghubungkan fenomena dengan keputusan preprocessing (kenapa tanpa stemming, kenapa bigram, kenapa penggabungan frasa). Bagian ini menjadi bahan utama sesi tanya jawab.

---

## 11. Kesesuaian agenda dengan Google Trends (Bagian 11)

### 11.1 Perbaikan dari v3
1. **Uji kelayakan istilah dijalankan lebih dulu.** Hanya istilah `layak_korelasi == True` yang masuk uji Spearman dan koreksi Benjamini–Hochberg. Daftar istilah yang dikeluarkan ditulis di laporan.
2. **"Selaras kuat" diperbaiki:** q < 0,05 untuk ρ **dan** ρΔ, dengan ρ > 0 **dan** ρΔ > 0. Hasil signifikan negatif dilaporkan terpisah sebagai "berlawanan arah".
3. **Analisis utama memakai satu model:** NMF (dipilih dengan TQ sebelum melihat Trends). Model lain = uji sensitivitas.
4. **Kendall W dihitung pada himpunan istilah yang sama** (istilah layak yang terpetakan di semua model), supaya perbandingan antarmodel adil.
5. **Lag:** lag 0 = analisis utama. Lag −1 dan +1 minggu = analisis sekunder yang ditetapkan sejak awal. Koreksi BH dilakukan atas **semua lag sekaligus**.

### 11.2 Yang tetap seperti v3
- Unit analisis = istilah (topik ber-istilah sama dijumlahkan).
- Resolusi mingguan utama (47 titik), bulanan pembanding.
- ρ level dan ρΔ (selisih antarperiode), rumus dan alasan Spearman.
- Dasar pemilihan 30 istilah.

### 11.3 Cara menafsirkan hasil
- **Hasil nol atau lemah adalah temuan yang sah**, bukan kegagalan. Kemungkinan penjelasan (ditulis sebagai dugaan, bukan hasil uji): pemberitaan mengikuti jadwal rilis produk dan siaran pers, bukan lonjakan pencarian. Dukung dengan 1–2 studi kasus grafik (misalnya peluncuran Galaxy S26 atau iPhone).
- **Minat Trends 0 tidak berarti publik tidak mencari.** Nilai Trends relatif terhadap istilah lain dalam satu permintaan dan dibulatkan. Istilah bervolume kecil (misalnya `kecerdasan buatan` di samping `ai`) menjadi 0. Tulis sebagai keterbatasan.
- **Urutan portal:** bila Kendall W pada himpunan istilah sama tetap < 0,7, jangan mengklaim satu portal paling selaras.

---

## 12. Ekspor (Bagian 12)

| Berkas | Isi | Perubahan |
|---|---|---|
| topics.csv, doc_topics.csv, model_eval.csv, tuning_results.csv, seed_eval.csv, funnel.csv, dropped_docs.csv | seperti v3 | + kolom `family`, `ditolak` |
| perplexity.csv | perplexity held-out | baru |
| alpha_experiment.csv | eksperimen α | baru |
| error_analysis.csv, linguistic_analysis.csv | tabel E1–E8, L1–L7 | baru |
| term_rho.csv, agenda_fit_summary.csv | dengan kolom `layak`, `arah`, `lag` | diperbarui |
| labeling_sheet.csv | untuk dilabeli tim (cukup NMF, 5 portal) | label lama tidak berlaku |
| word_intrusion_sheet.csv / _key.csv | 50–60 item: NMF vs CombinedTM | dikecilkan |
| **demo_model/** | per portal: kosakata, bobot IDF, matriks H NMF (topik × kata), kata kunci, label | **baru, untuk web demo** |

`demo_model/` memungkinkan web melakukan inferensi NMF sungguhan di browser: teks baru → vektor TF-IDF → proyeksi ke H → distribusi topik + skor keyakinan, dengan ambang "di luar cakupan" bila skor terlalu rendah.

---

## 13. Pemetaan ke rubrik penilaian UAS

| Rubrik | Bobot | Dijawab di |
|---|---|---|
| Masalah NLP dan justifikasi | 55% (bagian) | Bagian 1, 6 (taksonomi), 7.4 |
| Relevansi korpus dan metode | | Bagian 3, 6 |
| Ketepatan metrik | | Bagian 8.1–8.2 (+ penjelasan kenapa Accuracy/F1/BLEU tidak berlaku untuk tugas tanpa label) |
| Komparasi antarmodel/skenario | | Bagian 6 (perbandingan), 8.4, uji 3 seed |
| **Error analysis** | | **Bagian 9** |
| **Interpretasi linguistik** | | **Bagian 10** |
| Tata tulis, visualisasi, kode | 5% | gambar 300 dpi, setiap gambar diikuti insight; hapus catatan internal |
| Demo inferensi | 20% | Bagian 12 (`demo_model/`) + web |
| Tanya jawab | 20% | Bagian 3.3–3.5, 9, 10 |

---

## 14. Daftar periksa sebelum run

- [ ] Hapus catatan internal dari notebook ("Sesuaikan narasi ini…", "*periksa kembali rujukan ini").
- [ ] Perbarui tabel "Perubahan dari versi 3" di sel pembuka menjadi "dari versi 3 ke versi 4".
- [ ] Perbarui Algoritma 1 (pseudocode): 7 model, aturan tolak, filter istilah layak, lag.
- [ ] Perbarui Gambar 1 (flowchart): cabang keluarga model + kotak error analysis.
- [ ] Cek kata redaksi di EDA sebelum menetapkan stopword lapis 4.
- [ ] Uji `SMOKE = True` dulu (±5 menit) sebelum run penuh.

## 15. Rujukan tambahan untuk V4

- Blei, D. M., & Lafferty, J. D. (2006). Correlated topic models. *NeurIPS*.
- Chang, J., Gerrish, S., Wang, C., Boyd-Graber, J., & Blei, D. M. (2009). Reading tea leaves: How humans interpret topic models. *NeurIPS*.
- Deerwester, S., Dumais, S. T., Furnas, G. W., Landauer, T. K., & Harshman, R. (1990). Indexing by latent semantic analysis. *JASIS*, 41(6), 391–407.
- Ding, C., Li, T., & Peng, W. (2008). On the equivalence between non-negative matrix factorization and probabilistic latent semantic indexing. *Computational Statistics & Data Analysis*, 52(8), 3913–3927.
- Gaussier, E., & Goutte, C. (2005). Relation between PLSA and NMF and implications. *SIGIR*.
- Hofmann, T. (1999). Probabilistic latent semantic indexing. *SIGIR*.

Rujukan lain (LDA, NMF, BERTopic, CombinedTM, NPMI, TQ, Spearman, BH, agenda-setting) sama dengan `RANCANGAN_NOTEBOOK.md`. Periksa ulang detail bibliografi sebelum dimasukkan ke naskah.
