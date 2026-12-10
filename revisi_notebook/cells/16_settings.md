## 1. Pengaturan run

`SMOKE = True` hanya untuk uji cepat (300 dokumen/portal, grid kecil). Run resmi memakai `SMOKE = False`.

**Grid hyperparameter** (lihat `TUNING_GRID` di modul config):

| Keluarga | Model | Hyperparameter 1 | Hyperparameter 2 | Konfigurasi |
|---|---|---|---|---|
| Aljabar | LSA | *k* ∈ {8, 10, 12, 15, 20} | matriks input ∈ {TF-IDF, Count} | 10 |
| Aljabar | NMF | *k* | fungsi galat β ∈ {Frobenius, Kullback–Leibler} | 10 |
| Probabilistik | PLSA | *k* | *tempering* EM β ∈ {1,0 (EM biasa), 0,9 (tempered EM)} | 10 |
| Probabilistik | LDA | *k* | prior dokumen-topik α ∈ {1/k, 0,1} | 10 |
| Neural | BERTopic (HDBSCAN) | `n_neighbors` UMAP ∈ {15, 30} | `min_cluster_size` ∈ {10, 15, 30, 50, 80}; *k* ditentukan HDBSCAN (maks. 20) | 10 |
| Hybrid | CombinedTM | *k* | lebar lapisan encoder ∈ {100, 200} | 10 |
| Hybrid | BERTopic-KMeans | *k* | `n_neighbors` UMAP ∈ {15, 30} | 10 |

Setelan pelatihan:
- CombinedTM: 80 epoch, Adam lr 0,002, dropout 0,2.
- PLSA: maksimal 100 iterasi EM, berhenti lebih awal bila log-likelihood berubah < 0,001%.
- LDA: 30 iterasi *batch* variational Bayes.

**Anggaran tuning sama untuk semua model: 10 konfigurasi per portal.** Dengan begitu tidak ada model yang diuntungkan karena dicoba lebih banyak.

**Pemilihan konfigurasi.** Konfigurasi terbaik dipilih **per portal dan per model** dengan *topic quality* TQ = NPMI × diversity (Dieng dkk., 2020). TQ dipakai, bukan koherensi saja, karena koherensi tinggi bisa dicapai dengan topik yang saling mengulang kata yang sama.

**Aturan tolak** (baru di V4). Konfigurasi yang degeneratif tidak boleh terpilih walau TQ-nya tinggi, yaitu bila:
- satu topik berisi lebih dari **50%** dokumen, atau
- jumlah topiknya kurang dari **5**.

Aturan ini ditetapkan dari run v3. Di sana BERTopic Kompas terpilih dengan hanya 5 topik, dan satu topiknya memuat 3.506 dari 3.907 dokumen (90%). Konfigurasi seperti itu menaikkan diversity, tetapi tidak berguna sebagai peta topik.

**Urutan analisis.** Kriteria TQ dan aturan tolak **ditetapkan sebelum** analisis Google Trends dijalankan, sehingga pemilihan model tidak dipengaruhi besar-kecilnya korelasi dengan Trends. Setelah tuning, konfigurasi terbaik setiap model stokastik dilatih ulang dengan seed 42, 7, dan 2026 untuk mengukur kestabilannya. LSA (SVD arpack) dan NMF (NNDSVDa) deterministik, jadi cukup satu run.
