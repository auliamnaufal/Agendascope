## 1. Pengaturan run

`SMOKE = True` hanya untuk uji cepat (300 dokumen/portal, grid kecil). Run resmi memakai `SMOKE = False`.

**Grid hyperparameter** (lihat `TUNING_GRID` di modul config):

| Model | Hyperparameter 1 | Hyperparameter 2 | Jumlah konfigurasi |
|---|---|---|---|
| LDA | *k* ∈ {8, 10, 12, 15, 20} | prior dokumen-topik α ∈ {1/k, 0,1} | 10 |
| NMF | *k* | fungsi galat β ∈ {Frobenius, Kullback–Leibler} | 10 |
| BERTopic (HDBSCAN) | `n_neighbors` UMAP ∈ {15, 30} | `min_cluster_size` ∈ {10, 15, 30, 50, 80}; *k* ditentukan HDBSCAN (maks. 20) | 10 |
| CombinedTM / ZeroShotTM | *k* | lebar lapisan encoder ∈ {100, 200} | 10 |
| ETM | *k* | varian ∈ {standar, modifikasi} | 10 |
| LDA-BERT | *k* | bobot θ_LDA γ ∈ {5, 15} | 10 |
| BERTopic-KMeans | *k* | `n_neighbors` UMAP ∈ {15, 30} | 10 |

Model neural dilatih 80 epoch, Adam lr 0,002, dropout 0,2. **Anggaran tuning sama untuk semua model (10 konfigurasi per portal)**, sehingga tidak ada model yang diuntungkan karena dicoba lebih banyak.

Konfigurasi terbaik dipilih **per portal dan per model** dengan *topic quality* TQ = NPMI × diversity (Dieng dkk., 2020). TQ dipakai, bukan koherensi saja, karena koherensi tinggi bisa dicapai dengan topik yang saling mengulang kata yang sama.


Kriteria TQ **ditetapkan sebelum** analisis Google Trends dijalankan, sehingga pemilihan model tidak dipengaruhi besar-kecilnya korelasi dengan Trends. Setelah tuning, konfigurasi terbaik setiap model stokastik dilatih ulang dengan seed 42, 7, dan 2026 untuk mengukur kestabilannya (NMF deterministik, jadi cukup satu run).
