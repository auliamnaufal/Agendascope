# Penjelasan Output Notebook `uas-topic-modelling` — Version 3

**Notebook:** https://www.kaggle.com/code/erinjosephine/uas-topic-modelling?scriptVersionId=372712619
**Nama versi:** "EDA + 12 topik BERTopic + visualisasi"
**Status run:** sukses, 1.521,9 detik (±25 menit), GPU T4 x2
**Rencana acuan:** `RENCANA_UAS_6_SUMBER.md`

Dokumen ini menjelaskan output notebook dari sel pertama sampai terakhir: apa yang dikerjakan tiap bagian, angka yang keluar, cara membacanya, dan apa artinya untuk laporan. Bagian **Catatan** di tiap section berisi hal yang perlu ditulis di batasan penelitian atau diperbaiki.

---

## Ringkasan singkat

| Aspek | Hasil |
|---|---|
| Portal | 5: Kompas, CNBC Indonesia, detikInet, Suara, Liputan6 (rubrik teknologi) |
| Jendela waktu efektif | 1 Januari – 16 November 2026 (11 bulan, November parsial) |
| Dokumen per portal setelah penyeimbangan | **3.907** (mengikuti Liputan6, portal terkecil) |
| Model | LDA, NMF, BERTopic, masing-masing **12 topik** di setiap portal (15 model) |
| Model paling konsisten | **NMF**: u_mass terbaik di 4 dari 5 portal, diversity terbaik di 4 dari 5 portal, tanpa outlier |
| Kesesuaian agenda (rata-rata ρ, 3 model) | detik +0,14 · Liputan6 +0,13 · Kompas +0,09 · CNBC +0,01 · Suara −0,05 |
| Topik signifikan (q < 0,05) | **3 dari 94** topik yang punya ρ |
| Temuan paling kuat | Topik **AI** berkorelasi positif dengan minat pencarian "ai" di **kelima** portal (ρ maks 0,33–0,78) |

**Kesimpulan sementara:** urutan portal sudah terlihat (detik dan Liputan6 paling sejalan, Suara paling tidak sejalan), tetapi selisihnya kecil dan hampir tidak ada yang signifikan secara statistik dengan 11 titik bulanan. Laporan harus menyebutnya sebagai **kecenderungan**, bukan bukti.

---

## 0. Paket dan kode pipeline

**Yang dikerjakan**
- Memasang paket yang belum ada di Kaggle (`bertopic`; `umap-learn`, `sentence-transformers`, dan `wordcloud` sudah tersedia).
- Mendefinisikan 12 modul kode (`config`, `loading`, `cleaning`, `corpus`, `balance`, `tokens`, `classic`, `neural`, `evaluation`, `export`, `agenda`, `viz`). Semua modul diuji dengan pytest di laptop (38 tes lulus) sebelum dijalankan di Kaggle.
- Menyusun daftar stopword: NLTK `indonesian` ditambah istilah berita/portal, nama hari/bulan, kata fungsi Inggris, dan `kompastekno`, `salah`, `memiliki`, `wib`. Totalnya **820 kata**, menjadi **842** setelah varian tanpa tanda hubung ditambahkan (`berkali-kali` → `berkalikali`).

## 1. Pengaturan run

`SMOKE = False` (run penuh), `K = 12`, seed 42, output ke `/kaggle/working`.

## 2. Muat dan validasi data

| Portal | Berkas | Baris | Tanggal awal | Tanggal akhir |
|---|---|---|---|---|
| kompas | `kompas.csv` | 6.862 | 2026-01-01 | 2026-11-21 |
| cnbc | `cnbc.csv` | 6.280 | 2026-01-01 | 2026-11-21 |
| suara | `suara.csv` | 6.046 | 2026-01-01 | 2026-11-21 |
| detik | `detikinet_2026_01_01_sd_11_15.csv` | 5.571 | 2026-01-01 | 2026-11-16 |
| liputan6 | `liputan6.csv` | 3.907 | 2026-01-01 | 2026-11-16 |

Kelima berkas ditemukan dan lolos validasi skema `date,link,title,text,source`.

