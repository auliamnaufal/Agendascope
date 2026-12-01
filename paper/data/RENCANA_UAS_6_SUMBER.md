# Rencana Revisi UAS NLP — Perbandingan 6 Portal Berita Teknologi

Dokumen kerja untuk tim. Dibuat 16 Nov 2026, setelah presentasi.
Belum ada kode/deliverable yang diubah — ini rencana + pembagian kerja.

---

## 1. Keputusan yang sudah disepakati

| No | Keputusan | Isi |
|---|---|---|
| 1 | Konstruk | Fokus diganti dari "paling reliabel" menjadi **kesesuaian agenda** dengan minat pencarian publik |
| 2 | Dasar | Permintaan dosen (wajib), bukan inisiatif kelompok |
| 3 | Data pembanding | **Google Trends**, daftar kata tetap, bulanan, Indonesia, diunduh manual jadi CSV |
| 4 | Model | Minimal **3**: LDA, NMF, BERTopic |
| 5 | Unit analisis | **Per portal** (bukan digabung), lalu dibandingkan antarportal |
| 6 | Data | **Scraping sendiri**, 1 orang 1 portal, 6 portal |

---

## 2. Pertanyaan penelitian (versi baru)

**Utama:** Portal berita teknologi mana yang agendasinya paling sejalan dengan minat
pencarian publik di Indonesia?

**Pendukung:** Dari LDA, NMF, dan BERTopic, mana yang menghasilkan topik paling mudah
diberi nama dan paling stabil di tiap portal?

**Yang TIDAK diklaim:** akurasi faktual / kredibilitas editorial. Data teks tidak bisa
membuktikan itu. Kata "reliabel" hanya boleh muncul sebagai catatan bahwa aspek tersebut
di luar jangkauan metode.

---

## 3. Istilah (dipakai konsisten di laporan)

| Istilah | Arti di proyek ini |
|---|---|
| **Portal** | Satu merek berita (CNBC Indonesia, detik, Kompas, …). Bukan rubrik. |
| **Rubrik** | Kanal topik di dalam portal (mis. `inet`, `tekno`, `tech`). |
| **Sumber** | Satu pasangan portal+rubrik yang di-scrape oleh satu orang. |
| **Kesesuaian agenda** | Kemiripan pola waktu antara porsi pemberitaan sebuah topik dan minat pencarian publik untuk topik itu. Diukur dengan korelasi peringkat (Spearman). |
| **Topik** | Klaster dokumen hasil model, diberi nama manual. |
| **Dokumen** | Satu artikel yang lolos pipeline (bukan halaman galeri/video tanpa teks). |

---

## 4. Aturan main (wajib sama untuk semua orang)

Tanpa aturan seragam, perbandingan antarportal tidak sah.

1. **Jendela waktu:** `2026-02-01` s.d. `2026-11-30` (10 bulan).
   Scrape mundur sampai tanggal artikel < `2026-02-01`, lalu berhenti.
   Kalau portal tidak sanggup sampai 10 bulan, **catat cakupan sebenarnya** —
   jendela final = irisan semua portal.
2. **Definisi dokumen:** artikel berita berbadan teks. Buang halaman galeri foto,
   halaman video, halaman indeks, dan artikel sindikasi tanpa paragraf.
3. **Skema CSV** (nama kolom persis):
   `date,link,title,text,source`
   - `date` = `YYYY-MM-DD` (tanggal terbit)
   - `source` = nama portal, huruf kecil (mis. `detik`, `kompas`)
4. **Duplikat:** buang berdasarkan ID artikel di URL, lalu berdasarkan `title` yang
   dinormalisasi. Dalam satu portal saja (antarportal tidak perlu).
5. **Filter panjang:** buang `text` < 600 karakter setelah pembersihan.
   Ini konvensi kita (±100 kata), bukan aturan literatur — tulis begitu di laporan.
6. **Rate limit:** maksimal 1 request/detik, `User-Agent` wajar, berhenti kalau
   kena 429/403 berulang. Jangan pernah paralel agresif.
7. **Log scraping** (wajib dilampirkan tiap orang): tanggal scrape, rentang tanggal
   artikel yang didapat, jumlah URL dicoba, jumlah dokumen jadi, jumlah gagal.

