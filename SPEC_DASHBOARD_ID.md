# Spek v2: AgendaScope — Dasbor Intelijen Agenda Media Teknologi

> **Revisi V4 (Desember 2026).** Spek di bawah ditulis untuk hasil v3 (3 model, 180 topik, ρ bulanan) dan tampilan awal. Dasbor sekarang memakai hasil notebook V4: 7 model (412 topik), korelasi mingguan per tema dengan ρΔ dan lag, uji kelayakan tema, Kendall W untuk urutan portal (tidak diklaim karena W = 0,37), dan "Coba artikel" memakai NMF sungguhan dari `web/demo_model/`. Tampilan mengikuti desain terbaru di `web/template.html`. Angka di tabel status dan kasus uji di bawah sudah tidak berlaku; rujukan angka terkini ada di `README.md` dan `data_final/README.md`.


Status: siap dikerjakan agen · menggantikan spek v1 (dasbor tugas kuliah) · bahasa UI: Indonesia

Kosakata domain mengikuti `RENCANA_UAS_6_SUMBER.md`: **Portal**, **Rubrik**, **Dokumen**, **Topik**, **Kesesuaian agenda**, **N seimbang**, **Jendela**. Tambahan di spek ini: **Kategori** (pengelompokan topik ke 11 tema tetap) dan **Label** (nama topik yang ditulis manual oleh tim).

---

## Problem Statement

Tim *business intelligence* (BI) di perusahaan teknologi, agensi PR, atau perusahaan media perlu tahu tiga hal sebelum mengambil keputusan penempatan konten atau pemantauan merek: apa yang diberitakan tiap portal teknologi, apakah pemberitaan portal mengikuti minat publik, dan di portal mana sebuah konten paling cocok. Hasil riset kelompok sudah menjawab pertanyaan itu (19.535 dokumen, 180 topik, 94 topik dibandingkan dengan Google Trends), tetapi tersebar di notebook, CSV, dan PNG. Dasbor v1 menampilkan semua angka sekaligus, sehingga padat, sulit dibaca, memakai label draf yang ternyata salah di banyak baris, dan tidak menunjukkan seberapa yakin sebuah angka boleh dipercaya.

## Solution

Satu dasbor web statis yang dibuka tanpa instalasi dan tanpa internet. Setiap halaman menjawab satu pertanyaan bisnis, dengan maksimal dua sampai tiga tampilan, jawaban tertulis di bagian atas, dan detail baru muncul ketika diminta (panel samping). Setiap angka statistik diberi label keyakinan. Data yang belum siap (label tim, deret Google Trends) ditampilkan sebagai status "menunggu", bukan diisi tebakan.

Lima halaman:

| Halaman | Pertanyaan bisnis | Tampilan |
|---|---|---|
| Ringkasan | Portal mana yang agendanya paling sejalan dengan minat publik? | Kalimat jawaban, 4 KPI, peringkat ρ per portal, 3 temuan utama |
| Agenda portal | Apa yang diberitakan tiap portal? | Komposisi kategori per portal (batang 100%), daftar 12 topik portal terpilih |
| Minat publik | Topik mana yang naik-turun bersama pencarian Google? | Peta panas portal × istilah, grafik tren topik terpilih, ringkasan sinyal |
| Uji artikel | Di portal mana konten saya paling cocok? | Input teks, hasil kecocokan per portal, jejak pipeline (dilipat) |
| Metodologi | Seberapa bisa angka ini dipercaya? | Alur analisis, kualitas model, data per portal, catatan keandalan |

Detail satu topik selalu dibuka di **panel samping** (dari daftar, peta panas, hasil uji, atau pencarian global), bukan di halaman tersendiri.

## User Stories

