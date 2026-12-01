Penelitian ini membandingkan cara tiga model *topic modelling* menggambarkan liputan teknologi lima portal berita Indonesia, lalu mengukur kedekatan agenda topik bulanan tiap portal dengan minat pencarian publik. Seluruh *pipeline* dijalankan dalam satu notebook Kaggle (GPU T4 ×2, 1,521.9 detik) dengan konstanta yang ditetapkan sebelum pemodelan: *seed* 42, k = 12 topik, 10 kata kunci teratas, dan panjang teks minimum 600 karakter.

## 1. Material

**Korpus berita.** Korpus berasal dari rubrik teknologi lima portal: Kompas, CNBC Indonesia, detikInet, Suara, dan Liputan6. Artikel dikumpulkan (*scraping*) oleh tim ke dalam satu berkas CSV per portal dengan skema `date,link,title,text,source`. Semua berkas dimulai pada 2026-01-01. Berkas Kompas, CNBC, dan Suara berakhir pada 2026-11-21, sedangkan detikInet dan Liputan6 berakhir pada 2026-11-16. Jendela analisis adalah irisan rentang kelima portal, yaitu 2026-01-01 sampai 2026-11-16 (11 bulan kalender, bulan terakhir hanya 16 hari). Teks Liputan6 sudah dibersihkan oleh penyedia dataset. Jumlah artikel mentah adalah 6,862 (Kompas), 6,280 (CNBC), 6,046 (Suara), 5,571 (detikInet), dan 3,907 (Liputan6). Tabel @tab_funnel merinci jumlah artikel yang dibuang pada tiap tahap pembersihan.

{{TABLE tab_funnel | Corong dokumen per portal. Dokumen dibuang pada tiap tahap sesuai urutan kolom; "Bersih" adalah dokumen yang masuk ke tahap penyeimbangan. Baris total adalah jumlah kolom.}}
| Portal | Mentah | ID duplikat | Judul duplikat | Pendek (< 600 karakter) | Di luar jendela | Bersih |
| --- | --- | --- | --- | --- | --- | --- |
| Kompas | 6,862 | 0 | 0 | 0 | 119 | 6,743 |
| CNBC Indonesia | 6,280 | 0 | 0 | 1 | 103 | 6,176 |
| Suara | 6,046 | 0 | 1 | 1 | 110 | 5,934 |
| detikInet | 5,571 | 0 | 39 | 21 | 0 | 5,511 |
| Liputan6 | 3,907 | 0 | 0 | 0 | 0 | 3,907 |
| Total | 28,666 | 0 | 40 | 23 | 332 | 28,271 |

**Data minat pencarian.** Minat publik diukur dengan Google Trends untuk wilayah Indonesia pada granularitas bulanan. Digunakan 30 istilah yang ditetapkan sebelum topik apa pun diperiksa: ai, kecerdasan buatan, chatgpt, iphone, android, samsung, xiaomi, laptop, internet, 5g, wifi, data pribadi, keamanan siber, hacker, judi online, pinjol, e-commerce, shopee, tokopedia, gojek, ojek online, mobil listrik, starlink, satelit, robot, bitcoin, kripto, netflix, whatsapp, dan telegram. Deret diunduh manual ke berkas dengan kolom `term,month,interest` (330 baris = 30 istilah × 11 bulan, 2026-01 sampai 2026-11) pada 22 November 2026 dan dibekukan; notebook tidak mengakses Google Trends. Trends hanya menerima paling banyak lima istilah per permintaan dan menormalkan tiap *batch* ke nilai maksimumnya sendiri, sehingga nilai antar-*batch* sebanding hanya bila setiap *batch* memuat satu istilah jangkar untuk menyelaraskan skala. Keterbatasan ini berlaku pada data kami: `kecerdasan buatan`, `keamanan siber`, dan `kripto` bernilai mendekati nol pada semua bulan karena diunduh dalam satu *batch* dengan istilah yang jauh lebih populer. Topik yang terpetakan ke istilah tersebut tidak memiliki korelasi (lihat Kesesuaian agenda).

## 2. Metodologi

Prosedur keseluruhan ditunjukkan pada Gambar @fig_flow. Berkas mentah dibersihkan, dibatasi pada jendela bersama, diseimbangkan, ditokenisasi, dan dimodelkan terpisah per portal dengan LDA, NMF, dan BERTopic. Tiap topik dinilai kualitasnya dan dipetakan secara mekanis ke satu istilah pencarian, lalu porsi bulanannya dikorelasikan dengan deret Trends istilah itu.

{{FIG fig_flow | Metodologi penelitian: dari lima korpus portal hingga evaluasi kualitas topik dan kesesuaian agenda.}}

### Prapemrosesan dan penyeimbangan

