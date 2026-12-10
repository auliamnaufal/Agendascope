# Catatan Proyek UAS NLP

## 1. Identitas kelompok

| Item | Isi |
|---|---|
| Nomor kelompok | Kelompok A |
| Mata kuliah | Natural Language Processing (UAS), Semester 5, 2026 |
| Program studi | Teknologi Sains Data, Fakultas Teknologi Maju dan Multidisiplin, Universitas Airlangga |
| Judul proyek | Kesesuaian Agenda Lima Portal Berita Teknologi Indonesia dengan Minat Pencarian Google Trends |

| No | Nama anggota | NIM |
|---|---|---|
| 1 | Permata Nabila Balqis | 164231109 |
| 2 | Erin Josephine Manik | 164241039 |
| 3 | Veronika Rizki Kinanthi Arta S | 164241059 |
| 4 | Fakhrina Maulidah | 164241064 |
| 5 | Muhammad Naufal Aulia | 164241069 |

## 2. Ringkasan proyek

Kami memakai topic modelling untuk menemukan topik pada artikel teknologi dari lima portal berita Indonesia. Kami lalu membandingkan porsi topik tiap portal dengan minat pencarian di Google Trends.

Tiga pertanyaan penelitian:

| Kode | Pertanyaan |
|---|---|
| RQ1 | Topik teknologi apa yang mendominasi tiap portal? |
| RQ2 | Model mana yang menghasilkan topik paling koheren dan paling beragam? |
| RQ3 | Seberapa sejalan porsi topik tiap portal dengan minat pencarian publik? |

Kode utama ada di satu notebook: `uas-topic-modelling-revisi.ipynb` (versi 4). Notebook ini berisi semua keluaran sel. Label topik dari tim ada di `data_final/labeling_sheet.csv`.

## 3. Dataset

Setiap portal punya satu dataset di Kaggle. Kolom wajib: `date`, `link`, `title`, `text`, `source`. Data mentah mencakup 1 Januari sampai 21 November 2026. Analisis memakai 1 Januari sampai 16 November 2026, yaitu rentang yang dimiliki semua portal.

| Portal | Berkas yang dicari notebook | Jumlah artikel mentah | Dataset Kaggle |
|---|---|---|---|
| CNBC Indonesia | `cnbc.csv` | 6.280 | https://www.kaggle.com/datasets/naufalaulia/cnbc-tech-scraping |
| Liputan6 | `liputan6.csv` | 3.907 | https://www.kaggle.com/datasets/veronikarizki/data-liputan6 |
| detikInet | `detikinet_2026_01_01_sd_11_15.csv` | 5.571 | https://www.kaggle.com/datasets/permatanabila/dataset-detik |
| Kompas | `kompas.csv` | 6.862 | https://www.kaggle.com/datasets/erinjosephine/dataset-topic-modelling-group-a |
| Suara | `suara.csv` | 6.046 | https://www.kaggle.com/datasets/fakhrinamaulidah/dataset-suara-com |

Data Google Trends ada di dataset Kaggle terpisah:

| Dataset | Link |
|---|---|
| Google Trends (30 istilah teknologi) | https://www.kaggle.com/datasets/erinjosephine/google-trend-tm/data |

Salinan berkas yang sama ada di repositori ini:

| Berkas | Isi |
|---|---|
| `data_final/trends.csv` | Minat bulanan untuk 30 istilah teknologi |
| `data_final/trends_weekly_aligned.csv` | Minat mingguan untuk 30 istilah (47 pekan) |
| `google_trend/trends_raw/` | Unduhan mentah per batch |
| `google_trend/trends_meta.json`, `trends_anchor_qc.csv`, `trends_fetch_log.csv` | Catatan cara unduh dan kontrol kualitas |

Skrip `scrape_cnbc.py` mengumpulkan artikel CNBC Indonesia. Teks berita adalah milik masing-masing portal. Repositori ini tidak berisi teks mentah.

## 4. Alur data mining

