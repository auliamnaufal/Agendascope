# Penjelasan Alur Proyek: dari Artikel Mentah sampai Dasbor

Dokumen ini untuk anggota tim yang perlu memahami dan mempertahankan proyek ini saat presentasi. Isinya: apa yang dikerjakan di setiap langkah, kenapa dilakukan begitu, hasilnya ada di berkas mana, angka yang harus dihafal, dan jebakan yang sering ditanyakan penguji.

Semua angka di sini sudah dicocokkan dengan isi `data_final/`.

---

## 0. Peta folder

| Folder | Isi | Siapa yang memakai |
|---|---|---|
| `data_final/` | **Semua angka dan label** yang dirujuk laporan dan dasbor: label tim, kategori, Trends, ρ, evaluasi model, topik, porsi bulanan, corong pembersihan, stopword. Baca `data_final/README.md` untuk daftar kolom tiap berkas. | Paper, dasbor, jawaban presentasi |
| `results/` | Berkas besar hasil notebook: korpus siap model (`corpus_balanced.parquet`), *embedding* (`emb_*.npy`), gambar, keluaran mentah. Tidak ada angka yang dirujuk laporan dari sini. | Reproduksi |
| `google_trend/` | Unduhan Trends asli: per *batch*, data mingguan, catatan kendali mutu jangkar. Bukti cara data diperoleh. | Audit metode |
| `web/` | `build.py` (pembangun), `template.html` (tampilan), `index.html` (hasil, satu berkas offline). | Demo |
| `paper/` | `sections/*.md` (isi laporan), `build_docx.py`, `Final_Paper.docx`, `fig/`, `REVISI_PLAN.md` (daftar revisi yang belum dieksekusi). | Laporan |

**Aturan:** `data_final/` adalah sumber kebenaran. Yang boleh diedit tim hanya kolom `label_final_tim` (label), `kategori`/`sumber` (kategori), dan `trends.csv` (kalau ada unduhan baru). Setelah mengedit, jalankan `python3 web/build.py`.

---

## 1. Alur dalam satu gambar

```mermaid
flowchart TD
  A[1. Scraping 5 portal] --> B[2. Pembersihan & duplikat]
  B --> C[3. Penyeimbangan N=3.907]
  C --> D[4. Tokenisasi]
  D --> E[5. LDA · NMF · BERTopic per portal]
  E --> F[6. Evaluasi kualitas topik]
  E --> G[7. Label tim + kategori]
  E --> H[8. Porsi bulanan topik]
  I[9a. Unduh Google Trends 30 istilah] --> J[9b. Pemetaan topik → 1 istilah]
  E --> J
  H --> K[10. Spearman ρ + koreksi BH]
  J --> K
  F --> L[11. Dasbor AgendaScope]
  G --> L
  K --> L
```

**Dua pertanyaan penelitian**
- **RQ1 (utama):** portal berita teknologi mana yang agendanya paling sejalan dengan minat pencarian publik?
- **RQ2:** dari LDA, NMF, dan BERTopic, model mana yang topiknya paling koheren dan mudah ditafsirkan?

Proyek ini **tidak** mengukur kredibilitas atau akurasi pemberitaan.

---

## 2. Langkah 1 — Scraping

**Apa:** mengambil artikel rubrik teknologi 5 portal, 1 Januari–21 November 2026, satu orang satu portal.

**Hasil:** 28.666 artikel mentah.

| Portal | Artikel mentah |
|---|---|
| Kompas | 6.862 |
| CNBC Indonesia | 6.280 |
| Suara | 6.046 |
| detikInet | 5.571 |
| Liputan6 | 3.907 |

**Jangan salah paham:** angka ini beda dengan 19.535 yang dipakai model. Yang dipakai model adalah setelah pembersihan dan penyeimbangan.

**Kalau ditanya "kenapa 5 portal?"** Okezone dan portal cadangan gagal uji paginasi atau dirender JavaScript.

---

## 3. Langkah 2 — Pembersihan, duplikat, jendela waktu

**Apa:**
1. Buang *boilerplate* per portal: dateline (`KOMPAS.com -`), inisial redaksi di akhir teks, baris "Baca juga", "Simak video", "Penulis/Editor/Sumber", penanda iklan, URL, e-mail.
2. Buang duplikat: pertama berdasarkan URL kanonik, lalu judul ternormalisasi.
3. Buang teks < 600 karakter.
4. Pertahankan hanya artikel di **irisan** rentang tanggal semua portal: 1 Januari–16 November 2026 (Kompas/CNBC/Suara sampai 21 Nov, detik dan Liputan6 sampai 16 Nov).

