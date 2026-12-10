# Catatan Proyek UAS NLP

## 1. Identitas kelompok

| Item | Isi |
|---|---|
| Nomor kelompok | Kelompok A |
| Mata kuliah | Natural Language Processing (UAS), Semester 5, 2026 |
| Program studi | Teknologi Sains Data, Fakultas Teknologi Maju dan Multidisiplin, Universitas Airlangga |
| Judul proyek | Kesesuaian Agenda Lima Portal Berita Teknologi Indonesia dengan Minat Pencarian Google Trends |
| Dasbor | https://auliamnaufal.github.io/uas-nlp-agenda-teknologi/ |

Anggota kelompok:

| No | Nama | NIM |
|---|---|---|
| 1 | Permata Nabila Balqis | 164231109 |
| 2 | Erin Josephine Manik | 164241039 |
| 3 | Veronika Rizki Kinanthi Arta S | 164241059 |
| 4 | Fakhrina Maulidah | 164241064 |
| 5 | Muhammad Naufal Aulia | 164241069 |

Ringkasan proyek: Kami membandingkan tujuh model topik pada 19.535 artikel teknologi. Artikel berasal dari Kompas, CNBC Indonesia, detikInet, Suara, dan Liputan6 (1 Jan–16 Nov 2026). Kami lalu mengukur kesesuaian topik tiap portal dengan minat pencarian Google Trends. Ukuran yang dipakai adalah korelasi Spearman (ρ dan ρΔ) per pekan.

## 2. Library yang digunakan

Semua library bukan bawaan Python berasal dari PyPI. Notebook dijalankan di Kaggle (GPU T4). Kaggle sudah memasang sebagian besar library. Sel pertama notebook memasang `bertopic` dan `Sastrawi`.

### Notebook (`uas-topic-modelling-revisi.ipynb`)

| Library | Fungsi |
|---|---|
| `pandas`, `numpy` | Mengolah tabel dan angka |
| `scipy` | Korelasi Spearman (`spearmanr`), uji t, matriks sparse |
| `scikit-learn` | `CountVectorizer`, `TfidfVectorizer`, `TruncatedSVD` (LSA), `NMF`, `LatentDirichletAllocation`, `KMeans`, `HDBSCAN`, `adjusted_rand_score`, `normalized_mutual_info_score` |
| `bertopic` | Model BERTopic |
| `umap-learn` | Pengurangan dimensi embedding (`UMAP`) |
| `sentence-transformers` | Embedding dokumen dengan model `BAAI/bge-m3` |
| `torch` | Pelatihan CombinedTM dan PLSA, dan akselerasi GPU |
| `nltk` | Daftar stopword bahasa Indonesia |
| `Sastrawi` | Stemmer bahasa Indonesia. Hanya untuk analisis morfologi, bukan untuk model |
| `matplotlib`, `wordcloud` | Grafik dan wordcloud |
| `pyarrow` | Menyimpan korpus dalam format parquet |

Library standar Python yang dipakai: `re`, `os`, `json`, `glob`, `itertools`, `hashlib`, `collections`, `dataclasses`, `urllib.parse`, `warnings`, `time`.

### Dasbor (`web/`)

| Komponen | Keterangan |
|---|---|
| `web/build.py` | Python 3 saja. Tidak perlu library tambahan |
| `web/template.html` | JavaScript dan CSS murni. Tidak memakai CDN atau framework |

## 3. Tata cara penggunaan

### 3.1 Buka dasbor

1. Buka https://auliamnaufal.github.io/uas-nlp-agenda-teknologi/ di peramban.
2. Pilih halaman dari menu atas: Ringkasan, Isi berita, Minat publik, Coba artikel, Cara kerja.
3. Pada halaman "Coba artikel", tempel teks berita lalu klik "Cek kecocokan".

### 3.2 Jalankan dasbor di komputer sendiri

Syarat: Python 3.

1. Kloning repositori:
   ```bash
   git clone https://github.com/auliamnaufal/uas-nlp-agenda-teknologi.git
   cd uas-nlp-agenda-teknologi
   ```