Pembersihan diterapkan seragam. Aturan khusus portal membuang *dateline* dan label ringkasan di awal teks (misalnya "KOMPAS.com -"), inisial redaksi di akhir teks detikInet, serta baris seperti "Simak video"; aturan umum membuang baris "Baca juga", "Penulis:", "Editor:", "Sumber:", "Reporter:", penanda iklan, URL, alamat e-mail, dan format Markdown. Dalam tiap portal, duplikat dibuang berurutan: pertama berdasarkan ID URL kanonik (host huruf kecil tanpa "www." beserta *path*, tanpa *query*, fragmen, dan garis miring akhir), kedua berdasarkan judul ternormalisasi. Teks bersih kurang dari 600 karakter dibuang, dan hanya artikel dalam jendela irisan yang dipertahankan (Tabel @tab_funnel).

Agar portal bervolume berbeda dapat dibandingkan, setiap portal disubsampel ke N = 3,907, ukuran portal bersih terkecil (Liputan6), sehingga total 19,535 dokumen. Pengambilan sampel berstrata per bulan: jatah tiap bulan proporsional terhadap porsinya dalam portal, dialokasikan dengan metode sisa terbesar, minimal satu dokumen per bulan tak kosong, total tepat N, dan dokumen dipilih acak dalam tiap bulan dengan `random_state` 42. Stratifikasi menjaga pola bulanan asli tiap portal, sehingga volume bulanan setelah penyeimbangan tetap berbeda (misalnya Suara 510 dokumen pada Januari dan 230 pada Oktober). Penyeimbangan menyamakan jumlah dokumen, bukan panjangnya: rata-rata token per dokumen berkisar dari 214.5 (CNBC) hingga 333.2 (Liputan6).

Tokenisasi sama untuk semua model: huruf kecil, tanda hubung antarkarakter alfanumerik dihilangkan (`e-commerce` → `ecommerce`), dan token berupa untai alfanumerik dengan minimal satu huruf dan dua karakter, sehingga angka murni terbuang sedangkan token campuran seperti `5g` tetap ada. *Stopword* berasal dari daftar bahasa Indonesia NLTK yang ditambah istilah portal dan berita, nama hari dan bulan, kata fungsi bahasa Inggris, serta `kompastekno`, `salah`, `memiliki`, `wib`: 820 kata, atau 842 setelah varian tanpa tanda hubung ditambahkan. *Stemming* tidak dipakai agar kata kunci tetap terbaca dan dapat dicocokkan dengan istilah pencarian. Tidak ada dokumen yang kosong setelah tokenisasi.

### Model topik

Semua model dilatih terpisah pada 3,907 dokumen tiap portal dengan k = 12 yang ditetapkan sebelumnya dan tidak disetel, serta *seed* 42 (3 model × 5 portal = 15 model; 180 topik). Kata kunci selalu berupa sepuluh kata berperingkat tertinggi dari suatu topik.

Untuk LDA dan NMF, teks tertokenisasi divektorkan menjadi matriks hitung (*count*) berisi unigram dan bigram (`min_df` = 5, `max_df` = 0.5); kosakata ini dipakai bersama oleh ketiga model pada satu portal. **LDA** @@blei2003lda dilatih pada matriks hitung dengan `LatentDirichletAllocation` dari scikit-learn (pembelajaran *batch*, `max_iter` = 50). **NMF** @@lee1999nmf dilatih pada matriks TF-IDF dengan kosakata yang sama dengan `init` = `nndsvda` dan `max_iter` = 500. Tiap dokumen ditetapkan ke topik berbobot tertinggi; LDA dan NMF tidak menghasilkan *outlier*.

**BERTopic** @@grootendorst2022bertopic membuat *embedding* artikel bersih (belum ditokenisasi) dengan BAAI/bge-m3 @@chen2024bgem3 (`max_seq_length` = 2048, vektor ternormalisasi L2, presisi setengah pada GPU, ukuran *batch* 8), mereduksinya dengan UMAP (`n_neighbors` = 15, `n_components` = 5, `min_dist` = 0, metrik kosinus, *seed* 42), lalu mengelompokkannya dengan HDBSCAN (`min_cluster_size` = 30, metrik Euklides, seleksi *excess of mass*). Bila terbentuk lebih dari 12 klaster, topik digabung dengan reduksi topik BERTopic hingga tepat 12 topik di luar kelompok *outlier* (target k + 1 bila ada *outlier*, karena BERTopic menghitung *outlier* sebagai satu topik saat reduksi). Kata kunci dihitung dengan c-TF-IDF atas kosakata hitung tetap yang sama dengan LDA dan NMF, sehingga ketiga model dibandingkan pada istilah yang identik.

### Evaluasi kualitas topik

Kualitas topik dinilai tanpa label acuan dengan tiga ukuran. (i) Koherensi u_mass per topik dihitung atas 10 kata teratas menurut peringkat sebagai rerata log((D(wᵢ, wⱼ) + 1) / D(wⱼ)) untuk pasangan i > j, dengan D = jumlah dokumen yang memuat kata (atau kedua kata); frekuensi dokumen berasal dari matriks hitung biner yang sama untuk semua model pada satu portal, lalu skor topik dirata-ratakan per model. Nilai yang lebih dekat ke nol lebih baik, dan karena matriksnya spesifik portal, u_mass hanya sebanding antarmodel dalam portal yang sama. (ii) Keragaman topik (*topic diversity*) adalah jumlah kata unik pada 10 kata teratas seluruh topik dibagi 10 × jumlah topik; nilai 1 berarti tidak ada kata yang dipakai bersama. (iii) Persentase *outlier* adalah proporsi dokumen yang tidak diberi topik oleh BERTopic (topik −1); nilainya nol untuk LDA dan NMF. Setiap sel berasal dari satu kali pelatihan, sehingga interval kepercayaan tidak tersedia.

