# UAS NLP — Topic Modelling Portal Berita Teknologi + Kesesuaian Agenda (V4)

**Pertanyaan penelitian**

| | Pertanyaan | Bagian |
|---|---|---|
| RQ1 | Topik teknologi apa yang mendominasi tiap portal? | §7–9 |
| RQ2 | Keluarga model mana (aljabar, probabilistik, neural, hybrid) yang menghasilkan topik paling koheren dan beragam? | §7–8 |
| RQ3 | Sejauh mana porsi topik media sejalan dengan minat publik di Google Trends, dan apakah berbeda antarportal? | §10 |

Error analysis (§9b) dan interpretasi linguistik (§9c) menjelaskan **mengapa** hasil RQ1 dan RQ2 seperti itu.

**Perubahan dari versi 3**

| Masukan / temuan v3 | Perubahan di V4 |
|---|---|
| Metode harus relevan dengan materi kuliah; eksperimen + tuning | **7 model** mengikuti taksonomi materi kuliah: **aljabar** (LSA, NMF), **probabilistik** (PLSA, LDA), **neural** (BERTopic), dan **2 hybrid** (CombinedTM = probabilistik + neural; BERTopic-KMeans = neural + K-Means + c-TF-IDF). Disusun sebagai **perbandingan berpasangan** (LSA vs NMF, PLSA vs LDA, LDA vs CombinedTM, …; §7). Setiap model di-*tuning* dengan anggaran sama, **10 konfigurasi per portal**, dan dipilih dengan TQ = NPMI × diversity. |
| ETM kolaps, ZeroShotTM hanya ablasi, rujukan LDA-BERT tidak terverifikasi | Ketiganya dikeluarkan. |
| BERTopic Kompas terpilih dengan 1 topik berisi 90% dokumen | **Aturan tolak**: konfigurasi dengan topik > 50% dokumen atau < 5 topik tidak boleh terpilih. |
| Metrik rubrik (akurasi/F1) tidak cocok untuk *topic modelling* | Metrik baku pemodelan topik dijelaskan di §8: NPMI, u_mass, diversity, TQ, **perplexity** (model probabilistik), dan *word intrusion*. Ditambah **eksperimen prior Dirichlet α**. |
| Rubrik: error analysis & interpretasi linguistik | Bagian baru **§9b Error analysis** (E1–E8) dan **§9c Interpretasi linguistik** (L1–L7: morfologi, polisemi, campur kode, entitas bernama, register portal, artefak, unigram vs bigram). |
| "Selaras kuat" v3 ternyata semuanya korelasi **negatif** | Selaras kuat sekarang mensyaratkan ρ > 0 **dan** ρΔ > 0; korelasi negatif signifikan dilaporkan terpisah sebagai *berlawanan arah*. |
| 9 istilah tidak layak tetap diuji (mis. keamanan siber ρΔ = 0,46 padahal minatnya ≈ 0) | Uji kelayakan istilah dilakukan **sebelum** korelasi; istilah tidak layak tidak diuji dan tidak ikut koreksi BH. |
| Kendall W rendah (0,32) karena tiap model memakai istilah berbeda | Satu **model utama** (TQ tertinggi, dipilih sebelum Trends); model lain = uji sensitivitas; Kendall W dihitung atas **istilah yang sama**. Lag ±1 minggu sebagai analisis sekunder. |
| Token `detikinet` masuk kosakata | Lapis stopword ke-4: nama portal/redaksi. |
| Web demo memakai pencocokan kata kunci, bukan model | Ekspor `demo_model/` (kosakata, IDF, matriks NMF) untuk inferensi sungguhan di web. |

Perbaikan dari revisi sebelumnya tetap berlaku:
- Unit analisis = istilah, ρΔ pada selisih, resolusi mingguan.
- Kata kunci bebas tumpang tindih, uji 3 seed dengan kriteria gagal.
- Gambar 300 dpi, wordcloud per portal, flowchart dan pseudocode baku, rumus dan alasan Spearman.

**Alur:**
1. Muat CSV 5 portal.
2. *Preprocessing*: cleaning, deduplikasi, filter panjang, jendela waktu, *stratified undersampling*, tokenisasi.
3. EDA.
4. *Feature extraction*: BoW, TF-IDF, embedding `BAAI/bge-m3`.
5. *Topic modelling* (7 model) + *hyperparameter tuning*.
6. Evaluasi.
7. Error analysis dan interpretasi linguistik.
8. Ekspor.
9. Kesesuaian agenda (Spearman ρ vs Google Trends).

**Input Kaggle:**
- Portal: Kompas (`kompas.csv`), CNBC (`cnbc.csv`), Suara (`suara.csv`), Detik (`detik*.csv`), Liputan6 (`liputan6*.csv`).
- Google Trends: `trends.csv` dan `trends_weekly_aligned.csv`.

**Setelan:** Accelerator GPU T4 (untuk embedding bge-m3 dan CombinedTM), Internet on. Perkiraan waktu run penuh ±1,5–2,5 jam.

> Catatan: jumlah topik adalah hasil *tuning*, jadi nomor topik dan label lama (`labeling_guide_sheet.csv`) **tidak berlaku lagi**. Label perlu diisi ulang dari `labeling_sheet.csv` hasil run ini.
