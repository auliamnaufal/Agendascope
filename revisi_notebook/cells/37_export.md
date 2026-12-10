## 9. Ekspor

**Berkas utama:**
- Topik dan dokumen: `topics.csv`, `doc_topics.csv`, `labeling_sheet.csv` (isi kolom `label`).
- Evaluasi: `model_eval.csv` (konfigurasi terbaik), `tuning_results.csv` (semua konfigurasi, termasuk kolom `ditolak`), `seed_eval.csv`, `perplexity.csv`, `alpha_experiment.csv`.
- Data: `funnel.csv`, `dropped_docs.csv`, `portal_status.csv`, `corpus_balanced.parquet`.

**Lembar word intrusion** (Chang dkk., 2009), sebagai validasi manusia atas kualitas topik:
- Dibandingkan dua model: **model acuan** (TQ tertinggi) dan model terbaik dari **peran lain** (baseline vs hybrid). Diambil 6 topik per portal per model, jadi ±60 item.
- Setiap item berisi 5 kata teratas sebuah topik ditambah 1 **kata penyusup** (kata kunci teratas topik lain), lalu diacak.
- `word_intrusion_sheet.csv` dibagikan ke penilai (anggota tim) **tanpa nama model**. Penilai menulis kata penyusup di kolom `jawaban_penilai`. Untuk penilai lain boleh ditambah kolom `jawaban_B`, `jawaban_C`, dan seterusnya.
- `word_intrusion_key.csv` adalah kunci jawaban; jangan dibuka penilai.
- Setelah diisi, jalankan `score_intrusion(sheet, key)` untuk menghitung *model precision*, yaitu proporsi penyusup yang ditebak benar.

**Model demo** (`demo_model/`): kosakata, IDF, dan matriks topik-kata NMF per portal, ditambah `preprocess.json` (stopword, frasa, pola token). Dengan berkas ini web demo bisa menjalankan **inferensi NMF yang sebenarnya** untuk artikel baru, bukan pencocokan kata kunci. Teks yang galat rekonstruksinya ‖x − wH‖/‖x‖ lebih besar daripada 90% dokumen latih dinyatakan **luar topik**. Tanpa aturan ini, model topik selalu memaksa teks apa pun masuk salah satu topik. Fungsi `demo_predict(teks, portal)` di notebook melakukan hal yang sama dan dipakai di error analysis E8.