| Tahap | Bagian notebook | Isi |
|---|---|---|
| 1. Muat data | §2 | Baca lima berkas CSV. Periksa kolom. |
| 2. Pembersihan | §3 | Hapus duplikat dan artikel kurang dari 600 karakter. Potong ke jendela waktu. 28.666 artikel mentah menjadi 28.271 artikel bersih. |
| 3. Penyeimbangan | §4 | Stratified undersampling per bulan (seed 42). Hasil: 3.907 artikel per portal, 19.535 artikel total. |
| 4. Tokenisasi | §5 | Pecah teks menjadi token. Buang stopword (848 kata). Tidak memakai stemming. |
| 5. Ekstraksi fitur | §7 | Bag-of-Words, TF-IDF, dan embedding dokumen `BAAI/bge-m3`. |
| 6. Topic modelling dan tuning | §7 | 7 model, 10 konfigurasi per model per portal, 350 konfigurasi total. |
| 7. Evaluasi | §8 | NPMI, u_mass, diversity, TQ, perplexity, dan 3 seed. |
| 8. Ekspor, error analysis, analisis linguistik | §9, §9b, §9c | Simpan hasil. Analisis kesalahan model. |
| 9. Kesesuaian agenda | §10 | Korelasi Spearman antara porsi topik dan Google Trends. |

Tujuh model yang dibandingkan:

| Keluarga | Model |
|---|---|
| Aljabar | LSA, NMF |
| Probabilistik | PLSA, LDA |
| Neural | BERTopic |
| Hybrid | CombinedTM, BERTopic-KMeans |

Ukuran yang dipakai:

| Ukuran | Arti |
|---|---|
| NPMI | Koherensi kata kunci topik. Semakin tinggi, semakin baik. |
| Diversity | Proporsi kata kunci yang unik antar topik. |
| TQ | Kualitas topik = NPMI × diversity. Kami memilih konfigurasi dengan TQ tertinggi. |
| ρ | Korelasi Spearman antara porsi topik dan minat Trends. |
| ρΔ | Korelasi Spearman antara perubahan antarperiode. Ukuran ini menyaring tren bersama. |
| Koreksi BH | Koreksi Benjamini–Hochberg untuk banyak uji. |
| Kendall W | Kesepakatan urutan portal antar model. |

## 5. Library yang digunakan

Notebook berjalan di Kaggle. Kaggle sudah memasang sebagian besar library. Sel §0 memasang `bertopic`, `umap-learn`, `sentence-transformers`, `wordcloud`, dan `Sastrawi` bila belum ada. Notebook tidak mencatat nomor versi.

| Library | Fungsi |
|---|---|
| `pandas`, `numpy` | Mengolah tabel dan angka |
| `scipy` | Korelasi Spearman, uji t, matriks sparse |
| `scikit-learn` | `CountVectorizer`, `TfidfVectorizer`, `TruncatedSVD` (LSA), `NMF`, `LatentDirichletAllocation` (LDA), `KMeans`, `HDBSCAN`, `adjusted_rand_score`, `normalized_mutual_info_score` |
| `bertopic` | Model BERTopic |
| `umap-learn` | Pengurangan dimensi embedding |
| `sentence-transformers` | Embedding dokumen dengan `BAAI/bge-m3` |
| `torch` | Pelatihan CombinedTM dan akselerasi GPU |
| `nltk` | Daftar stopword bahasa Indonesia |
| `Sastrawi` | Stemmer bahasa Indonesia. Hanya untuk analisis linguistik (§9c), bukan untuk model |
| `matplotlib`, `wordcloud` | Grafik dan wordcloud |
| `pyarrow` | Menyimpan korpus dalam format parquet |

Library standar Python: `re`, `os`, `json`, `glob`, `itertools`, `hashlib`, `collections`, `dataclasses`, `urllib.parse`, `warnings`, `time`.

## 6. Tata cara penggunaan

### 6.1 Jalankan notebook di Kaggle

Syarat: akun Kaggle, GPU aktif, dan Internet aktif (untuk mengunduh `bge-m3` dan paket).

1. Buat notebook Kaggle baru.
2. Impor `uas-topic-modelling-revisi.ipynb` dari repositori ini.
3. Tambahkan lima dataset portal dan dataset Google Trends dari bagian 3 lewat **Add Input**.
4. Pastikan dataset Google Trends berisi `trends.csv` dan `trends_weekly_aligned.csv`. Notebook berhenti dengan pesan galat bila `trends.csv` tidak ada.
5. Aktifkan akselerator GPU.
6. Jalankan semua sel dari atas ke bawah.
7. Unduh hasil dari `/kaggle/working`: semua berkas `.csv`, `stopwords_id.txt`, folder `figures/`, dan folder `demo_model/`.

