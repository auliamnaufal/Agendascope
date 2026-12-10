## 10. Kesesuaian agenda dengan Google Trends

Data Trends **dibekukan**: `trends.csv` dari run Version 1 notebook Trends (Indonesia, bulanan,
30 istilah tetap, unduh 22 Nov 2026), dilampirkan sebagai dataset `google_trend_tm`. Notebook ini tidak
mengunduh ulang Trends.

Aturan (bagian 8 rencana): tiap topik dipetakan ke **satu** istilah secara mekanis
(skor irisan token kata kunci; skor < 1 → tidak dipetakan), lalu Spearman ρ antara porsi bulanan topik
dan minat pencarian bulanan istilah itu. Minimal 6 bulan; deret konstan → ρ kosong. p-value dikoreksi
Benjamini–Hochberg per portal × model.

Catatan: beberapa istilah (`kecerdasan buatan`, `keamanan siber`, `kripto`) bernilai ~0 di semua bulan
karena diunduh satu batch dengan istilah yang jauh lebih populer; topik yang terpetakan ke istilah itu
tidak akan punya ρ.