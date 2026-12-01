# data_final — semua data yang dipakai laporan dan dasbor

Satu folder berisi angka dan label yang dirujuk laporan (`paper/`), dasbor (`web/`), dan jawaban saat presentasi. Semua berkas di sini dihasilkan notebook `uas-topic-modelling.ipynb` atau disiapkan tim setelahnya.

**Aturan:** folder ini adalah sumber kebenaran. Jangan mengedit angka hasil model; yang boleh diedit tim hanya `labeling_guide_sheet.csv` (kolom `label_final_tim`), `topic_categories.csv` (kolom `kategori` dan `sumber`), dan `trends.csv` bila ada unduhan baru. Setelah mengubah, jalankan `python3 web/build.py` dari akar proyek.

## Label (nama topik)

| Berkas | Baris | Isi |
|---|---|---|
| `labeling_guide_sheet.csv` | 180 | Lembar kerja tim: `portal, model, topic, keywords, n_docs, contoh_judul_ringkas, saran_label, cara_cek_30_detik, status, label_final_tim`. **175 dari 180 label terisi.** Ini sumber nama topik di dasbor. |
| `labeling_sheet.csv` | 180 | Versi notebook: `keywords, n_docs, example_titles` (5 judul per topik) dan kolom `label` (kosong; jangan dipakai). Dasbor mengambil judul contoh dari sini. |
| `labeling_guide_corrections.csv` | 64 | Daftar saran label yang salah dan sudah dikoreksi sebelum tim mulai (`saran_lama → saran_baru`). |
| `labeling_label_normalization.csv` | 55 | Daftar label tim yang dirapikan ejaan/kapitalnya untuk tampilan (`label_team → label_rapi`). Makna tidak berubah. |

## Kategori tema

| Berkas | Baris | Isi |
|---|---|---|
| `topic_categories.csv` | 180 | `portal, model, topic, saran_label, kategori, sumber`. 11 tema tetap + `Campuran / perlu cek`. Semua baris `sumber=tim` (sudah ditinjau). Dipakai grafik komposisi agenda. |

## Google Trends dan ρ

| Berkas | Baris | Isi |
|---|---|---|
| `trends.csv` | 330 | 30 istilah × 11 bulan, `term, month, interest` (0–100). Diunduh dari Google Trends Indonesia dengan `pytrends`, 8 batch berjangkar "internet", mingguan dirata-ratakan per bulan. |
| `topic_term_mapping_rho.csv` | 180 | Pemetaan topik → satu istilah Trends plus uji: `term, score, wscore, matched, rho, p, n_months, mean_share, q_bh`. Kosong = topik tidak terpetakan (86 dari 180). |
| `agenda_fit_summary.csv` | 15 | Ringkasan per portal × model: `n_mapped, n_with_rho, rho_mean, rho_median, n_sig_q05, top3`. Angka untuk Tabel kesesuaian agenda. |

## Topik dan model

| Berkas | Baris | Isi |
|---|---|---|
| `topics.csv` | 180 | 10 kata kunci per topik dan `n_docs` (5 portal × 3 model × 12 topik). |
| `doc_topics.csv` | 58.605 | Topik dominan tiap dokumen per model: `portal, model, doc_id, date, topic`. |
| `model_eval.csv` | 15 | `umass_mean, diversity, outlier_pct` per portal × model. |
| `topic_monthly_share.csv` | 2.035 | `share` tiap topik per bulan (2035 = 180 topik × 11 bulan + sebagian kosong). |
| `funnel.csv` | 5 | `raw, dup_id, dup_title, short, out_window, clean` per portal. |
| `dropped_docs.csv` | 395 | Dokumen yang dibuang beserta alasannya (audit pembersihan). |
| `portal_status.csv` | 5 | Rentang tanggal dan jumlah baris berkas mentah per portal. |

## Praproses

| Berkas | Baris | Isi |
|---|---|---|
| `stopwords_id.txt` | 820 | Daftar stopword. Dasbor menambahkan varian tanpa tanda hubung sehingga efektif 842 kata. |

## Yang sengaja TIDAK dipindah ke sini

| Berkas | Lokasi | Alasan |
|---|---|---|
| `corpus_balanced.parquet` (35 MB) | `results/` | Korpus siap model; terlalu besar untuk paket data. |
| `emb_*.npy` (5 × 16 MB) | `results/` | Embedding bge-m3 per portal. |
| `figures/`, `__results___files/` | `results/` | Gambar dan keluaran mentah notebook. |
| `paper/data/facts.json` | `paper/` | Fakta yang dipakai `build_docx.py`; angkanya identik dengan CSV di sini. |

## Cek cepat konsistensi

```bash
python3 web/build.py   # harus mencetak: label final 175/180 · kategori otomatis 0/180 · trends ADA
```

Angka kunci yang harus sama di mana pun disebut: 5 portal · 3.907 dokumen/portal · 19.535 total · 11 bulan (1 Jan – 16 Nov 2026) · 180 topik · 94 topik ber-ρ · 3 signifikan (q < 0,05).