Catatan:
- Untuk uji cepat, ubah `SMOKE = False` menjadi `SMOKE = True` di sel §1. Notebook lalu memakai grid kecil.
- Seed utama adalah 42. Notebook juga melatih ulang dengan seed 7 dan 2026.
- Notebook menyimpan embedding di `emb_*.npy`. Jangan hapus berkas ini bila Anda mau menjalankan ulang sel yang sama.
- Notebook mencari berkas dengan nama dari tabel di bagian 3. Jangan ubah nama berkas.

### 6.2 Beri label topik

Notebook menulis `labeling_sheet.csv` dengan kolom `label` kosong. Tim mengisi kolom ini.

1. Buka `labeling_sheet.csv`.
2. Baca 10 kata kunci dan 5 judul contoh tiap topik.
3. Isi kolom `label` dengan nama topik yang singkat.
4. Tambahkan kolom `keterangan`. Isi dengan `Certain` atau `Likely`, lalu alasannya.
5. Simpan berkas sebagai `data_final/labeling_sheet.csv`.
6. Untuk wordcloud berlabel, isi `TOPIC_LABELS` di sel §8 dengan label ini.

`data_final/labeling_sheet.csv` berisi label terbaru tim: 412 label (329 `Certain`, 83 `Likely`).

### 6.3 Baca hasil tanpa menjalankan ulang

Semua hasil notebook ada di `data_final/`. Baca `data_final/README.md` untuk arti tiap berkas dan tiap kolom. Notebook `uas-topic-modelling-revisi.ipynb` juga menyimpan semua tabel dan gambar di keluaran selnya.

## 7. Hasil utama

| Hasil | Nilai |
|---|---|
| Artikel dianalisis | 19.535 (3.907 per portal) |
| Model akhir | 35 (7 model × 5 portal), 412 topik |
| TQ rata-rata 3 seed | NMF 0,317 · BERTopic 0,287 · CombinedTM 0,255 · BERTopic-KMeans 0,250 · LSA 0,181 · LDA 0,180 · PLSA 0,174 |
| Model utama | NMF (TQ tertinggi) |
| Portal dengan pemenang jelas | NMF unggul di CNBC, detikInet, dan Suara. Kompas dan Liputan6 tidak dapat dibedakan. |
| Istilah Trends yang layak diuji | 21 dari 30 |
| Uji agenda mingguan (lag 0) | 175 uji. 24 signifikan pada ρ, 3 pada ρΔ, 0 selaras kuat, 2 berlawanan arah |
| Kesepakatan urutan portal | Kendall W = 0,37 (rendah) |

## 8. Batasan

- ρ menunjukkan kecenderungan. ρ tidak membuktikan sebab-akibat.
- Tidak ada pasangan portal–istilah yang selaras kuat pada uji mingguan.
- Urutan portal berubah menurut model. Jangan baca urutan itu sebagai peringkat.
- Pemetaan topik ke istilah Trends otomatis. Manusia belum memeriksanya.
- Seed 3 kali hanya menguji TQ.
- Perplexity CombinedTM tidak valid. Embedding dokumen utuh ikut masuk saat penilaian.
- Pekan pertama dan terakhir tidak penuh.
- Lembar penilaian manusia di `data_final/manual_checks/` masih kosong.

## 9. Isi repositori

| Jalur | Isi |
|---|---|
| `uas-topic-modelling-revisi.ipynb` | Notebook utama (versi 4) dengan keluaran sel |
| `data_final/` | Hasil notebook dan label tim (`labeling_sheet.csv`). Lihat `data_final/README.md` |
| `google_trend/` | Unduhan mentah Google Trends dan catatan kontrol kualitas |
| `scrape_cnbc.py` | Skrip pengumpul artikel CNBC Indonesia |
| `web/`, `.github/` | Dasbor (tambahan, lihat bagian 10) |

## 10. Dasbor (tambahan)

Dasbor menampilkan hasil notebook di peramban. Dasbor tidak mengubah hasil analisis.

Alamat: https://auliamnaufal.github.io/Agendascope/

Untuk menjalankan dasbor di komputer sendiri (syarat: Python 3):

1. Jalankan `python3 web/build.py`. Perintah ini membaca `data_final/` dan menulis `web/index.html`.
2. Jalankan `python3 -m http.server 8000 --directory web`.
3. Buka http://localhost:8000.

Halaman "Coba artikel" memuat model NMF dari `web/demo_model/` (sekitar 9 MB). Peramban hanya memuat berkas ini lewat server. Bila Anda membuka `index.html` langsung dari disk, halaman itu memakai pencocokan kata kunci yang lebih kasar.
