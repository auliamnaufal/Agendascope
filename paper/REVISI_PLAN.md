# Rencana revisi paper (belum dieksekusi)

Dokumen ini daftar kerja untuk `paper/sections/*.md` → `paper/Final_Paper.docx`. Tidak ada berkas paper yang diubah saat rencana ini dibuat. Semua angka di bawah sudah dicek ulang terhadap `data_final/` dan `paper/data/facts.json`; angka lama paper yang disebut "cocok" tidak perlu disentuh.

Urutan pengerjaan yang disarankan: **B (koreksi fakta) dulu**, baru **A (tambahan)**, lalu rebuild docx dan render cek. B mengubah kalimat yang sudah ada; A menambah isi.

---

## A. Tambahan yang belum ada di paper

### A1. Label tim sudah selesai — paper masih menulis label "penulis"
**Masalah.** `results.md` baris 71 (caption Tabel @tab_topics) menulis *"Label diberikan penulis berdasarkan kata kunci teratas"*, dan `discussion.md` baris 25 menulis *"semua label dalam makalah ini berasal dari penulis berdasarkan kata kunci"*. Sejak Desember 2026 label diisi tim: **175 dari 180 topik** punya nama final di `data_final/labeling_guide_sheet.csv`.

**Yang ditambahkan**
- Methods, setelah bagian "Model topik", satu paragraf pendek: prosedur pelabelan tim (10 kata kunci + 5 judul contoh per topik, nama 2–4 kata, judul menang bila bertentangan dengan kata kunci, aturan kosakata seragam antarportal), dan kapan dilakukan (setelah ρ dihitung, lihat B2).
- Results §4, satu kalimat: 175/180 topik berlabel; 5 topik yang sengaja dikosongkan adalah konten non-teknologi (2 advertorial Transmart, 2 soal matematika, 1 Epstein files).

**Yang diganti**
- Caption @tab_topics → *"Tiga topik NMF terbesar per portal beserta porsinya terhadap 3.907 dokumen portal. Nama topik adalah label final tim; kata kunci teratas dalam tanda kurung."*
- Isi kolom "Topik" @tab_topics diganti label tim (lihat tabel di bawah, kolom "label tim").
- `discussion.md` (f) kalimat "semua label … berasal dari penulis" dihapus/diganti.

| Portal | Peringkat | Label tim yang dipakai | Porsi |
|---|---|---|---|
| CNBC | 1 | Sains antariksa | 16,2% |
| CNBC | 2 | Infrastruktur digital | 14,7% |
| CNBC | 3 | Keamanan siber | 11,1% |
| detikInet | 1 | Sains antariksa dan bumi | 16,9% |
| detikInet | 2 | HP Android dan gadget | 14,6% |
| detikInet | 3 | Geopolitik dan perang Iran | 11,8% |
| Kompas | 1 | AI Generatif | 22,2% |
| Kompas | 2 | WhatsApp | 17,1% |
| Kompas | 3 | Peluncuran gadget baru | 12,6% |
| Liputan6 | 1 | HP dan ponsel | 14,9% |
| Liputan6 | 2 | Layanan dan transformasi digital | 14,5% |
| Liputan6 | 3 | WhatsApp | 14,3% |
| Suara | 1 | AI & bisnis digital Indonesia | 19,6% |
| Suara | 2 | Aplikasi, medsos, dan regulasi anak | 17,2% |
| Suara | 3 | Rekomendasi HP murah | 11,6% |

Catatan: label "WhatsApp" muncul dua kali karena dua topik berbeda (Kompas NMF t5 dan Liputan6 NMF t6) memang diberi nama sama oleh tim. Di tabel itu wajar; di narasi sebut portalnya.