1. Sebagai analis BI, saya ingin membaca jawaban utama dalam satu kalimat di halaman pertama, agar saya bisa melapor ke atasan tanpa membuka grafik.
2. Sebagai analis BI, saya ingin melihat jumlah artikel, periode, jumlah topik, dan jumlah sinyal kuat sebagai angka besar, agar saya langsung tahu skala dan kekuatan bukti.
3. Sebagai analis BI, saya ingin melihat peringkat portal berdasarkan kesesuaian agenda, agar saya tahu portal mana yang paling responsif terhadap minat publik.
4. Sebagai analis BI, saya ingin melihat nilai tiap model di samping rata-ratanya, agar saya tahu apakah peringkat portal stabil antarmodel.
5. Sebagai analis BI, saya ingin membaca tiga temuan utama dengan tautan ke halaman pendukungnya, agar saya bisa menelusuri bukti tiap klaim.
6. Sebagai manajer PR, saya ingin melihat komposisi tema tiap portal dalam satu grafik, agar saya bisa membandingkan fokus redaksi antarportal.
7. Sebagai manajer PR, saya ingin mengklik sebuah portal dan melihat 12 topiknya diurutkan dari yang terbesar, agar saya tahu isi konkret di balik kategori.
8. Sebagai manajer PR, saya ingin berganti model (NMF, LDA, BERTopic) dengan satu klik, agar saya bisa memeriksa apakah gambaran komposisi bergantung pada model.
9. Sebagai analis BI, saya ingin melihat porsi dokumen yang tidak terklaster saat memakai BERTopic, agar saya tidak salah membaca total.
10. Sebagai analis merek, saya ingin melihat peta panas portal × istilah Google Trends, agar saya tahu tema mana yang selaras dengan pencarian di tiap portal.
11. Sebagai analis merek, saya ingin memilih antara "model terpilih" dan "terbaik lintas model", dengan peringatan bahwa mode kedua lebih optimistis, agar saya tidak menyajikan angka yang dipilih-pilih.
12. Sebagai analis merek, saya ingin mengklik sel peta panas dan melihat grafik porsi bulanan topiknya, agar saya bisa melihat pola, bukan hanya angka korelasi.
13. Sebagai analis merek, saya ingin garis minat Google Trends ditumpuk di grafik yang sama ketika datanya tersedia, agar kesesuaian terlihat langsung.
14. Sebagai analis BI, saya ingin setiap ρ diberi label keyakinan (signifikan, indikatif, lemah) dengan penjelasan saat kursor diarahkan, agar saya tidak melaporkan korelasi lemah sebagai fakta.
15. Sebagai analis BI, saya ingin diperingatkan ketika pemetaan topik ke istilah Trends bertumpu pada kata kunci peringkat bawah, agar saya tahu korelasi itu rawan salah.
16. Sebagai analis BI, saya ingin membuka daftar lengkap topik terpetakan hanya bila perlu, agar halaman tetap ringkas.
17. Sebagai manajer PR, saya ingin menempel draf siaran pers dan langsung melihat portal dan topik yang paling cocok, agar saya bisa memilih media sasaran.
18. Sebagai manajer PR, saya ingin melihat tingkat keyakinan kecocokan per portal, agar saya tahu kapan hasilnya bisa diandalkan.
19. Sebagai manajer PR, saya ingin diberi tahu bila teks saya terlalu pendek atau tidak cocok dengan topik mana pun, agar saya tidak mendapat hasil palsu.
20. Sebagai manajer PR, saya ingin diperingatkan bila konten saya paling mirip topik non-teknologi (advertorial, kode redeem), agar saya sadar posisinya.
21. Sebagai dosen penguji, saya ingin membuka jejak pipeline pada teks uji (pembersihan, tokenisasi, stopword, kata yang cocok), agar pilihan preprocessing bisa dipertanyakan secara langsung.
22. Sebagai analis BI, saya ingin mencari merek atau tema (mis. "iphone", "5g") dari menu samping, agar saya bisa langsung membuka topik yang relevan di semua portal.
23. Sebagai analis BI, saya ingin panel detail topik menampilkan dokumen, porsi, peringkat, kata kunci, tren bulanan, kaitan Trends, dan judul contoh, agar satu topik bisa dipahami tanpa pindah halaman.
24. Sebagai analis BI, saya ingin melihat status data (label tim, kategori, deret Trends) di menu samping, agar saya tahu bagian mana yang masih sementara.
25. Sebagai analis BI, saya ingin topik tanpa label final ditampilkan dengan kata kunci teratasnya, bukan nama tebakan, agar tidak ada label keliru yang ikut terbawa ke laporan.
26. Sebagai analis BI, saya ingin melihat kualitas tiap model per portal dalam satu tabel ringkas dengan penjelasan bahasa awam, agar saya paham alasan NMF dipakai sebagai acuan.
27. Sebagai analis BI, saya ingin melihat berapa persen artikel tiap portal yang dipakai setelah penyeimbangan, agar saya paham harga dari perbandingan yang adil.
28. Sebagai analis BI, saya ingin melihat daftar konten non-teknologi per portal, agar saya bisa mengecualikannya saat menilai agenda teknologi.
29. Sebagai analis BI, saya ingin membaca batasan statistik dan contoh pemetaan yang meleset di satu tempat, agar laporan saya tidak berlebihan.
30. Sebagai presenter, saya ingin membuka halaman tertentu lewat tautan langsung (mis. `#minat`), agar demo bisa melompat ke bagian yang ditanyakan penguji.
31. Sebagai presenter, saya ingin dasbor tetap rapi di layar laptop sempit dan proyektor, agar demo tidak bergantung pada ukuran layar.
32. Sebagai anggota tim, saya ingin label final, kategori, dan data Trends masuk ke dasbor cukup dengan menjalankan ulang satu perintah build, agar pembaruan tidak butuh mengedit kode.

