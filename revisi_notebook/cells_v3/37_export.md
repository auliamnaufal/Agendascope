## 9. Ekspor
`topics.csv`, `doc_topics.csv`, `labeling_sheet.csv` (isi kolom `label`), `model_eval.csv` (konfigurasi terbaik),
`tuning_results.csv` (semua konfigurasi yang dicoba), `seed_eval.csv` (hasil 3 seed), `funnel.csv`, `dropped_docs.csv`, `portal_status.csv`, `corpus_balanced.parquet`.


**Lembar word intrusion** (Chang dkk., 2009), sebagai validasi manusia atas kualitas topik:
- Untuk setiap portal diambil model terbaik keluarga *baseline* dan keluarga *hybrid* (menurut rata-rata TQ).
- Setiap item berisi 5 kata teratas sebuah topik ditambah 1 **kata penyusup** (kata kunci teratas topik lain), lalu diacak.
- `word_intrusion_sheet.csv` dibagikan ke penilai (anggota tim) **tanpa nama model**. Penilai menulis kata penyusup di kolom `jawaban_penilai` (boleh ditambah kolom `jawaban_B`, `jawaban_C`, … untuk penilai lain).
- `word_intrusion_key.csv` adalah kunci jawaban; jangan dibuka penilai.
- Setelah diisi, jalankan `score_intrusion(sheet, key)` untuk menghitung *model precision*: proporsi penyusup yang ditebak benar. Makin tinggi nilainya, makin mudah topik dipahami manusia.
