## 7. Feature extraction, topic modelling, dan hyperparameter tuning (7 model)

**Feature extraction** per portal dihitung sekali dan dipakai semua model:
- Bag-of-Words: CountVectorizer unigram+bigram, `min_df=5`, `max_df=0.5`.
- TF-IDF dengan kosakata yang sama.
- Embedding dokumen `BAAI/bge-m3` (1024 dimensi, teks utuh).

### Taksonomi model

Pemilihan model mengikuti taksonomi *topic modelling* di materi kuliah: **aljabar**, **probabilistik**, dan **neural**. Setiap keluarga diwakili minimal satu model, dan dua model **hybrid** menggabungkan dua keluarga.

```
Topic modelling
├── Aljabar (faktorisasi matriks)      : LSA, NMF
├── Probabilistik (model generatif)    : PLSA, LDA
├── Neural (embedding transformer)     : BERTopic
└── Hybrid (gabungan dua keluarga)     : CombinedTM      = probabilistik + neural
                                         BERTopic-KMeans = neural + clustering partisi + c-TF-IDF leksikal
```

| Keluarga | Model | Ide singkat | Input | Rujukan |
|---|---|---|---|---|
| Aljabar | **LSA** | dekomposisi nilai singular terpotong X ≈ U Σ Vᵀ; bobot boleh negatif | TF-IDF atau Count (di-*tuning*) | Deerwester dkk. (1990) |
| Aljabar | **NMF** | X ≈ W H dengan W, H ≥ 0, sehingga topik = kumpulan kata berbobot positif | TF-IDF | Lee & Seung (1999) |
| Probabilistik | **PLSA** | P(w\|d) = Σ_z P(w\|z) P(z\|d), dilatih dengan EM; tanpa prior | Count | Hofmann (1999) |
| Probabilistik | **LDA** | PLSA + prior Dirichlet α (dokumen–topik) dan η (topik–kata) | Count | Blei, Ng & Jordan (2003) |
| Neural | **BERTopic** | embedding → UMAP → HDBSCAN → c-TF-IDF; jumlah topik ditentukan data, ada outlier | embedding + Count | Grootendorst (2022) |
| Hybrid | **CombinedTM** | VAE ProdLDA (probabilistik) yang encoder-nya menerima BoW **+ embedding** bge-m3 (neural) | Count + embedding | Bianchi, Terragni & Hovy (2021) |
| Hybrid | **BERTopic-KMeans** | embedding semantik + K-Means (*k* tetap, tanpa outlier) + c-TF-IDF leksikal | embedding + Count | Grootendorst (2022) |

**Catatan istilah.**
- Di slide materi, "CTM" berarti *Correlated Topic Model* (Blei & Lafferty, 2006). **CombinedTM** di sini adalah model lain, yaitu *Combined Topic Model*.
- Slide menyebut BERTopic memakai HDP. Implementasi BERTopic sebenarnya memakai **HDBSCAN** (*clustering* berbasis kepadatan), bukan *Hierarchical Dirichlet Process*.

### Desain eksperimen: perbandingan berpasangan (ablasi)

Setiap pasangan hanya berbeda pada satu komponen, sehingga selisih TQ-nya bisa dikaitkan ke komponen itu.

| Pembanding | Yang berbeda | Pertanyaan |
|---|---|---|
| LSA vs NMF | batasan non-negatif | Apakah larangan bobot negatif membuat topik lebih mudah ditafsirkan? |
| PLSA vs LDA | prior Dirichlet | Apakah prior membantu generalisasi (perplexity) dan kualitas topik? |
| NMF-KL vs PLSA | (secara teori setara; Gaussier & Goutte, 2005; Ding, Li & Peng, 2008) | Apakah dua jalur aljabar vs probabilistik memberi topik yang sama dalam praktik? |
| LDA vs CombinedTM | embedding kontekstual di encoder | Apakah model generatif membaik bila diberi embedding? |
| BERTopic vs BERTopic-KMeans | HDBSCAN vs K-Means | Apakah memaksa semua dokumen masuk topik (tanpa outlier) mengubah kualitas? |
| Antarkeluarga | aljabar vs probabilistik vs neural vs hybrid | Keluarga mana yang paling cocok untuk berita teknologi berbahasa Indonesia? (RQ2) |

**Implementasi.**
- LSA, NMF, dan LDA memakai scikit-learn. LSA memakai `TruncatedSVD` (arpack). Tanda tiap komponen dibalik agar bobot positifnya dominan, lalu kata kunci diambil dari bobot positif terbesar.
- PLSA ditulis sendiri dengan EM pada matriks *sparse*, dan memakai *tempered EM* (β = 0,9) sebagai varian tuning.
- CombinedTM ditulis langsung di PyTorch mengikuti arsitektur makalah aslinya, agar tidak memasang paket yang menurunkan versi pustaka lain di Kaggle.

Model ETM, ZeroShotTM, dan LDA-BERT dari versi 3 **dikeluarkan**:
- ETM kolaps pada embedding bge-m3 (TQ terendah, 0,086) dan baru jalan setelah modifikasi yang menjauh dari makalah aslinya.
- ZeroShotTM hanya ablasi dari CombinedTM.
- Rujukan LDA-BERT tidak dapat diverifikasi.

Semua model dievaluasi terhadap matriks Count acuan yang **sama** per portal, sehingga angkanya sebanding antarmodel di dalam satu portal.