**Hasil:** 28.271 dokumen bersih (`data_final/funnel.csv`, `dropped_docs.csv`).

| Portal | Mentah | Dibuang | Bersih | Tetap |
|---|---|---|---|---|
| Kompas | 6.862 | 119 (di luar jendela) | 6.743 | |
| CNBC | 6.280 | 104 | 6.176 | |
| Suara | 6.046 | 112 | 5.934 | |
| detikInet | 5.571 | 60 (39 judul kembar, 21 teks pendek) | 5.511 | |
| Liputan6 | 3.907 | 0 | 3.907 | |

**Kenapa 600 karakter?** Konvensi tim (±100 kata), bukan aturan literatur. Tulis apa adanya di laporan.

---

## 4. Langkah 3 — Penyeimbangan

**Apa:** setiap portal disubsampel ke **N = 3.907** (portal bersih terkecil, Liputan6), berstrata per bulan, `seed` 42.

**Kenapa:** agar portal besar tidak mendominasi dan bentuk bulanan tiap portal tetap terjaga.

**Hasil:** 19.535 dokumen. Kehilangan: Kompas 42,1%, CNBC 36,7%, Suara 34,2%, detikInet 29,1%.

**Jangan salah paham:** yang disamakan jumlah **dokumen**, bukan panjangnya. Median panjang artikel masih jauh berbeda (Liputan6 3.675 karakter, Suara 2.461; rata-rata token 333,2 vs 233,8).

---

## 5. Langkah 4 — Tokenisasi

**Apa:** huruf kecil; tanda hubung digabung (`e-commerce` → `ecommerce`); hanya token alfanumerik dengan minimal 1 huruf dan 2 karakter (angka murni dibuang, `5g` tetap); stopword dibuang (820 kata, efektif 842 setelah varian tanpa tanda hubung ditambahkan). **Tanpa stemming.**

**Kenapa tanpa stemming:** stemming merusak nama produk dan frasa (`galaxy s26` bisa terpotong, "kecerdasan buatan" → "cerdas buat"), padahal kata kunci harus tetap bisa dicocokkan dengan istilah Google Trends.

**Celah yang ditemukan setelah run:** `dikutip` (muncul di ± separuh dokumen CNBC), `detikinet` (± 35% dokumen detikInet), dan kata generik `utama`, `resmi`, `langsung`, `tersedia`, `terbaru` belum masuk stopword. Tidak diperbaiki; dicatat sebagai keterbatasan.

---

## 6. Langkah 5 — Model topik

Setiap portal dimodelkan **terpisah**, k = 12, 10 kata kunci per topik, `seed` 42. Total 5 portal × 3 model = 15 model, 180 topik.

| Model | Bekerja pada | Cara singkat |
|---|---|---|
| **LDA** | matriks hitung unigram+bigram | campuran topik per dokumen, distribusi kata per topik |
| **NMF** | TF-IDF unigram+bigram | memecah matriks menjadi dokumen×topik dan topik×kata |
| **BERTopic** | *embedding* bge-m3 → UMAP → HDBSCAN | klaster makna, kata kunci c-TF-IDF, dirapatkan jadi 12 topik |

**Kenapa k = 12 di semua model?** Agar sebanding; ditetapkan sebelum melihat hasil.

**Hasil:** `data_final/topics.csv` (kata kunci + jumlah dokumen), `doc_topics.csv` (topik dominan tiap dokumen per model).

---

## 7. Langkah 6 — Evaluasi kualitas topik

| Metrik | Arti | Batasan |
|---|---|---|
| **u_mass** | kata kunci satu topik sering muncul bersama | hanya sebanding **di dalam portal yang sama** |
| **Diversity** | proporsi kata unik di antara 10 kata teratas semua topik | 1 = tidak ada kata dipakai bersama |
| **Outlier (%)** | dokumen yang tidak masuk topik mana pun | hanya BERTopic |

**Hasil (`data_final/model_eval.csv`, rata-rata 5 portal):**

