## 7. Feature extraction, topic modelling, dan hyperparameter tuning (8 model)

**Feature extraction** per portal (dihitung sekali, dipakai semua model):
Bag-of-Words (CountVectorizer unigram+bigram, `min_df=5`, `max_df=0.5`), TF-IDF dengan kosakata yang sama, embedding dokumen `BAAI/bge-m3` (1024 dimensi, teks utuh), dan embedding kata bge-m3 untuk 3.000 kata/bigram dengan frekuensi dokumen tertinggi (dipakai ETM).

| Kelompok | Model | Ide singkat | Rujukan |
|---|---|---|---|
| Baseline | LDA | model probabilistik generatif atas BoW | Blei, Ng & Jordan (2003) |
| Baseline | NMF | faktorisasi matriks TF-IDF non-negatif | Lee & Seung (1999) |
| Baseline | BERTopic | embedding → UMAP → HDBSCAN → c-TF-IDF | Grootendorst (2022) |
| Hybrid | CombinedTM | VAE (ProdLDA); encoder menerima **BoW + embedding** dokumen | Bianchi, Terragni & Hovy (2021) |
| Hybrid | ZeroShotTM | VAE; encoder hanya **embedding**, decoder merekonstruksi BoW | Bianchi dkk. (2021, EACL) |
| Hybrid | ETM | topik = vektor di ruang **embedding kata**; β = softmax(ρα), ρ diinisialisasi embedding kata bge-m3 (varian standar) atau β = softmax(b + s·ρα) (varian modifikasi) | Dieng, Ruiz & Blei (2020) |
| Hybrid | LDA-BERT | [γ·θ_LDA ; embedding] → autoencoder → K-Means → c-TF-IDF | George & Sumathy (2023)* |
| Hybrid | BERTopic-KMeans | embedding semantik + K-Means (*k* tetap, tanpa outlier) + c-TF-IDF leksikal | Grootendorst (2022) |

\*periksa kembali rujukan ini sebelum dimasukkan ke naskah.

### Desain eksperimen: ablasi titik penyuntikan embedding

Kelima hybrid tidak dipilih untuk menambah jumlah model. Masing-masing menjawab satu pertanyaan yang sama: **di titik mana informasi semantik (embedding) sebaiknya digabungkan dengan representasi leksikal (BoW), dan apakah penggabungan itu meningkatkan kualitas topik dibanding baseline-nya?**

| Titik penyuntikan embedding | Model | Baseline pembanding | Pertanyaan yang dijawab |
|---|---|---|---|
| Tidak ada (leksikal murni) | LDA, NMF | — | Acuan |
| Tidak ada (semantik murni) | BERTopic | — | Acuan |
| Input encoder: BoW + embedding dokumen | CombinedTM | LDA | Apakah model generatif membaik bila diberi embedding? |
| Input encoder: embedding saja | ZeroShotTM | CombinedTM | *Ablasi*: seberapa penting input BoW? |
| Distribusi topik-kata: embedding kata | ETM | LDA | Apakah makna kata membantu menyusun topik? |
| Ruang clustering: θ LDA + embedding | LDA-BERT | BERTopic | Apakah clustering embedding membaik bila diberi informasi LDA? |
| Algoritma clustering: K-Means | BERTopic-KMeans | BERTopic | *Varian*: apakah memaksa semua dokumen masuk topik (tanpa outlier) mengubah kualitas? |

**Catatan tentang ETM.** ETM di-*tuning* dalam dua varian: **standar** (sesuai Dieng dkk., 2020) dan **modifikasi**. Varian modifikasi menambahkan skala yang dipelajari *s* dan log-frekuensi latar korpus *b*, karena embedding bge-m3 ternormalisasi membuat skor ρα sempit sehingga varian standar cenderung kolaps (semua topik mirip). Varian mana yang terpilih tercatat di kolom `params` tabel tuning. Bila varian modifikasi yang terpilih, naskah wajib menyebutnya sebagai "ETM dengan modifikasi", bukan ETM asli.

Model hybrid ditulis langsung di PyTorch (sel modul `hybrid.py`) mengikuti arsitektur makalah aslinya, agar tidak memasang paket yang menurunkan versi pustaka lain di Kaggle.

Semua model dievaluasi terhadap matriks Count acuan yang **sama** per portal, sehingga angkanya sebanding antarmodel di dalam satu portal.