### A2. Komposisi tema per portal (analisis baru, siap dipakai)
Dari `data_final/topic_categories.csv` (11 tema tetap, NMF sebagai acuan): Gawai & smartphone mendominasi 4/5 portal (Kompas, detikInet, Liputan6, Suara); CNBC didominasi Sains & lingkungan (21%). Ini memperkuat klaim "rubrik tidak homogen" yang sekarang hanya didukung tiga topik teratas.

**Yang ditambahkan**
- Satu tabel baru (mis. `tab_kategori`, 5 baris × 6 kolom kategoriterbesar) **atau** satu gambar batang bertumpuk. Pilih tabel: lebih murah, tidak perlu `make_figures.py` baru.
- Satu paragraf di Results §4 dan satu kalimat di Discussion §"Kontras antarportal".

### A3. Dasbor AgendaScope tidak disebut sama sekali
`grep -rn "dasbor\|dashboard\|AgendaScope" paper/sections/` → kosong. Padahal dasbor adalah artefak implementasi dan bahan demo (20% nilai).

**Yang ditambahkan**
- Satu paragraf di akhir Methods ("Implementasi"): satu berkas HTML offline, dibangun dari `data_final/` dengan `web/build.py`, lima halaman (Ringkasan, Agenda portal, Minat publik, Uji artikel, Metodologi), dan pengklasifikasi teks ringan berbasis 10 kata kunci NMF (bukan model penuh — harus dinyatakan apa adanya).
- Satu gambar tangkapan layar halaman Ringkasan (`fig_dasbor`). Ini juga jawaban siap kalau penguji bertanya "mana implementasinya?".
- Opsional: satu kalimat di Introduction pada daftar kontribusi.

### A4. Temuan AI memakai nilai maksimum lintas model — sebut versi NMF
Angka "AI positif di kelima portal (0,33–0,78)" adalah **maksimum tiap portal di antara tiga model** (caption @fig_heatmap sudah menyebut ini sebagai ringkasan optimistis). Pada model acuan NMF hasilnya **4 dari 5**: Kompas +0,54, Suara +0,40, Liputan6 +0,31, detikInet +0,05, CNBC −0,06.

**Yang ditambahkan** di Results §5 atau Discussion: satu kalimat, misalnya
> Dengan model acuan NMF, arahnya tetap positif di empat portal (0,05–0,54); CNBC satu-satunya yang negatif (−0,06), sehingga klaim "seluruh portal" hanya berlaku bila memakai topik AI terbaik lintas model.

Ini juga yang ditampilkan dasbor, jadi paper dan demo akan konsisten.

---

## B. Yang salah dan harus dikoreksi

### B1. Asal-usul Trends di `methods.md` baris 17 — dua klaim keliru
Teks sekarang: *"Deret diunduh manual … pada 22 November 2026"* dan *"Keterbatasan ini berlaku pada data kami: `kecerdasan buatan`, `keamanan siber`, dan `kripto` bernilai mendekati nol pada semua bulan karena diunduh dalam satu batch dengan istilah yang jauh lebih populer."*

Faktanya (lihat `google_trend/trends_meta.json` dan `trends_anchor_qc.csv`):
- Data diunduh **dengan `pytrends`**, bukan manual, dalam **8 batch** (5,5,5,5,5,5,5,2 istilah), tiap batch memuat jangkar `internet`.
- Skala tiap batch diselaraskan ke jangkar: rata-rata `internet` disamakan ke 5,85 pada skala 0–100 (faktor 0,083–0,284; korelasi jangkar 0,90–1,00).
- Tiga istilah itu tetap ~0 karena **volumenya sangat kecil dibanding istilah lain di batch yang sama** (`ai`, `internet`), sehingga setelah normalisasi dalam batch nilainya jatuh di bawah resolusi bilangan bulat, dan penyelarasan jangkar tidak mengembalikannya.