| Model | u_mass | diversity | outlier |
|---|---|---|---|
| LDA | −1,401 | 0,790 | 0% |
| **NMF** | **−1,258** | **0,910** | 0% |
| BERTopic | −1,441 | 0,888 | 21,9% (13,4–32,6%) |

NMF terbaik di 4/5 portal (kecuali Suara: LDA sedikit lebih baik di u_mass, BERTopic lebih tinggi di diversity). Karena itu **NMF dipakai sebagai model acuan** untuk membaca topik dan untuk klasifikasi di dasbor.

**Mengapa tidak ada Accuracy/F1?** Ini tugas *unsupervised* tanpa label benar. Metrik yang tepat: koherensi, diversity, dan analisis kesalahan kualitatif.

---

## 8. Langkah 7 — Label tim dan kategori

**Apa:** tim memberi nama 2–4 kata untuk tiap topik berdasarkan 10 kata kunci + 5 judul contoh. Aturannya: judul menang bila bertentangan dengan kata kunci; istilah seragam antarportal; konten non-teknologi ditandai jujur.

**Status:** **175 dari 180** topik berlabel di `data_final/labeling_guide_sheet.csv` (kolom `label_final_tim`).

**Lima yang sengaja kosong** (semuanya konten non-teknologi): advertorial Transmart detikInet LDA t8 dan NMF t1, soal matematika Suara LDA t10 dan BERTopic t9, dan Epstein files Suara BERTopic t10. Di dasbor kelima topik itu ditampilkan dengan kata kunci teratas, bukan nama karangan.

**Empat pasang nama ganda** dalam satu portal+model (dibiarkan karena itu tulisan tim): Kompas NMF t2/t6 "Update Harga Gadget"; Liputan6 LDA t4/t6 "Jaringan 5G"; Liputan6 LDA t8/t9 "Peluncuran gadget baru"; Suara LDA t7/t8 "Kode redeem Free Fire [kontaminasi]".

**55 label dirapikan** ejaan/kapitalnya untuk tampilan (`data_final/labeling_label_normalization.csv`), contoh: "Infarstruktur" → "Infrastruktur", "Iphone" → "iPhone", "Tips WIfi" → "Tips WiFi kencang". Makna tidak berubah.

**Kategori:** 180 topik dikelompokkan ke 11 tema tetap (`data_final/topic_categories.csv`, `sumber=tim`). Komposisi NMF:

| Portal | Tema terbesar (NMF) |
|---|---|
| Kompas | Gawai 39% · AI 22% · Aplikasi 17% |
| CNBC | Sains 21% · Bisnis 20% · Telekomunikasi 19% |
| detikInet | Gawai 25% · Sains 17% · Game 15% |
| Liputan6 | Gawai 49% · Telekomunikasi 14% · Aplikasi 14% |
| Suara | Gawai 52% · AI 20% · Regulasi 17% |

**Jujur soal urutan:** label diisi **setelah** ρ dihitung. ρ tidak terpengaruh label (pemetaan ke istilah Trends memakai kata kunci, bukan label), tetapi risiko bias pelabelan harus diakui di laporan. Tabel laporan memakai aturan tetap (tiga topik terbesar), jadi topik tidak dipilih berdasarkan ρ.

**Ini juga bagian error analysis:** rubrik "teknologi" ternyata berisi sains/BMKG (CNBC, detikInet), kode redeem gim (Suara), advertorial (detikInet), ucapan Lebaran/twibbon (Kompas), soal matematika (Suara), dan topik campuran (CNBC LDA t7: kata kunci *data center*, judulnya riset genetik).

---

## 9. Langkah 8 — Porsi bulanan

**Apa:** untuk tiap topik dan bulan, porsi = jumlah dokumen topik ÷ jumlah semua dokumen portal di bulan itu (outlier ikut di penyebut).

**Hasil:** `data_final/topic_monthly_share.csv` — 11 titik per topik, jadi deret waktu yang bisa dibandingkan dengan pencarian.

---

## 10. Langkah 9 — Google Trends

### 9a. Unduh