## 3. Pembersihan, duplikat, filter panjang, jendela waktu

**Yang dikerjakan:** boilerplate dibuang (aturan umum + aturan per portal), duplikat dibuang berdasarkan ID URL lalu judul yang dinormalisasi, teks < 600 karakter dibuang, dan hanya artikel dalam **irisan** rentang tanggal semua portal yang dipertahankan.

**Jendela efektif: 2026-01-01 s.d. 2026-11-16.** Batas akhirnya ditentukan oleh detik dan Liputan6.

| Portal | Mentah | Dup. ID | Dup. judul | Pendek | Di luar jendela | **Bersih** |
|---|---|---|---|---|---|---|
| kompas | 6.862 | 0 | 0 | 0 | 119 | **6.743** |
| cnbc | 6.280 | 0 | 0 | 1 | 103 | **6.176** |
| suara | 6.046 | 0 | 1 | 1 | 110 | **5.934** |
| detik | 5.571 | 0 | 39 | 21 | 0 | **5.511** |
| liputan6 | 3.907 | 0 | 0 | 0 | 0 | **3.907** |

**Cara membaca**
- Tidak ada duplikat ID di portal mana pun; scraping tiap orang sudah bersih dari URL ganda.
- Detik paling banyak dibuang karena isinya: 39 judul kembar (artikel yang diterbitkan ulang dengan URL berbeda) dan 21 teks terlalu pendek.
- Kompas, CNBC, dan Suara masing-masing kehilangan ±110 artikel dari tanggal **17–21 November**, karena detik dan Liputan6 berhenti tanggal 16.

Notebook juga mencetak **2 contoh artikel per portal** setelah dibersihkan. Semua contoh sudah dimulai langsung dari kalimat berita, tanpa dateline atau label "Ringkasan". Dateline salah ketik `KOMPAS.comb -` yang lolos di Version 2 sudah terbuang di versi ini.

## 4. Penyeimbangan

**N per portal = 3.907.** Semua portal disubsampel ke jumlah Liputan6 dengan **strata per bulan** (seed 42), supaya pola bulanan tiap portal tetap terjaga.

Jumlah dokumen per bulan setelah penyeimbangan:

| Bulan | cnbc | detik | kompas | liputan6 | suara |
|---|---|---|---|---|---|
| 2026-01 | 385 | 344 | 327 | 395 | 510 |
| 2026-02 | 340 | 299 | 322 | 382 | 464 |
| 2026-03 | 343 | 381 | 364 | 459 | 461 |
| 2026-04 | 360 | 355 | 391 | 411 | 518 |
| 2026-05 | 327 | 387 | 350 | 368 | 404 |
| 2026-06 | 388 | 374 | 371 | 288 | 342 |
| 2026-07 | 400 | 382 | 392 | 353 | 240 |
| 2026-08 | 347 | 391 | 363 | 337 | 283 |
| 2026-09 | 400 | 386 | 392 | 355 | 313 |
| 2026-10 | 405 | 398 | 413 | 366 | 230 |
| 2026-11 | 212 | 210 | 222 | 193 | 142 |

**Catatan:** Suara tetap timpang setelah penyeimbangan (510 di Januari, 230 di Oktober), karena subsampel mempertahankan bentuk distribusi aslinya. Ini disengaja. Konsekuensinya, porsi bulanan Suara di semester kedua dihitung dari dokumen yang lebih sedikit, sehingga lebih "berisik".

## 5. Tokenisasi

Huruf kecil, tanda hubung digabung (`e-commerce` → `ecommerce`), angka murni dibuang, stopword dibuang, **tanpa stemming**. Tidak ada dokumen yang kosong setelah tokenisasi.

Rata-rata jumlah token per dokumen:

| cnbc | detik | kompas | liputan6 | suara |
|---|---|---|---|---|
| 214,5 | 246,5 | 268,8 | 333,2 | 233,8 |

Dokumen Liputan6 rata-rata 1,5× lebih panjang (dalam token) daripada CNBC.

## 6. EDA semua portal

