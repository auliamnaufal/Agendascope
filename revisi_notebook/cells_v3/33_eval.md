## 8. Hasil tuning dan evaluasi kualitas topik

- **Grafik tuning**: TQ terbaik pada tiap jumlah topik untuk setiap model; titik puncak garis = *k* yang dipilih untuk portal itu.
- **Tabel konfigurasi terbaik**: hyperparameter yang terpilih per portal × model beserta metriknya.
- **Heatmap evaluasi**: empat metrik untuk 8 model × 5 portal. Angka tebal = model terbaik di portal itu; garis vertikal memisahkan baseline dan hybrid. NPMI berada di rentang [−1, 1] dan u_mass bernilai negatif (makin mendekati 0 makin koheren); keduanya hanya sebanding di dalam portal yang sama.
- **Kata kunci bebas tumpang tindih**: unigram dan bigram yang memuatnya (misalnya `iphone`, `iphone pro`, `pro max`) pasti muncul bersama di dokumen yang sama, sehingga menggelembungkan NPMI. Karena itu kata kunci diambil dari daftar berperingkat dengan melewati kata yang berbagi token dengan kata di atasnya, dengan aturan yang sama untuk semua model. Kolom `npmi_raw` (tanpa aturan ini) tetap ditampilkan untuk menunjukkan besar penggelembungannya.
- **Uji kestabilan 3 seed**: konfigurasi terbaik setiap model stokastik dilatih ulang dengan seed 42, 7, dan 2026, lalu dilaporkan **mean ± sd** NPMI, diversity, dan TQ. NMF deterministik (inisialisasi NNDSVDa), jadi sd-nya 0.
- **Kriteria gagal (wajib dilaporkan apa adanya)**: di setiap portal, model terbaik hanya boleh diklaim *lebih unggul* bila selisih TQ-nya dengan runner-up **lebih besar** dari sd antar-seed terbesar keduanya. Bila tidak, kedua model dinyatakan *tidak dapat dibedakan*.
- **Model acuan** untuk wordcloud dan grafik tren = model dengan rata-rata TQ tertinggi di 5 portal.