- **Alat:** pustaka `pytrends`, wilayah Indonesia, 1 Januari–21 November 2026 (data mingguan; berkas mingguan dimulai 28 Desember 2025 untuk pemanasan).
- **30 istilah** ditetapkan sebelum melihat topik: ai, kecerdasan buatan, chatgpt, iphone, android, samsung, xiaomi, laptop, internet, 5g, wifi, data pribadi, keamanan siber, hacker, judi online, pinjol, e-commerce, shopee, tokopedia, gojek, ojek online, mobil listrik, starlink, satelit, robot, bitcoin, kripto, netflix, whatsapp, telegram.
- **8 batch** (maksimal 5 istilah per permintaan). Setiap batch memuat jangkar **`internet`**.
- **Penyeragaman skala:** Google Trends menormalkan tiap permintaan ke maksimumnya sendiri, jadi skala antar-batch tidak otomatis sama. Tiap batch diskalakan agar rata-rata jangkar `internet` sama (5,85 pada skala 0–100); faktor 0,083–0,284; korelasi deret jangkar antar-batch 0,90–1,00 (`google_trend/trends_anchor_qc.csv`).
- **Mingguan → bulanan:** rata-rata harian per bulan, lalu diskalakan ke maksimum global 100.
- **Dibekukan:** notebook dan dasbor tidak pernah mengakses Google Trends.

**Hasil:** `data_final/trends.csv` — 330 baris = 30 istilah × 11 bulan.

**Batas resolusi:** tiga istilah (`kecerdasan buatan`, `keamanan siber`, `kripto`) tetap < 0,5 pada skala 0–100 sepanjang periode, karena volumenya jauh di bawah istilah terpopuler di batch yang sama. Penyelarasan jangkar tidak mengembalikan nilai sekecil itu. Topik yang terpetakan ke istilah tersebut tidak punya ρ yang bisa dipakai.

### 9b. Pemetaan topik → istilah

Setiap topik dipetakan ke **paling banyak satu** istilah: istilah dengan irisan kata kunci terbanyak (cukup satu kata cocok). Hasilnya **94 dari 180** topik terpetakan, memakai **16 dari 30** istilah.

**Salah peta yang terdokumentasi** (jangan disembunyikan, justru bagus untuk error analysis):
- CNBC BERTopic topik perang Iran–Israel → `internet`
- CNBC BERTopic topik gempa/sains → `satelit`
- CNBC LDA topik pusat data → `data pribadi` (judulnya riset genetik)

---

## 11. Langkah 10 — Spearman ρ dan koreksi Benjamini–Hochberg

**Apa:** korelasi peringkat Spearman antara porsi bulanan topik dan minat Trends istilahnya (11 titik). p-value dikoreksi BH per portal × model → q.

**Kenapa Spearman:** hanya urutan yang dibandingkan, bukan skala (Trends 0–100 vs porsi %), dan tahan pencilan.

**Kenapa BH:** ada 94 uji sekaligus; tanpa koreksi, sekitar 5 di antaranya "signifikan" hanya karena kebetulan.

**Hasil:**
- Rata-rata ρ per portal (rata-rata 3 model): **detikInet +0,143 · Liputan6 +0,134 · Kompas +0,093 · CNBC +0,008 · Suara −0,053**.
- Rata-rata ρ per model: LDA +0,120 · NMF +0,054 · BERTopic +0,021 — **bukan** peringkat kualitas, karena himpunan topik terpetakan berbeda (34/33/27).
- **3 dari 94** signifikan (q < 0,05):
  - Kompas LDA topik AI, ρ = **+0,78**, q = 0,036
  - Liputan6 LDA topik iPhone, ρ = **+0,76**, q = 0,050
  - Liputan6 NMF topik laptop, ρ = **−0,76**, q = 0,044

**Temuan paling kuat:** istilah `ai` positif di 5/5 portal (CNBC +0,75 · detikInet +0,54 · Kompas +0,78 · Liputan6 +0,33 · Suara +0,65). Ini dihitung sebagai **nilai maksimum tiap portal di antara tiga model**. Dengan model acuan NMF saja hasilnya **4/5** (CNBC −0,06). Sebutkan kedua angka agar tidak dianggap memilih yang menguntungkan.

**Dengan 11 titik, |ρ| perlu ≈ 0,62 agar p < 0,05.** Korelasi pada bulan yang sama tidak menunjukkan siapa mendahului siapa.

---

## 12. Langkah 11 — Dasbor AgendaScope

**Apa:** satu berkas HTML offline (`web/index.html`, ±224 KB) yang dibangun dari `data_final/` dengan `python3 web/build.py`. Tanpa server, tanpa internet, tanpa instalasi.