Ada empat grafik, masing-masing dengan insight yang dihitung otomatis. Berkasnya ada di `/kaggle/working/figures/`.

### 6a. Volume artikel mentah per bulan (`eda_1_volume_bulanan.png`)

Grafik garis, satu garis per portal, memakai data sebelum dibersihkan.

- Kompas dan CNBC paling stabil, di kisaran ±520–715 artikel per bulan.
- **Suara** turun tajam: 786 di April, lalu ±330–480 setelah Juni.
- **Liputan6** konsisten paling sedikit (±290–460 per bulan).
- Semua portal turun di November karena bulannya baru terambil sampai pertengahan.

Insight otomatis dari notebook:
- detik: bulan tersepi 2026-11 (296) hanya 52% dari bulan teramai 2026-10 (568).
- liputan6: 2026-11 (193) hanya 42% dari 2026-03 (459).
- suara: 2026-11 (327) hanya 42% dari 2026-04 (786).

**Arti untuk analisis:** penurunan di November terutama karena bulannya parsial, bukan karena portal berhenti meliput. Penurunan Suara sejak Juni perlu dicek ke log scraping Suara: apakah scraper-nya ada yang terlewat, atau memang terbitannya berkurang.

### 6b. Funnel dokumen (`eda_2_funnel.png`)

Bar horizontal per portal. Hijau = dokumen bersih, abu-abu/oranye/merah = dokumen yang dibuang per alasan, garis putus-putus = N seimbang.

- Portal terkecil setelah dibersihkan adalah Liputan6 (3.907), jadi semua portal dipotong ke N = 3.907.
- Dokumen terbanyak dibuang ada di Kompas (119, semuanya karena di luar jendela waktu).
- Visual ini juga menunjukkan bahwa **34–42% artikel bersih Kompas, CNBC, dan Suara (dan 29% detik) tidak dipakai**, karena harus disamakan dengan Liputan6. Ini harga dari perbandingan yang adil antarportal.

### 6c. Panjang teks bersih (`eda_3_panjang_teks.png`)

Boxplot karakter per portal, tanpa pencilan, dengan garis batas 600 karakter.

| Portal | Median karakter |
|---|---|
| liputan6 | 3.675 |
| kompas | 3.145 |
| detik | 2.802 |
| cnbc | 2.477 |
| suara | 2.461 |

**Arti:** artikel Liputan6 rata-rata 1,5× lebih panjang dari Suara. Dokumen yang lebih panjang punya lebih banyak kata, jadi lebih mudah "menyentuh" beberapa topik sekaligus. Masukkan ini ke bagian batasan, sesuai bagian 11 rencana.

### 6d. Kata paling sering per portal (`eda_4_kata_teratas.png`)

Lima panel bar, berisi 12 kata dengan frekuensi dokumen tertinggi per portal.

- Kata yang masuk 12 besar di **semua** portal: `indonesia`, `teknologi`, `utama`.
- Kata khas tiap portal: CNBC `dunia`, `terkait`, `amerika`; detik `detikinet`, `digital`; Kompas `tersedia`; Suara `harga`, `baterai`, `hp`.
- Gambaran besarnya: **Suara paling berorientasi produk/gawai** (harga, baterai, HP), **CNBC paling global/geopolitik** (dunia, Amerika), sedangkan Kompas dan Liputan6 lebih berfokus ke pengguna dan fitur.

**Catatan:**
- **`dikutip`** muncul di ±50% dokumen CNBC dan ±35% dokumen detik. Kata ini berasal dari frasa atribusi "dikutip dari …".
- **`detikinet`** muncul di ±35% dokumen detik. Ini nama kanal, jadi termasuk boilerplate.
- Kata seperti `utama`, `resmi`, `langsung`, `tersedia`, dan `terbaru` juga bersifat generik.

Kata-kata ini sebaiknya ditambahkan ke stopword sebelum run final (lihat bagian Rekomendasi).

## 7. Modelling per portal

Ada 15 model: 5 portal × (LDA, NMF, BERTopic), semuanya dengan **12 topik**.

Waktu per langkah (detik):

