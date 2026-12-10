## 8. Hasil tuning dan evaluasi kualitas topik

**Metrik.** Metrik klasifikasi di rubrik (akurasi, presisi, recall, F1) **tidak berlaku** untuk *topic modelling*, karena tidak ada label topik yang benar. Evaluasi memakai metrik baku pemodelan topik:

| Metrik | Mengukur | Rentang | Rujukan |
|---|---|---|---|
| NPMI | koherensi: seberapa sering kata kunci satu topik muncul bersama di dokumen yang sama | [−1, 1], makin tinggi makin baik | Bouma (2009); Lau, Newman & Baldwin (2014) |
| u_mass | koherensi berbasis peluang bersyarat di korpus pelatihan | ≤ 0, makin dekat 0 makin baik | Mimno dkk. (2011) |
| Diversity | proporsi kata unik di kata kunci semua topik | [0, 1] | Dieng, Ruiz & Blei (2020) |
| **TQ** | NPMI × diversity: koheren *dan* tidak saling mengulang (**kriteria pemilihan**) | — | Dieng dkk. (2020) |
| Perplexity | kemampuan memprediksi kata dokumen yang belum dilihat (hanya model probabilistik) | makin rendah makin baik | Blei dkk. (2003); Wallach dkk. (2009) |
| Model precision | proporsi kata penyusup yang ditebak benar oleh manusia (*word intrusion*) | [0, 1] | Chang dkk. (2009) |

**Cara membaca keluaran.**
- **Grafik tuning**: TQ terbaik pada tiap jumlah topik untuk setiap model. Titik puncak garis adalah *k* yang dipilih untuk portal itu.
- **Tabel konfigurasi terbaik**: hyperparameter yang terpilih per portal × model beserta metriknya. Ada juga tabel rata-rata **per keluarga** untuk menjawab RQ2.
- **Heatmap evaluasi**: empat metrik untuk 7 model × 5 portal.
  - Angka tebal = model terbaik di portal itu.
  - Garis vertikal memisahkan keluarga, dan warna nama model menunjukkan keluarganya.
  - NPMI dan u_mass hanya sebanding di dalam portal yang sama.
- **Kata kunci bebas tumpang tindih**: unigram dan bigram yang memuatnya (misalnya `iphone`, `iphone pro`, `pro max`) pasti muncul bersama di dokumen yang sama, sehingga menggelembungkan NPMI. Karena itu kata kunci diambil dari daftar berperingkat dengan melewati kata yang berbagi token dengan kata di atasnya. Aturan ini sama untuk semua model. Kolom `npmi_raw` (tanpa aturan ini) tetap ditampilkan untuk menunjukkan besar penggelembungannya.
- **Uji kestabilan 3 seed**: konfigurasi terbaik setiap model stokastik dilatih ulang dengan seed 42, 7, dan 2026, lalu dilaporkan **mean ± sd**. LSA dan NMF deterministik, jadi sd-nya 0.
- **Kriteria gagal (wajib dilaporkan apa adanya)**: di setiap portal, model terbaik hanya boleh diklaim *lebih unggul* bila selisih TQ-nya dengan runner-up **lebih besar** dari sd antar-seed terbesar keduanya. Bila tidak, kedua model dinyatakan *tidak dapat dibedakan*.
- **Model acuan** untuk wordcloud, demo, dan analisis agenda = model dengan rata-rata TQ tertinggi di 5 portal.

**Perplexity (§8b)** dihitung dengan protokol *document completion*:
1. 10% dokumen disisihkan sebagai data uji.
2. Paruh pertama token setiap dokumen uji (awal artikel) dipakai untuk menaksir campuran topiknya.
3. Paruh kedua (akhir artikel) dipakai untuk dinilai.

Untuk CombinedTM, embedding bge-m3 dokumen uji dihitung ulang dari paruh pertama saja. Kalau memakai embedding artikel utuh, model "sudah melihat" kata yang sedang dinilai, sehingga perplexity-nya tampak terlalu baik (kebocoran data).

Ketiga model probabilistik memakai kosakata yang sama, jadi angkanya sebanding. Perplexity **tidak dipakai untuk memilih model**: Chang dkk. (2009) menunjukkan model dengan perplexity lebih baik sering justru menghasilkan topik yang lebih sulit dipahami manusia.

**Eksperimen prior Dirichlet α (§8c)** mengilustrasikan materi kuliah tentang distribusi Dirichlet. LDA dijalankan pada *k* terbaik tiap portal dengan α ∈ {0,01; 0,1; 1/k; 1}. Diukur dua hal: berapa topik yang "aktif" (bobot ≥ 0,1) per dokumen, dan TQ-nya. α kecil diharapkan membuat setiap dokumen didominasi sedikit topik, sedangkan α besar menyebarnya.