### Kesesuaian agenda

Hubungan antara liputan portal dan minat pencarian diukur dalam empat langkah, mengikuti kerangka *agenda setting* @@mccombs1972agenda yang membandingkan penekanan media dengan perhatian publik.

**Pemetaan topik ke istilah.** Setiap topik non-*outlier* dipetakan ke paling banyak satu dari 30 istilah. Token suatu istilah t adalah untai alfanumerik huruf kecilnya (tanda hubung dihilangkan). Skor t adalah jumlah, atas sepuluh kata kunci k topik tersebut, dari |token(k) ∩ token(t)| / |token(t)|. Topik diberi istilah berskor tertinggi; seri diputus berturut-turut oleh skor berbobot peringkat (fraksi irisan dibagi peringkat kata kunci, dijumlahkan) lalu urutan dalam daftar istilah. Topik yang skor terbaiknya di bawah 1 tidak dipetakan. Aturan ini dibekukan sebelum hasil diperiksa.

**Porsi bulanan.** Untuk topik z pada satu portal dan model, porsi bulan m adalah jumlah dokumen yang ditetapkan ke z pada bulan m dibagi seluruh dokumen portal itu pada bulan m, dengan *outlier* BERTopic tetap berada di penyebut.

**Korelasi peringkat.** Korelasi Spearman ρ dihitung antara porsi bulanan topik dan minat Trends bulanan istilah yang dipetakan pada bulan yang tersedia di kedua deret. ρ dilaporkan hanya bila tersedia minimal 6 bulan dan kedua deret tidak konstan; selain itu ρ tidak terdefinisi. Dengan paling banyak 11 titik bulanan, satu uji memerlukan ρ ≥ sekitar 0.62 agar p < 0.05.

**Pengujian berganda.** Nilai p dikoreksi dengan prosedur Benjamini–Hochberg @@benjamini1995fdr terpisah untuk setiap portal × model, atas topik yang memiliki ρ. Kesesuaian tingkat portal diringkas sebagai rerata ρ topik yang terdefinisi, dirata-ratakan atas ketiga model, disertai jumlah topik dengan q < 0.05.

```pseudo
INPUT  berkas portal P, deret Trends T (30 istilah), seed = 42, k = 12
FOR tiap portal p: bersihkan(p); buang duplikat (ID URL, judul); buang teks < 600 karakter
jendela ← irisan rentang tanggal semua portal      # 2026-01-01 .. 2026-11-16
N ← min jumlah dokumen bersih antarportal          # 3,907
FOR tiap portal p:
    p ← sampel N dokumen berstrata bulan (sisa terbesar, seed)
    token(p) ← tokenisasi tanpa stopword, tanpa stemming
    X ← matriks hitung 1-2 gram, min_df 5, max_df 0.5
    FOR model IN {LDA, NMF, BERTopic}:
        latih model (k = 12, seed); kata kunci ← 10 kata teratas per topik
        kualitas ← (u_mass atas X, diversity, % outlier)
        FOR tiap topik z non-outlier:
            istilah ← argmax_t Σ_k |tok(k) ∩ tok(t)| / |tok(t)|
            IF skor terbaik < 1: lewati
            s_m ← dok z di bulan m / dok p di bulan m
            IF ≥ 6 bulan AND s, T[istilah] tidak konstan: (ρ, p) ← Spearman(s, T[istilah])
        q ← Benjamini–Hochberg(nilai p portal × model ini)
```

### Reproduksibilitas dan catatan protokol

Setiap model dilatih satu kali dengan *seed* 42, sehingga kestabilan antar-*seed* tidak diuji dan perbedaan antarmodel harus dibaca sebagai hasil satu kali jalan. Karena himpunan istilah terpetakan dan jumlah topik ber-ρ berbeda antarmodel, rerata ρ bukan peringkat model yang bersih. Aturan pemetaan hanya mensyaratkan satu token beririsan, sehingga sebagian topik terpetakan keliru (tiga kasus didokumentasikan pada bagian hasil). Aturan pemetaan, 30 istilah, dan skor minimum ditetapkan sebelum hasil diperiksa dan tidak diubah sesudahnya. Lembar pelabelan topik diekspor tetapi belum diisi sebelum korelasi terlihat; tidak ada angka yang dilaporkan bergantung pada label manual. Celah *stopword* (misalnya `dikutip`, `detikinet`, `utama`) baru ditemukan setelah pelatihan dan tidak diperbaiki, sehingga dapat menaikkan kata kunci generik. Notebook menyimpan korpus seimbang dan *embedding* agar analisis dapat diulang.