**Kalimat pengganti (usul)**
> Deret diunduh dengan `pytrends` untuk wilayah Indonesia pada 22 November 2026 dalam 8 permintaan (maksimal lima istilah per permintaan), lalu dibekukan; notebook tidak mengakses Google Trends. Karena Trends menormalkan tiap permintaan ke nilai maksimumnya sendiri, setiap permintaan memuat istilah jangkar `internet` dan skala tiap permintaan diselaraskan ke rata-rata jangkar tersebut (faktor 0,083–0,284; korelasi deret jangkar antarpermintaan 0,90–1,00). Data mingguan dirata-ratakan per bulan sehingga tersisa 11 titik bulanan. Penyelarasan jangkar tidak mengembalikan istilah yang volumenya jauh di bawah istilah terpopuler dalam satu permintaan: `kecerdasan buatan`, `keamanan siber`, dan `kripto` tetap bernilai di bawah 0,5 pada skala 0–100 sepanjang periode dan tidak dapat dipakai untuk korelasi.

### B2. `discussion.md` (f) — klaim urutan pelabelan sekarang tidak benar
Teks sekarang: *"Lembar pelabelan topik belum diisi sebelum ρ terlihat, sehingga ada risiko bias."*

Faktanya: label baru diisi **setelah** ρ dihitung (Desember 2026). Risikonya justru sebaliknya — label bisa dipengaruhi pengetahuan tentang ρ. Pernyataan ini harus jujur:

**Kalimat pengganti (usul)**
> Label topik diisi tim setelah nilai ρ diketahui, sehingga label dapat dipengaruhi pengetahuan tentang hasil korelasi. ρ sendiri tidak bergantung pada label (pemetaan topik ke istilah hanya memakai kata kunci), dan semua tabel melaporkan aturan tetap (tiga topik terbesar per portal, seluruh model ditampilkan), sehingga topik tidak dipilih berdasarkan ρ. Tetap disarankan pelabelan buta oleh anotator yang belum melihat ρ pada penelitian berikutnya.

### B3. `conclusion.md` "Future work" menyarankan hal yang sudah dikerjakan
Teks sekarang: *"mengunduh Trends dengan granularitas mingguan, memakai istilah jangkar pada tiap batch…"*. Keduanya **sudah** dipakai (data mingguan, jangkar `internet` di tiap batch).

**Kalimat pengganti (usul)**
> Pertama, mengulang unduhan Trends dengan resolusi lebih tinggi (misalnya jangkar berfrekuensi menengah per batch dan beberapa kali unduhan untuk meredam galat pengambilan sampel pada istilah berfrekuensi rendah) serta menguji hubungan berjeda (*lead-lag*) agar jumlah titik dan arah hubungan dapat dinilai.

### B4. Angka kontaminasi belum menyebut model
`results.md` §4 dan `discussion.md` menyebut "advertorial … dan kode redeem gim (Suara)" tanpa angka. Kalau angka dimasukkan, **wajib menyebut model**: 11,1% dokumen Suara berkategori non-teknologi pada **NMF** (model acuan), tetapi sampai 19,2% pada **LDA**. Menulis "hingga 19%" tanpa model akan ditanya penguji dan tampak tidak konsisten dengan tabel.

### B6. Jendela November tidak identik antara korpus dan Trends
Korpus berhenti 16 November; `google_trend/trends_meta.json` mencatat unduhan sampai **21 November**, sehingga nilai Trends November adalah rata-rata 21 hari sementara porsi berita November hanya 16 hari. Titik terakhir karenanya membandingkan dua panjang jendela yang berbeda.

**Yang ditambahkan** di Methods (satu kalimat) dan di Discussion (a): *"Titik bulan November membandingkan 16 hari pemberitaan dengan 21 hari data pencarian."* Kalau mau dihilangkan sepenuhnya, alternatifnya membuang titik November dari perhitungan ρ — itu mengubah semua angka (94 topik, 3 signifikan), jadi jangan dilakukan tanpa menghitung ulang seluruh tabel.