---

## 5. Pembagian kerja

| # | Portal | Rubrik | Status teknis (dicek 16 Nov 2026) |
|---|---|---|---|
| 1 | detik | `inet.detik.com` | **TERVERIFIKASI** — `?page=N` jalan, 20 artikel/halaman, ~500 halaman, data sampai Jan 2026 |
| 2 | CNBC Indonesia | `/tech` | **GAGAL otomatis** — `?page=N` diabaikan; sitemap hanya 5 hari–15 bulan, maks 100 URL |
| 3 | Kompas | `tekno.kompas.com` | **BELUM** — `?page=N` diabaikan; `indeks.kompas.com/?site=tekno` tidak konsisten |
| 4 | Liputan6 | `/tekno` | **GAGAL otomatis** — `?page=N` mengembalikan halaman identik |
| 5 | Okezone | `techno.okezone.com` | **BELUM** — link artikel relatif (`/read/…`), perlu diuji |
| 6 | Suara | `/tekno` | **GAGAL otomatis** — halaman dirender JavaScript |

Catatan: CNN Indonesia, Tempo, Kumparan **tidak dipakai** — CNN 404 di indeks dalam,
Tempo menolak (403), Kumparan JavaScript.

**Konsekuensi yang harus diterima:** hanya 1 dari 6 portal yang bisa di-scrape dengan
paginasi biasa. Sisanya butuh upaya tambahan per orang (cari endpoint internal,
sitemap, atau ganti portal). Ini pekerjaan nyata, bukan formalitas.

### Prosedur uji 5 menit sebelum commit ke satu portal

1. Ambil halaman 1 dan halaman 2 indeks; hitung URL artikel di masing-masing.
2. Kalau isinya **identik** → paginasi diabaikan, portal ini gagal.
3. Kalau **berbeda** → cek halaman 50: masih ada artikel? Berapa tanggalnya?
4. Ambil 1 artikel, pastikan badan teks bisa diambil dan tanggal terbit ada.
5. Baru tulis scraper-nya.

Kalau gagal di langkah 3–4, **ganti portal**, jangan akali dengan data lain.
Kandidat cadangan yang layak diuji: Tirto, Katadata, Selular, Tek.id, Antara (`/tekno`).

---

## 6. Setelah scraping: penyeragaman

1. Kumpulkan 6 CSV dengan skema sama.
2. Hitung N final per portal. **N terkecil menjadi patokan.**
   Subsampel tiap portal ke N itu (seed 42), supaya portal besar tidak mendominasi.
3. Terapkan pembersihan yang sama seperti notebook lama: buang dateline, caption,
   blok "Baca juga"/promosi, rapikan spasi, lowercase, hapus stopword + angka.
   Tanpa stemming (merusak "data pribadi", "kecerdasan buatan", nama produk).
4. Simpan daftar dokumen yang dibuang beserta alasannya (funnel).

---

## 7. Modelling (per portal, 3 model)

Dijalankan **terpisah untuk tiap portal**, lalu dibandingkan.

| Model | Input | Catatan |
|---|---|---|
| LDA | Count/bow, `sklearn.decomposition.LatentDirichletAllocation` | tanpa gensim, cukup |
| NMF | TF-IDF (`ngram 1–2`, `min_df=5`, `max_df=0.5`) | sama seperti run sebelumnya |
| BERTopic | embedding `BAAI/bge-m3`, `max_seq_length=2048`, HDBSCAN `min_cluster_size=30` | satu lengan saja (bukan dua) agar biaya terkendali |

Aturan perbandingan:
- **k disamakan** (pakai satu nilai `k`, mis. 12) untuk semua model & portal;
  laporkan `k*` hasil sweep sebagai informasi tambahan, bukan dasar perbandingan.
- Kata kunci diambil dari 10 kata teratas.
- BERTopic memakai `tokenize` yang sama dengan NMF untuk kata kunci (jangan dibedakan).

Beban: 6 portal × 3 model = 18 fit. Pada data ~5–10 ribu dokumen per portal,
ini masih di bawah batas 12 jam Kaggle.

---

## 8. Evaluasi