**Lima halaman:**

| Halaman | Menjawab |
|---|---|
| Ringkasan | Portal mana yang paling sejalan + 3 temuan + 4 angka kunci |
| Agenda portal | Komposisi 11 tema per portal + 12 topik tiap portal |
| Minat publik | Peta panas ρ portal × istilah + grafik tren dengan garis Google Trends |
| Uji artikel | Tempel teks → portal dan topik terdekat + jejak pipeline |
| Metodologi | Alur, kualitas model, data per portal, catatan keandalan |

**Uji artikel itu apa?** Bukan menjalankan model di browser. Teks dibersihkan dan ditokenisasi seperti pipeline, lalu dicocokkan dengan 10 kata kunci tiap topik NMF (skor berbobot peringkat), di semua portal. Keyakinan: Tinggi bila skor ≥ 5 dan ≥ 1,5× topik kedua, Sedang bila ≥ 2,5, sisanya Rendah. Teks < 15 kata bermakna → "terlalu pendek". Harus disebut sebagai pendekatan ringan.

**Status data di menu samping:** label 175/180, kategori terverifikasi, deret Trends tersedia.

---

## 13. Angka yang harus konsisten

| Angka | Nilai |
|---|---|
| Artikel mentah / bersih / dipakai | 28.666 / 28.271 / 19.535 |
| Per portal setelah penyeimbangan | 3.907 |
| Jendela | 1 Jan – 16 Nov 2026, 11 bulan (November 16 hari) |
| Topik | 180 (5 portal × 3 model × 12) |
| Topik terpetakan ke Trends | 94 (LDA 34 · NMF 33 · BERTopic 27) |
| Signifikan q < 0,05 | 3 |
| u_mass / diversity / outlier | LDA −1,401/0,790 · NMF −1,258/0,910 · BERTopic −1,441/0,888 · 21,9% |
| Rata-rata ρ portal | detikInet +0,143 · Liputan6 +0,134 · Kompas +0,093 · CNBC +0,008 · Suara −0,053 |
| Label final | 175/180 |

---

## 14. Hal yang belum sempurna (sebutkan sendiri sebelum ditanya)

1. **Daya uji rendah:** 11 titik, November parsial, hanya 3/94 lolos BH.
2. **November tidak identik:** pemberitaan 1–16 Nov, data Trends 1–21 Nov. Titik terakhir membandingkan dua panjang jendela.
3. **Trends ≠ kepentingan publik:** hanya minat mencari; jeda berita–pencarian terlipat dalam skala bulanan.
4. **Tiga istilah Trends tidak terpakai** karena di bawah resolusi.
5. **Pemetaan mekanis** cukup satu kata cocok → tiga salah peta terdokumentasi.
6. **Satu seed:** selisih u_mass beberapa perseratus tidak punya estimasi kestabilan.
7. **u_mass hanya sebanding di dalam portal.**
8. **Rubrik tidak homogen:** kontaminasi sampai 11,1% (NMF) / 19,2% (LDA) di Suara; klaster raksasa detikInet BERTopic 39% dokumen (label "Teknologi Konsumen") menandakan BERTopic gagal memisah di portal itu.
9. **Celah stopword** `dikutip`, `detikinet` dan kata generik ditemukan setelah run, belum diperbaiki.
10. **Label diisi setelah ρ** dan lima topik tidak berlabel.

---

## 15. Kalau ditanya (jawaban singkat)

**"Kenapa tidak ada accuracy/F1?"** Pemodelan topik tak terawasi, tidak ada label acuan. Kami memakai koherensi u_mass, diversity, outlier, ditambah analisis kesalahan kualitatif.

**"Kenapa k = 12?"** Ditetapkan sebelum melihat hasil agar 15 model sebanding; angka bulat yang cukup untuk rubrik teknologi tanpa topik terlalu kecil.

**"Kenapa tanpa stemming?"** Supaya kata kunci tetap terbaca dan bisa dicocokkan dengan istilah Trends; stemming merusak nama produk.

**"u_mass NMF −1,13 di Kompas vs −1,31 di Suara, berarti Kompas lebih baik?"** Tidak bisa dibandingkan antarportal. Yang dibandingkan hanya antarmodel di portal yang sama.

**"Kenapa Spearman, bukan Pearson?"** Skala berbeda (0–100 vs persen) dan hubungan tidak harus linear; Spearman hanya membandingkan urutan.