### B7. Kecil tapi mencolok
- `results.md` §5: "Tiga istilah Trends … bernilai mendekati nol akibat penskalaan *batch*" — setelah B1, ubah menjadi "jatuh di bawah resolusi setelah normalisasi dalam batch".
- `discussion.md` (b) memuat kalimat yang sama; samakan.
- Pastikan ejaan label di paper persis seperti `data_final/labeling_guide_sheet.csv` (contoh: "iPhone", bukan "Iphone"; "Infrastruktur", bukan "Infarstruktur").

---

## C. Angka yang wajib konsisten (jangan diubah tanpa data baru)

| Angka | Nilai | Sumber |
|---|---|---|
| Dokumen | 3.907/portal · 19.535 total | `funnel.csv` |
| Jendela | 1 Jan – 16 Nov 2026, 11 bulan | `doc_topics.csv` |
| Topik | 180 (5 × 3 × 12) | `topics.csv` |
| Topik ber-ρ | 94 (LDA 34, NMF 33, BERTopic 27) | `agenda_fit_summary.csv` |
| Signifikan q<0,05 | 3 | idem |
| Rata-rata ρ portal | detik +0,143 · Liputan6 +0,134 · Kompas +0,093 · CNBC +0,008 · Suara −0,053 | idem |
| Rata-rata ρ model | LDA +0,120 · NMF +0,054 · BERTopic +0,021 | idem |
| u_mass / diversity | LDA −1,401/0,790 · NMF −1,258/0,910 · BERTopic −1,441/0,888 · outlier 21,9% | `model_eval.csv` |
| Label final | 175/180 | `labeling_guide_sheet.csv` |

Sudah dicek: seluruh angka pada `abstract.md`, `results.md`, `discussion.md`, `conclusion.md` cocok dengan sumber di atas. Tidak ada angka yang perlu diubah selain yang disebut di B.

---

## D. Kesesuaian dengan rubrik (60% laporan)

| Kriteria | Status sekarang | Tindakan |
|---|---|---|
| Problem statement, dataset, metode | Kuat | Tidak ada |
| Metrik evaluasi & komparasi model | Kuat (@tab_compare, @tab_eval) | Tidak ada |
| **Error analysis** | Tersebar di §4, §5, Discussion (c)(e) | **Konsolidasi** jadi satu subbagian "Analisis kesalahan": 3 salah peta terdokumentasi, kontaminasi rubrik + angkanya (A2/B4), celah stopword (`dikutip`, `detikinet`, `utama`), klaster gabungan detikInet BERTopic (39% dokumen dalam satu topik) |
| Penulisan, struktur, kode | Kuat | A3 menutup "kode/implementasi" |
| Demo pipeline (20% presentasi) | Di luar paper | A3 memberi bukti tertulis + gambar |

Catatan untuk error analysis: klaster raksasa detikInet BERTopic (1.528 dokumen = 39%, label tim "Teknologi Konsumen") adalah bukti bagus bahwa BERTopic bisa gagal memisah, dan menjelaskan mengapa porsi kategori detikInet pada BERTopic tidak bisa dibandingkan langsung dengan NMF.

---

## E. Urutan kerja (setelah disetujui)

1. Sunting `methods.md` (B1, lalu paragraf pelabelan A1, lalu paragraf implementasi A3).
2. Sunting `results.md` (@tab_topics + caption A1, @tab_kategori A2, angka kontaminasi B4, istilah Trends B5).
3. Sunting `discussion.md` (f → B2, (b) B5, kontras antarportal A2, error analysis §D).
4. Sunting `conclusion.md` (B3) dan `abstract.md` (opsional: sebut label tim).
5. `python3 paper/build_docx.py` → `paper/Final_Paper.docx`, lalu render ke PDF dan cek halaman (tabel tidak terpotong, gambar tidak melebihi margin).
6. Cek akhir: `grep -rn "Infarstruktur\|Iphone " paper/sections/` harus kosong; hitung ulang semua angka tabel terhadap `data_final/`.