**Kualitas topik (seperti sebelumnya):**
- Coherence `u_mass` (fungsi sama untuk ketiga model)
- Topic diversity (proporsi kata unik di 10 teratas)
- Cakupan BERTopic (% dokumen outlier)

**Kesesuaian agenda (baru):**
1. Setiap topik dipetakan ke **satu** istilah dari daftar 30 kata yang sudah dibekukan
   sebelum modelling (aturan: kata kunci topik yang paling banyak beririsan).
2. Hitung porsi bulanan dokumen topik itu di portal tersebut.
3. Hitung Spearman ρ antara porsi bulanan dan minat pencarian bulanan untuk istilah itu.
4. Laporkan per portal: ρ rata-rata, 3 topik dengan ρ tertinggi, dan jumlah bulan.

Aturan anti-bias: daftar kata **tidak boleh** diubah setelah melihat hasil topik.
Kalau diubah, catat dan ulangi semuanya.

---

## 9. Protokol Google Trends

- Wilayah: Indonesia. Granularitas: **bulanan**. Rentang: sama dengan korpus.
- 30 istilah tetap (contoh): `ai`, `kecerdasan buatan`, `chatgpt`, `iphone`, `android`,
  `samsung`, `xiaomi`, `laptop`, `internet`, `5g`, `wifi`, `data pribadi`,
  `keamanan siber`, `hacker`, `judi online`, `pinjol`, `e-commerce`, `shopee`,
  `tokopedia`, `gojek`, `ojek online`, `mobil listrik`, `starlink`, `satelit`,
  `robot`, `bitcoin`, `kripto`, `netflix`, `whatsapp`, `telegram`.
- Trends membatasi 5 istilah per permintaan dan menormalkan tiap batch ke maksimumnya
  sendiri. Karena itu **setiap batch wajib menyertakan satu istilah jangkar**
  (mis. `internet`), lalu skala diselaraskan memakai istilah jangkar tersebut.
- Diunduh **manual** menjadi CSV (`term,month,interest`), bukan dari dalam notebook.
  `pytrends` tidak stabil (sering 429) dan bisa menggagalkan run.
- Simpan berkas mentah + tanggal unduh. Trends bisa berubah antar-waktu.

---

## 10. Luaran

1. `data/<portal>.csv` × 6 + `data/scrape_log.csv`
2. Tabel funnel per portal (jumlah mentah → bersih)
3. Tabel perbandingan model per portal (coherence, diversity, outlier)
4. Tabel topik + kata kunci + contoh judul + porsi
5. Tabel kesesuaian agenda (ρ per topik per portal)
6. Grafik: porsi topik bulanan vs minat pencarian (satu panel per portal)
7. Notebook Kaggle yang bisa dijalankan ulang

---

## 11. Batas dan risiko (harus ditulis di laporan)

- **Hanya 1 portal terverifikasi bisa di-scrape otomatis.** Kalau 6 portal gagal
  diverifikasi, turunkan jumlah sumber dan sebutkan alasannya — jangan mengarang data.
- **Jendela waktu bisa menyusut** ke irisan portal. Kalau < 6 bulan, korelasi bulanan
  lemah dan kesimpulan harus dilunakkan.
- **Trends mengukur minat pencarian, bukan kepentingan publik.** Pemberitaan bisa
  mendahului pencarian; korelasi bukan bukti kualitas jurnalistik.
- **Perbedaan panjang artikel antarportal** (1.500–3.100 karakter) memengaruhi jumlah
  token; filter 600 karakter dan N seimbang mengurangi, bukan menghilangkan, efek ini.
- **`u_mass` hanya bisa dibandingkan di dalam korpus ini**, bukan dengan paper lain.

---

## 12. Yang masih terbuka

| # | Pertanyaan | Usulan |
|---|---|---|
| 1 | Daftar 6 portal final | Ganti portal yang gagal uji 5 menit dengan kandidat cadangan; kunci sebelum scraping massal |
| 2 | Nilai `k` untuk perbandingan | 12, ditentukan sebelum melihat hasil |
| 3 | Jendela final | Ikuti irisan cakupan nyata setelah 6 portal selesai |
| 4 | Apakah hasil lama (CNBC 2022–2023) tetap dipakai | Tidak. Periode dan RQ berubah; jangan campur angka lama |