| Portal | LDA | NMF | Embedding bge-m3 | BERTopic |
|---|---|---|---|---|
| cnbc | 78,5 | 9,5 | 169,2 | 100,4 |
| detik | 77,5 | 7,7 | 130,7 | 39,7 |
| kompas | 78,4 | 4,1 | 140,3 | 38,9 |
| liputan6 | 91,8 | 5,1 | 178,4 | 40,2 |
| suara | 74,0 | 8,3 | 141,4 | 40,5 |

- Embedding `bge-m3` selesai ±2–3 menit per portal. Kecepatan ini hanya mungkin di GPU. Pesan "Could not find cuda drivers" di log berasal dari TensorFlow, bukan dari PyTorch yang dipakai untuk embedding.
- BERTopic CNBC lebih lama karena proses perapatan topiknya lebih banyak.
- **Perbaikan dari Version 2:** BERTopic sekarang menghasilkan **tepat 12 topik** di semua portal. Sebelumnya hanya 11, karena outlier ikut dihitung sebagai satu topik.

## 8. Evaluasi kualitas topik

### Tabel evaluasi (`model_eval.csv`)

| Portal | Model | Topik | u_mass ↑ | Diversity ↑ | % outlier |
|---|---|---|---|---|---|
| cnbc | LDA | 12 | −1,581 | 0,842 | 0 |
| cnbc | **NMF** | 12 | **−1,372** | **0,917** | 0 |
| cnbc | BERTopic | 12 | −1,538 | 0,908 | 28,8 |
| detik | LDA | 12 | −1,533 | 0,817 | 0 |
| detik | **NMF** | 12 | **−1,247** | **0,950** | 0 |
| detik | BERTopic | 12 | −1,360 | 0,917 | 16,1 |
| kompas | LDA | 12 | −1,343 | 0,800 | 0 |
| kompas | **NMF** | 12 | **−1,134** | **0,917** | 0 |
| kompas | BERTopic | 12 | −1,425 | 0,908 | 32,6 |
| liputan6 | LDA | 12 | −1,280 | 0,750 | 0 |
| liputan6 | **NMF** | 12 | **−1,225** | **0,900** | 0 |
| liputan6 | BERTopic | 12 | −1,342 | 0,817 | 18,6 |
| suara | **LDA** | 12 | **−1,268** | 0,742 | 0 |
| suara | NMF | 12 | −1,314 | 0,867 | 0 |
| suara | **BERTopic** | 12 | −1,539 | **0,892** | 13,4 |

**Cara membaca**
- **u_mass**: makin mendekati 0, makin koheren. Nilainya **hanya bisa dibandingkan di dalam portal yang sama**, karena korpus tiap portal berbeda.
- **Diversity**: proporsi kata unik di 10 kata teratas semua topik. Nilai 1 berarti tidak ada kata yang dipakai bersama antartopik.
- **% outlier**: dokumen yang tidak dimasukkan BERTopic ke topik mana pun.

**Grafik `hasil_1_evaluasi_model.png`** menampilkan tiga panel bar (u_mass, diversity, outlier) per portal dengan warna per model.

**Insight**
- **NMF paling konsisten:** u_mass terbaik di 4 dari 5 portal (kecuali Suara, di mana LDA sedikit lebih baik) dan diversity terbaik di 4 dari 5 portal (kecuali Suara, di mana BERTopic lebih tinggi).
- **LDA** punya diversity terendah di semua portal (0,74–0,84), artinya banyak kata kunci yang dipakai bersama antartopik.
- **BERTopic** menyisihkan 13–33% dokumen sebagai outlier, paling banyak di Kompas (32,6%). Dokumen-dokumen itu tidak ikut dihitung dalam porsi topik mana pun.
- Ini menjawab **pertanyaan penelitian pendukung** (model mana yang paling mudah diberi nama): NMF menghasilkan topik yang paling terpisah dan koheren. Kestabilan antar-seed **belum diukur**, karena tiap model hanya di-fit satu kali dengan seed 42.

### Contoh topik (3 topik pertama per portal × model)