## Implementation Decisions

**Arsitektur**
- Satu berkas HTML statis yang memuat semua data (±230 KB). Tidak ada backend, CDN, atau font eksternal. Grafik digambar sebagai SVG buatan sendiri.
- Dasbor dibangun oleh satu skrip build dari folder data final (`data_final/`). Template dan data dipisah: template berisi tampilan, build menyisipkan satu objek data. Setiap perubahan data cukup dengan build ulang.
- Navigasi memakai fragmen URL (`#ringkasan`, `#agenda`, `#minat`, `#uji`, `#metodologi`), sehingga tombol kembali di browser dan tautan langsung berfungsi.

**Prinsip tampilan** (dari panduan Tableau dan Microsoft Power BI)
- Tiap halaman menjawab satu pertanyaan bisnis, dengan judul berupa pertanyaan dan subjudul berupa jawaban atau cara membaca.
- Tampilan terpenting diletakkan di kiri atas. Maksimal 2–3 tampilan per halaman, sisanya disembunyikan dalam panel samping atau bagian yang bisa dibuka.
- Angka kunci memakai kartu angka besar beserta konteksnya.
- Hanya grafik batang, batang bertumpuk 100%, peta panas, dan garis. Tidak ada pie, gauge, atau grafik 3D.
- Warna portal tetap di semua halaman (Kompas biru, CNBC merah, detikInet hijau, Liputan6 ungu, Suara jingga). Warna kategori juga tetap. Warna merah–biru hanya dipakai untuk korelasi negatif–positif.
- Format angka Indonesia (koma desimal, titik ribuan), ρ dua desimal dengan tanda.
- Tata letak: menu samping tetap (lebar 240 px) berisi navigasi, pencarian global, dan status data. Pada layar < 1100 px, menu pindah ke atas dan grid menjadi satu kolom.

**Kontrak data** (bentuk yang disepakati, bukan nama berkas)
- Topik: portal, model, nomor topik, 10 kata kunci berperingkat, jumlah dokumen, label final tim (boleh kosong), kategori, 5 judul contoh, istilah Trends (boleh kosong), kata kunci yang cocok dengan istilah, bobot kecocokan peringkat, ρ, p, q (Benjamini–Hochberg), jumlah bulan.
- Porsi bulanan per topik (11 nilai, urut bulan), outlier per portal × model, evaluasi model (u_mass, diversity, outlier), ringkasan agenda per portal × model, funnel per portal, daftar stopword, median karakter per portal.
- Deret Google Trends: istilah → bulan → minat. Boleh tidak ada. Bila tidak ada, dasbor menampilkan porsi saja dengan catatan "menyusul".

**Aturan label dan kategori**
- Dasbor hanya memakai **label final tim**, dari kolom `label` di lembar pelabelan atau `label_final_tim` di lembar panduan. Saran label dari panduan **tidak pernah** ditampilkan sebagai nama topik. Topik tanpa label final ditampilkan dengan tiga kata kunci teratas tanpa frasa ganda (mis. "ai · model · perusahaan").
- Kategori memakai taksonomi tetap berisi 11 tema: AI & komputasi; Gawai & smartphone; Aplikasi & platform; Telekomunikasi & infrastruktur; Regulasi & kebijakan digital; Keamanan siber; Bisnis, pasar & geopolitik; Game & esports; Sains & lingkungan; Non-teknologi / kontaminasi; Campuran / perlu cek. Untuk BERTopic ditambah "Tidak terklaster".
- Kategori disimpan di satu berkas yang bisa diedit tim, dengan kolom `sumber` berisi `otomatis` atau `tim`. Isi awalnya ditebak sekali dari saran label yang sudah diaudit. Build menolak kategori di luar taksonomi. Dasbor menampilkan "kategori otomatis sementara" selama masih ada baris `otomatis`.
- Kode redeem game, advertorial, konten ucapan, soal sekolah, dan sepak bola masuk Non-teknologi, sesuai batasan #4 di laporan.