2. Bangun ulang dasbor dari data:
   ```bash
   python3 web/build.py
   ```
   Perintah ini membaca `data_final/` dan menulis `web/index.html`.
3. Jalankan server lokal:
   ```bash
   python3 -m http.server 8000 --directory web
   ```
4. Buka http://localhost:8000 di peramban.

Catatan: Halaman "Coba artikel" memuat model NMF dari `web/demo_model/` (±9 MB). Peramban hanya dapat memuat berkas ini lewat server. Jika Anda membuka `index.html` langsung dari disk, halaman itu memakai pencocokan kata kunci yang lebih kasar.

### 3.3 Ubah label atau kategori topik

1. Buka `data_final/labeling_sheet.csv`. Ubah kolom `label` atau `keterangan`.
2. Buka `data_final/topic_categories.csv`. Ubah kolom `kategori`. Ubah kolom `sumber` dari `otomatis` menjadi `tim`.
3. Jalankan `python3 web/build.py`.

`build.py` menolak kategori di luar 11 tema tetap. Pesan galat menampilkan daftar pilihan.

### 3.4 Jalankan ulang model (Kaggle)

Syarat: akun Kaggle, GPU T4, dan Internet aktif.

1. Buat notebook Kaggle baru. Impor `uas-topic-modelling-revisi.ipynb`.
2. Tambahkan dataset korpus mentah. Korpus tidak ada di repositori. Nama berkas yang dicari notebook:
   `kompas.csv`, `cnbc.csv`, `suara.csv`, `detik*.csv`, `liputan6*.csv`.
   Kolom wajib: `date`, `link`, `title`, `text`, `source`.
3. Tambahkan dataset Google Trends. Salin berkas dari `google_trend/`: `trends.csv` dan `trends_weekly_aligned.csv`.
4. Aktifkan akselerator GPU T4 dan Internet.
5. Jalankan semua sel dari atas ke bawah. Waktu proses kira-kira 2 jam.
6. Unduh hasil dari `/kaggle/working`: berkas `.csv` dan folder `demo_model/`.
7. Salin berkas `.csv` ke `data_final/`. Salin `demo_model/` ke `web/demo_model/`.
8. Isi kolom `label` di `data_final/labeling_sheet.csv`.
9. Jalankan `python3 web/build.py`.

Notebook menyimpan embedding di `emb_*.npy`. Jika Anda menjalankan ulang sel yang sama, notebook memakai embedding tersimpan dan tidak menghitungnya lagi.

### 3.5 Isi repositori

| Jalur | Isi |
|---|---|
| `uas-topic-modelling-revisi.ipynb` | Pipeline versi 4: pembersihan, penyeimbangan, 7 model, tuning, 3 seed, evaluasi, analisis kesesuaian agenda |
| `uas-topic-modelling.ipynb` | Notebook versi 3 (arsip) |
| `web/` | Dasbor: `build.py`, `template.html`, `index.html`, `demo_model/` |
| `data_final/` | Data hasil model dan label tim. Lihat `data_final/README.md` |
| `google_trend/` | Data Google Trends dan bukti unduhan |
| `paper/` | Naskah versi 3 (belum diperbarui ke versi 4) |
| `data/`, `results/` | Tidak diunggah (korpus mentah, embedding, keluaran mentah) |

## 4. Batasan

- ρ menunjukkan kecenderungan. ρ tidak membuktikan sebab-akibat.
- Tidak ada pasangan portal–tema yang selaras kuat pada uji mingguan (0 dari 175 uji).
- Urutan portal berubah menurut model (Kendall W = 0,37). Jangan baca urutan itu sebagai peringkat.
- Pemetaan topik ke istilah Trends bersifat otomatis. Manusia belum memeriksanya.
- Lembar penilaian manusia di `data_final/manual_checks/` masih kosong.

Teks berita adalah milik masing-masing portal. Repositori ini hanya berisi data turunan (label, topik, agregat). Repositori ini tidak berisi korpus mentah.