Notebook mencetak 3 topik pertama tiap model beserta jumlah dokumennya. Beberapa yang menonjol:

| Portal | Model | Topik (kata kunci teratas) |
|---|---|---|
| cnbc | NMF | harga, chip, memori, kenaikan harga, smartphone (krisis chip memori) |
| cnbc | BERTopic | ai, china, nvidia, anthropic, trump, chip (persaingan AI AS–China) |
| detik | NMF | bank mega, transmart, diskon, day sale (**advertorial promo**) |
| detik | BERTopic | bumi, iran, air, laut, peneliti (topik sains + geopolitik) |
| kompas | NMF | ai, openai, model ai, agen (AI generatif) |
| kompas | NMF | iphone, harga iphone, distributor resmi (harga iPhone) |
| liputan6 | NMF | galaxy, s26, s26 ultra, fold (peluncuran Samsung) |
| liputan6 | LDA | esports, mpl, onic, pertandingan (esports) |
| suara | NMF | gems, fc mobile, kode redeem, rank up (**kode redeem game**) |
| suara | NMF | hp, gb, ram, rp1, jutaan, infinix (HP murah) |

### Wordcloud tiga topik terbesar per portal — NMF (`hasil_2_wordcloud_nmf.png`)

NMF dipilih otomatis sebagai **model acuan**, karena paling sering memberi u_mass terbaik. Gambarnya berupa grid 5 baris (portal) × 3 kolom (topik terbesar). Ukuran kata sebanding dengan frekuensinya di dokumen topik itu.

| Portal | Topik terbesar | Topik ke-2 | Topik ke-3 |
|---|---|---|---|
| cnbc | **sains/bumi** (bumi, peneliti, air, manusia), 16% | digital Indonesia/telko (digital, layanan, telkom), 15% | keamanan siber (data, siber, penipuan, korban), 11% |
| detik | **sains/bumi** (bumi, air, wilayah, NASA), 17% | gawai (pengguna, perangkat, fitur, pro), 15% | geopolitik (iran, AS, musk, china, trump), 12% |
| kompas | **AI** (ai, openai, model, perusahaan), 22% | aplikasi/WhatsApp (aplikasi, hp, whatsapp, google), 17% | kamera ponsel (kamera, ponsel, layar, honor), 13% |
| liputan6 | **harga & baterai HP** (harga, baterai, daya, rp), 15% | digital Indonesia (digital, indonesia, data, telkom), 14% | aplikasi (aplikasi, whatsapp, google, android), 14% |
| suara | **AI & bisnis teknologi** (ai, teknologi, indonesia, digital), 20% | aplikasi/layanan (aplikasi, pengguna, layanan), 17% | HP murah (hp, kamera, harga, gb, ram), 12% |

**Insight**
- **CNBC dan detik** sama-sama punya topik terbesar **sains/alam** (bumi, peneliti, NASA). Artinya rubrik "teknologi" mereka juga memuat berita sains. Ini perlu disebut di laporan, karena istilah Trends tidak mencakup sains.
- **Kompas** paling didominasi **AI** (22% dokumen).
- **Liputan6 dan Suara** lebih berorientasi **konsumen**: harga, baterai, HP murah.
- Topik **keamanan siber** paling jelas muncul di CNBC.

## 9. Ekspor

| Berkas | Ukuran | Isi |
|---|---|---|
| `topics.csv` | 19 KB | 180 topik (15 model × 12): portal, model, topik, 10 kata kunci, jumlah dokumen |
| `doc_topics.csv` | 2,2 MB | topik tiap dokumen untuk tiap model (19.535 dokumen × 3 model) |
| `labeling_sheet.csv` | 85 KB | topik + kata kunci + 5 judul contoh + kolom `label` kosong |
| `model_eval.csv` | 1 KB | tabel evaluasi di atas |
| `funnel.csv`, `dropped_docs.csv` | — | jejak pembersihan per portal dan per dokumen |
| `portal_status.csv` | — | berkas mana yang dipakai |
| `corpus_balanced.parquet` | 35,7 MB | korpus bersih yang sudah diseimbangkan (untuk reproduksi) |
| `emb_<portal>.npy` | 16 MB/portal | cache embedding bge-m3 |
| `figures/*.png` | — | 9 grafik EDA dan hasil |