**"Kenapa BH?"** 94 uji sekaligus; tanpa koreksi sekitar 5 "signifikan" muncul karena kebetulan.

**"3 dari 94 itu gagal?"** Itu kekuatan uji, bukan kegagalan: dengan 11 titik, |ρ| perlu ≈ 0,62. Kami melaporkan 3 temuan itu dan menyebut sisanya kecenderungan.

**"AI selaras di semua portal?"** Ya untuk nilai maksimum tiap portal (0,33–0,78). Dengan model acuan NMF, 4 dari 5; CNBC −0,06. Dua angka itu selalu disebut bersama.

**"Kenapa NMF acuan kalau rata-rata ρ LDA lebih tinggi?"** Kualitas topik (koherensi, diversity, tanpa outlier) menang di 4/5 portal; rata-rata ρ dihitung atas himpunan topik berbeda, jadi bukan perbandingan yang adil.

**"Kenapa BERTopic banyak outlier?"** HDBSCAN membiarkan dokumen yang tidak dekat ke klaster mana pun; 13,4–32,6%. Konsekuensinya porsi bulanannya dihitung dari sampel yang bias.

**"Kenapa ada berita non-teknologi?"** Rubrik "teknologi" portal memuat advertorial, kode redeem gim, ucapan, dan soal sekolah. Kami menandainya, bukan menghapusnya, lalu melaporkan porsinya.

**"Label memengaruhi ρ?"** Tidak. Pemetaan ke istilah Trends memakai kata kunci topik. Label hanya untuk membaca dan mengelompokkan.

**"Bagaimana teks baru dinilai di dasbor?"** Pencocokan kata kunci NMF berbobot peringkat di semua portal — pendekatan ringan, bukan model penuh; dinyatakan di UI.

---

## 16. Skrip demo 2 menit

1. **Ringkasan** — baca kalimat jawaban; tunjukkan 3/94 sinyal kuat (kejujuran statistik) dan status data di menu samping.
2. **Uji artikel** → contoh "Regulasi AI" → Kompas, topik AI Generatif. Buka "Lihat jejak pipeline": pembersihan, stopword, tanpa stemming.
3. Contoh "Advertorial" → detikInet, kategori non-teknologi. Ini pintu masuk error analysis.
4. **Minat publik** → klik sel `ai` (ρ +0,54 Kompas NMF, garis Trends putus-putus) lalu sel `laptop` Liputan6 (ρ negatif signifikan).
5. **Metodologi** — jelaskan mengapa NMF acuan, lalu satu keterbatasan (November 16 hari, 3/94).

---

## 17. Peta berkas

| Berkas | Isi |
|---|---|
| `data_final/labeling_guide_sheet.csv` | 180 topik + label tim (175 terisi) |
| `data_final/labeling_sheet.csv` | kata kunci + 5 judul contoh per topik |
| `data_final/labeling_guide_corrections.csv` | 64 saran label yang dikoreksi sebelum tim mulai |
| `data_final/labeling_label_normalization.csv` | 55 label yang dirapikan ejaan/kapitalnya |
| `data_final/topic_categories.csv` | kategori 11 tema per topik |
| `data_final/trends.csv` | 30 istilah × 11 bulan |
| `data_final/topic_term_mapping_rho.csv` | pemetaan topik → istilah + ρ, p, q |
| `data_final/agenda_fit_summary.csv` | ringkasan ρ per portal × model |
| `data_final/topics.csv` · `doc_topics.csv` | kata kunci topik · topik dominan tiap dokumen |
| `data_final/model_eval.csv` | u_mass, diversity, outlier |
| `data_final/topic_monthly_share.csv` | porsi bulanan |
| `data_final/funnel.csv` · `dropped_docs.csv` · `portal_status.csv` | jejak pembersihan |
| `data_final/stopwords_id.txt` | 820 kata (efektif 842) |
| `google_trend/trends_meta.json` · `trends_anchor_qc.csv` | bukti cara unduh dan penyeragaman skala |
| `web/build.py` → `web/index.html` | pembangun dan hasil dasbor |
| `paper/sections/*.md` → `paper/Final_Paper.docx` | laporan |
| `paper/REVISI_PLAN.md` | daftar revisi laporan yang belum dikerjakan |