**Aturan keyakinan statistik**
- `signifikan`: q < 0,05 setelah koreksi Benjamini–Hochberg. `indikatif`: p < 0,05 tetapi q ≥ 0,05. `lemah`: selain itu. `tanpa ρ`: topik tidak terpetakan.
- "Pemetaan lemah" ditandai bila istilah Trends hanya cocok dengan kata kunci peringkat ≥ 5 (bobot kecocokan ≤ 0,2).
- Peringkat portal memakai rata-rata ρ dari 3 model, sama dengan laporan. Temuan "AI selaras di semua portal" wajib menyebut dua angka: lintas model (5/5) dan NMF saja (4/5, CNBC −0,06), karena nilai lintas model memilih yang tertinggi.
- Semua kalimat temuan dihitung dari data saat render, bukan teks tetap. Kalimat ikut berubah bila label, kategori, atau Trends diperbarui.

**Uji artikel (klasifikasi ringan)**
- Teks dibersihkan dengan aturan baris umum notebook (URL, email, "Baca juga", kredit penulis), lalu ditokenisasi persis seperti pipeline: huruf kecil, tanda hubung digabung, angka murni dibuang, token ≥ 2 huruf, stopword (842 kata, termasuk varian tanpa tanda hubung), tanpa stemming.
- Skor topik = Σ (porsi kata frasa kunci yang ada di teks) × (1 + 1/peringkat), atas 10 kata kunci topik NMF. Teks dinilai terhadap 12 topik NMF di **setiap** portal, lalu portal diurutkan menurut skor terbaiknya.
- Keyakinan: Tinggi bila skor ≥ 5 dan ≥ 1,5 × skor topik kedua; Sedang bila skor ≥ 2,5; selain itu Rendah. Bila semua portal Rendah, hasilnya "Sinyal lemah". Bila token bermakna < 15, muncul pesan "teks terlalu pendek".
- UI menyebut metode ini sebagai pendekatan ringan, bukan model penuh. BERTopic dan embedding tidak dijalankan di browser.

**Interaksi**
- Filter model berlaku untuk halaman Agenda, Minat, dan pencarian. Pilihannya berupa tombol segmen, bukan dropdown.
- Sel peta panas dan baris tabel bisa diklik untuk mengganti topik terpilih. Daftar topik, hasil uji, dan hasil pencarian membuka panel samping. Panel samping ditutup dengan Esc, klik latar, atau tombol ×.
- Teks di halaman Uji artikel tetap tersimpan saat pindah halaman.

## Testing Decisions

- **Seam tunggal:** berkas dasbor hasil build yang dibuka di browser sungguhan. Pipeline Python yang sudah diuji dengan 38 tes pytest tetap menjadi sumber kebenaran angka. Dasbor tidak menghitung ulang statistik, hanya menyajikan dan mengagregasi.
- **Tes yang baik** memeriksa perilaku luar: halaman dirender tanpa error konsol, angka di layar sama dengan berkas hasil, klik dan filter mengubah tampilan yang benar, dan uji artikel memberi topik yang diharapkan. Tes tidak memeriksa struktur DOM atau CSS.
- **Kasus wajib setelah setiap build:**
  1. Kelima halaman dirender tanpa error konsol dan tanpa gulir horizontal pada lebar 1440 px dan 400 px.
  2. Ringkasan menampilkan detikInet +0,14, Liputan6 +0,13, Suara −0,05, dan 3/94 sinyal kuat.
  3. Contoh "Regulasi AI" → Kompas, topik AI. "Harga iPhone" → Kompas, topik harga iPhone. "Advertorial" → detikInet, topik Transmart (non-teknologi). "Kode redeem" → Suara, topik FC Mobile (non-teknologi).
  4. Teks pendek (< 15 token bermakna) → pesan "terlalu pendek". Teks di luar topik (mis. resep masakan) → "Sinyal lemah".
  5. Pencarian "5g" menampilkan topik Liputan6 dan detikInet, dan klik membuka panel samping dengan judul topik itu.
  6. Build menolak kategori yang tidak ada di taksonomi.