**Catatan:** `labeling_sheet.csv` seharusnya diisi **sebelum** melihat hasil ρ (aturan anti-bias, bagian 8 rencana). Karena hasil ρ sudah terlihat di versi ini, tulis di laporan kapan label diisi. Lebih aman lagi: label diisi oleh anggota yang belum melihat bagian 10.

## 10. Kesesuaian agenda dengan Google Trends

**Yang dikerjakan**
1. Memuat `trends.csv` yang **dibekukan** dari notebook Trends (30 istilah × 11 bulan, Indonesia, diunduh 22 Nov 2026).
2. Memetakan setiap topik ke **satu** istilah Trends secara mekanis, berdasarkan irisan token kata kunci. Skor < 1 berarti topik tidak dipetakan.
3. Menghitung **porsi bulanan** topik (dokumen topik / semua dokumen portal per bulan).
4. Menghitung **Spearman ρ** antara porsi bulanan dan minat pencarian bulanan istilahnya, minimal 6 bulan.
5. Mengoreksi p-value dengan **Benjamini–Hochberg** per portal × model, menghasilkan q.

### Ringkasan per portal × model (`agenda_fit_summary.csv`)

| Portal | Model | Topik terpetakan | Ber-ρ | ρ rata-rata | ρ median | Sig. (q<0,05) | 3 ρ tertinggi |
|---|---|---|---|---|---|---|---|
| cnbc | BERTopic | 7 | 7 | −0,051 | −0,209 | 0 | ai 0,75; ai 0,43; satelit −0,02 |
| cnbc | LDA | 7 | 7 | 0,062 | 0,209 | 0 | iphone 0,42; ai 0,27; keamanan siber 0,24 |
| cnbc | NMF | 7 | 7 | 0,014 | 0,032 | 0 | iphone 0,64; satelit 0,27; keamanan siber 0,13 |
| detik | BERTopic | 3 | 3 | 0,030 | 0,045 | 0 | ai 0,35; ai 0,05; whatsapp −0,30 |
| detik | LDA | 5 | 5 | **0,282** | 0,291 | 0 | ai 0,54; samsung 0,33; iphone 0,29 |
| detik | NMF | 6 | 6 | 0,118 | 0,114 | 0 | iphone 0,26; satelit 0,22; samsung 0,17 |
| kompas | BERTopic | 5 | 5 | 0,044 | 0,045 | 0 | ai 0,34; iphone 0,15; satelit 0,05 |
| kompas | LDA | 8 | 8 | 0,102 | 0,191 | **1** | **ai 0,78**; whatsapp 0,42; iphone 0,29 |
| kompas | NMF | 7 | 7 | 0,134 | 0,191 | 0 | ai 0,54; iphone 0,44; iphone 0,31 |
| liputan6 | BERTopic | 7 | 7 | 0,162 | 0,027 | 0 | samsung 0,67; ai 0,33; ai 0,31 |
| liputan6 | LDA | 8 | 8 | 0,184 | 0,214 | **1** | iphone 0,76; 5g 0,54; android 0,46 |
| liputan6 | NMF | 7 | 7 | 0,056 | 0,309 | **1** | whatsapp 0,58; iphone 0,41; samsung 0,32 |
| suara | BERTopic | 5 | 5 | −0,078 | −0,164 | 0 | ai 0,58; whatsapp 0,41; laptop −0,16 |
| suara | LDA | 6 | 6 | −0,030 | −0,232 | 0 | ai 0,65; ai 0,64; xiaomi −0,15 |
| suara | NMF | 6 | 6 | −0,050 | −0,123 | 0 | ai 0,40; samsung 0,35; whatsapp 0,12 |

