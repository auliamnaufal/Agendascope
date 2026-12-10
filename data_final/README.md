# data_final — data yang dipakai dasbor

Hasil notebook `uas-topic-modelling-revisi.ipynb` (V4) dan label tim. Folder ini adalah sumber kebenaran dasbor: setelah mengubah, jalankan `python3 web/build.py`.

Yang boleh diedit tim: `labeling_sheet.csv` (kolom `label`, `keterangan`), `topic_categories.csv` (kolom `kategori`, lalu ubah `sumber` menjadi `tim`), dan berkas Trends bila ada unduhan baru. Angka hasil model jangan diedit.

| Berkas | Isi |
|---|---|
| `topics.csv` | 412 topik: 10 kata kunci dan `n_docs` (5 portal × 7 model, k hasil tuning). |
| `doc_topics.csv` | Topik dominan tiap dokumen per model (`-1` = outlier BERTopic). |
| `labeling_sheet.csv` | Label tim per topik, 5 judul contoh, dan `keterangan` (`Certain`/`Likely` + alasan). |
| `topic_categories.csv` | Kelompok tema (11 tema tetap) per topik, `sumber=otomatis` sampai ditinjau tim. Dibuat `build.py` dari label bila belum ada. |
| `topic_term_mapping.csv` | Pemetaan topik → satu istilah Google Trends (`term, score, wscore, matched`). |
| `term_rho.csv` | Hasil per portal × model × istilah × resolusi × lag: `rho, rho_diff, p, q_bh, q_bh_diff, selaras_kuat, berlawanan`. |
| `term_share.csv` | Porsi berita per istilah per periode (mingguan dan bulanan). |
| `agenda_fit_summary.csv` | Ringkasan per portal × model × resolusi × lag. |
| `trends.csv`, `trends_weekly_aligned.csv` | Google Trends bulanan (330 baris) dan mingguan tersejajar (47 pekan × 30 istilah). |
| `model_eval.csv` | Konfigurasi terpilih per portal × model: NPMI, u_mass, diversity, TQ, outlier, parameter. |
| `tuning_results.csv` | Semua 350 konfigurasi yang dicoba, termasuk kolom `ditolak`. |
| `seed_eval.csv` | Konfigurasi terbaik dilatih ulang dengan seed 42, 7, 2026. |
| `perplexity.csv`, `alpha_experiment.csv` | Perplexity held-out (model probabilistik) dan eksperimen prior α. |
| `error_analysis.csv`, `linguistic_analysis.csv` | Error analysis E1–E8 dan analisis linguistik L1–L7. |
| `funnel.csv`, `dropped_docs.csv`, `portal_status.csv`, `portal_stats.csv` | Corong pembersihan, dokumen yang dibuang, status berkas mentah, median karakter dan rata-rata token per portal. |
| `stopwords_id.txt` | 848 stopword (dasbor menambahkan varian tanpa tanda hubung). |
| `manual_checks/` | Lembar penilaian manusia yang belum diisi: word intrusion, cek pemetaan, kategori E1, cek demo. |

Tidak disertakan (besar): `corpus_balanced.parquet`, `emb_*.npy`, gambar notebook. `web/demo_model/` berisi model NMF per portal untuk halaman "Coba artikel".

Cek cepat: `python3 web/build.py` harus mencetak `412 topik · label tim 412/412 · … · model utama nmf · Kendall W 0.371 · istilah layak 21/30`.