- **Prior art:** tes pytest modul pipeline (`cleaning`, `tokens`, `agenda`, dan lainnya) untuk kebenaran angka. Pemeriksaan dasbor memakai browser headless untuk tangkapan layar, log konsol, dan interaksi.

## Out of Scope

- Menjalankan ulang LDA, NMF, atau BERTopic, atau menghitung embedding di browser.
- Scraping baru, perbaikan scraper Suara, unduh ulang Trends November penuh, dan uji stabilitas multi-seed.
- Login, basis data, backend, unggah berkas, dan ekspor PDF.
- Mengubah aturan pemetaan topik → istilah atau ambang statistik. Keputusan itu milik metode penelitian dan harus ditulis di laporan bila diubah.
- Klaim akurasi faktual atau kredibilitas redaksi portal.

## Further Notes

### Status kesiapan

| Item | Status | Dampak di dasbor |
|---|---|---|
| Artikel, model, evaluasi, ρ, porsi bulanan | Siap (`data_final/`) | Semua halaman berfungsi |
| Label topik final | **175/180 terisi** (5 topik JUNK dikosongkan) | 5 topik itu tampil dengan kata kunci teratas |
| Kategori | **Terverifikasi** (180/180, `sumber=tim`) | Komposisi agenda dipakai sebagai temuan |
| Deret Google Trends (`data_final/trends.csv`) | **Tersedia** (30 istilah × 11 bulan) | Grafik menampilkan overlay minat publik |

### Cara memperbarui
1. Label final: isi kolom `label_final_tim` di `data_final/labeling_guide_sheet.csv`.
2. Kategori: periksa `data_final/topic_categories.csv`, perbaiki kolom `kategori`, lalu ubah `sumber` menjadi `tim`.
3. Trends: simpan sebagai `data_final/trends.csv` (kolom `term,month,interest`).
4. Jalankan `python3 web/build.py`, lalu buka `web/index.html`.

### Keputusan pelabelan (Desember 2026)
- Lembar hasil kerja tim (`labeling_guide_sheet - labeling_guide_sheet_filled.csv`) disalin ke `data_final/labeling_guide_sheet.csv` sebagai sumber label.
- **175 dari 180** topik berlabel. Lima topik yang dikosongkan sengaja (dua advertorial Transmart, dua soal matematika, satu Epstein files) tetap ditampilkan dengan kata kunci teratas, bukan nama karangan.
- **55 label dirapikan** tanpa mengubah makna: salah ketik ("Infarstruktur" → "Infrastruktur", "Regsitrasi" → "Registrasi"), merek ("Iphone" → "iPhone", "Tips WIfi" → "Tips WiFi kencang"), kapital awal, dan spasi ganda. Daftar lengkapnya di `data_final/labeling_label_normalization.csv`.
- **Empat pasang nama ganda** dalam satu portal dan model dibiarkan apa adanya karena itu tulisan tim: Kompas NMF t2 dan t6 ("Update Harga Gadget"), Liputan6 LDA t4 dan t6 ("Jaringan 5G"), Liputan6 LDA t8 dan t9 ("Peluncuran gadget baru"), Suara LDA t7 dan t8 ("Kode redeem Free Fire [kontaminasi]").
- Kategori diturunkan dari label final ditambah judul contoh. Topik gabungan yang tidak bisa dipetakan ke satu tema diberi "Campuran / perlu cek": detikInet BERTopic t0 (klaster raksasa 1.528 dokumen, 39%) dan t2.

### Temuan audit yang memengaruhi tim
Saran label di lembar panduan salah di 64 baris (contoh: Liputan6 NMF t8 adalah topik AI, bukan "ekosistem Apple"; t11 adalah laptop; CNBC NMF t7 adalah kekayaan Elon Musk, bukan "AI generatif"). Semua sudah dikoreksi, dan daftar perubahannya ada di `data_final/labeling_guide_corrections.csv`. Bila tim sudah mengunggah panduan lama ke Google Sheets, cocokkan dengan daftar ini.