**Cara membaca**
- **Terpetakan** = berapa dari 12 topik yang punya istilah Trends yang cocok. Topik sains, esports, atau promo biasanya tidak terpetakan, karena istilahnya tidak ada di daftar 30.
- **ρ** positif berarti bulan-bulan saat portal banyak memberitakan topik itu juga bulan-bulan saat publik banyak mencarinya.
- Dengan **11 bulan**, ρ harus sekitar ≥ 0,62 agar p < 0,05 untuk satu uji. Setelah koreksi BH untuk banyak topik, ambangnya lebih tinggi lagi.

### Grafik `hasil_3_rho_per_portal.png` — rata-rata ρ per portal

Bar berkelompok per portal (warna per model). Angka di atas bar adalah jumlah topik yang ber-ρ.

Insight otomatis:
- Urutan portal menurut rata-rata ρ (rata-rata atas 3 model): **detik +0,14, Liputan6 +0,13, Kompas +0,09, CNBC +0,01, Suara −0,05.**
- Topik signifikan setelah koreksi BH: **3 dari 94**. Dengan ±11 bulan, perbedaan antarportal **belum bisa disebut nyata secara statistik**.

### Grafik `hasil_4_rho_heatmap.png` — ρ tertinggi per portal × istilah

Heatmap merah–biru. Setiap sel berisi ρ **tertinggi** dari semua topik (dan semua model) yang terpetakan ke istilah itu di portal itu. Sel kosong berarti tidak ada topik yang terpetakan.

| Istilah | cnbc | detik | kompas | liputan6 | suara |
|---|---|---|---|---|---|
| **ai** | 0,75 | 0,54 | **0,78** | 0,33 | 0,65 |
| **iphone** | 0,64 | 0,29 | 0,44 | **0,76** | −0,31 |
| whatsapp | −0,34 | −0,30 | 0,42 | 0,58 | 0,41 |
| samsung | −0,35 | 0,33 | 0,19 | 0,67 | 0,35 |
| 5g | — | 0,12 | — | 0,54 | −0,55 |
| laptop | — | — | — | −0,72 | −0,16 |

(Istilah lain yang muncul hanya di satu-dua portal: xiaomi, satelit, keamanan siber, internet, data pribadi, chatgpt, android, mobil listrik, robot, wifi.)

**Insight**
- **AI adalah satu-satunya istilah yang ρ-nya positif di kelima portal** (0,33–0,78). Naik-turunnya pemberitaan AI sejalan dengan minat publik di semua media. Ini temuan paling kuat dan paling aman untuk disampaikan.
- ρ tertinggi secara keseluruhan: **Kompas / LDA topik 2 → "ai"** (ρ = 0,78, q = 0,036). Ini satu dari tiga topik yang signifikan. Dua lainnya ada di **Liputan6 LDA** dan **Liputan6 NMF** (lihat kolom `q_bh` di `topic_term_mapping_rho.csv`).
- **iPhone** sejalan di 4 portal, tetapi **berlawanan di Suara** (−0,31).
- Cakupan istilah Trends per portal: CNBC 9, Kompas 9, Liputan6 8, detik 7, Suara 7 istilah.
- **Catatan baca:** nilai "ρ tertinggi" bisa negatif kalau semua topik untuk istilah itu negatif, misalnya laptop di Liputan6 (−0,72). Artinya pemberitaan laptop di Liputan6 justru turun saat pencarian "laptop" naik.

### Grafik `hasil_5_tren_nmf.png` — porsi topik vs Trends

Satu panel per portal, untuk model acuan (NMF). Ada 3 topik dengan ρ tertinggi. Garis tebal adalah porsi bulanan topik, garis putus-putus adalah minat Google Trends untuk istilahnya. Keduanya di-z-score supaya bisa ditumpuk dalam satu skala.

**Cara membaca:** semakin mirip naik-turun garis tebal dan garis putus-putus yang berwarna sama, semakin tinggi ρ-nya. Grafik ini bagus untuk ditaruh di laporan sebagai contoh visual "kesesuaian agenda" (misalnya topik iPhone di CNBC, ρ 0,64).

### Masalah di pemetaan topik → istilah

Aturan pemetaan mekanis cukup satu token yang cocok. Akibatnya ada pemetaan yang tidak masuk akal:

| Portal / model / topik | Kata kunci topik | Dipetakan ke | Seharusnya |
|---|---|---|---|
| cnbc / BERTopic / t9 | iran, serangan, israel, perang, drone, …, internet | `internet` | tidak dipetakan (topik perang) |
| cnbc / BERTopic / t4 | gempa, bumi, tsunami, matahari, **satelit**, planet | `satelit` | tidak dipetakan (topik kebencanaan/sains) |
| cnbc / LDA / t7 | **data**, listrik, center, **data center**, energi | `data pribadi` | tidak dipetakan (topik pusat data/energi) |

Pemetaan yang meleset seperti ini menurunkan atau mengacak ρ rata-rata. Rencana bagian 8 melarang aturan diubah setelah hasil terlihat. Kalau tim memutuskan menaikkan skor minimum (misalnya **≥ 2** atau wajib cocok di 3 kata teratas), perubahan itu **harus ditulis di laporan** sebagai revisi metode, lalu seluruh analisis dijalankan ulang.

---

## Jawaban sementara pertanyaan penelitian

**RQ utama — portal mana yang agendanya paling sejalan dengan minat pencarian publik?**
detik (+0,14) dan Liputan6 (+0,13) paling sejalan, disusul Kompas (+0,09). CNBC (+0,01) netral, dan Suara (−0,05) paling tidak sejalan. Namun hanya 3 dari 94 topik yang signifikan, jadi **urutan ini adalah kecenderungan, bukan bukti**. Yang bisa dikatakan dengan lebih yakin: **pemberitaan AI mengikuti minat publik di semua portal**.

**RQ pendukung — model mana yang topiknya paling mudah diberi nama?**
**NMF**: koherensi dan diversity terbaik di 4 dari 5 portal, tanpa outlier, dan kata kuncinya spesifik (bigram seperti `galaxy s26`, `kode redeem`, `harga iphone`). BERTopic menghasilkan topik yang bagus tetapi membuang 13–33% dokumen. LDA kata kuncinya paling banyak tumpang tindih. **Kestabilan antar-seed belum diuji.**

## Batasan yang perlu ditulis di laporan

1. Hanya **11 titik bulanan**, dan November parsial (16 hari). Kekuatan uji statistiknya rendah.
2. Trends mengukur **minat pencarian**, bukan kepentingan publik. Pemberitaan juga bisa mendahului pencarian, sementara korelasi di sini dihitung di bulan yang sama.
3. Tiga istilah Trends (`kecerdasan buatan`, `keamanan siber`, `kripto`) bernilai ~0 di semua bulan karena masalah skala batch, jadi topik yang dipetakan ke istilah itu tidak punya ρ.
4. Rubrik "teknologi" CNBC dan detik juga memuat **sains**, Suara memuat **kode redeem game**, dan detik memuat **advertorial**. Jadi "agenda teknologi" tiap portal tidak benar-benar setara.
5. Panjang artikel berbeda antarportal (median 2.461–3.675 karakter). Penyeimbangan jumlah dokumen tidak menyamakan jumlah token.
6. Penyeimbangan ke N = 3.907 membuang 34–42% artikel bersih Kompas, CNBC, dan Suara (29% detik).
7. Pemetaan topik → istilah bersifat mekanis dan kadang meleset (lihat tabel di bagian 10).

## Rekomendasi sebelum run final

1. **Tambah stopword** `dikutip`, `detikinet`, `utama`, `resmi`, `langsung`, `tersedia`, `terbaru`. Ini boilerplate atau kata generik yang mendominasi daftar kata teratas.
2. **Putuskan aturan pemetaan** (tetap skor ≥ 1 atau dinaikkan). Bekukan, tulis di laporan, lalu jalankan ulang.
3. **Isi `labeling_sheet.csv`** untuk model NMF (model acuan), oleh anggota per portal.
4. Opsional: uji kestabilan dengan 3 seed untuk NMF dan BERTopic, untuk menjawab bagian "paling stabil" di RQ pendukung.
5. Opsional: setelah 30 November, unduh ulang Trends dan scraping November supaya bulan terakhir lengkap.
