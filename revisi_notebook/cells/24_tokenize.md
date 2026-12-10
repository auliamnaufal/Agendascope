## 5. Tokenisasi untuk LDA / NMF / kata kunci BERTopic
Huruf kecil, tanpa angka murni, tanpa stopword, **tanpa stemming**.

Stopword terdiri atas empat lapis: (1) stopword umum bahasa Indonesia (NLTK), (2) istilah khas berita dan nama portal, dan (3) **stopword domain** yang ditemukan dari pemeriksaan kata kunci uji awal: satuan spesifikasi (`mp`, `gb`, `mah`, …), mata uang (`rp`, `usd`), dan akhiran tingkatan produk (`pro`, `max`, `ultra`, …) yang hanya mengulang nama merek, dan (4) **nama portal/redaksi** yang lolos ke kosakata (`detikinet`, `kompascom`, `liputan6com`, …; pada run v3 `detikinet` muncul sebagai kata khas detikInet). Sebelum tokenisasi, frasa `amerika serikat` dan `dolar AS` digabung menjadi satu token (`amerikaserikat`, `dolaras`), sehingga token `as` dapat dibuang tanpa kehilangan maknanya.

**Mengapa tanpa stemming?** Bahasa Indonesia bermorfologi aglutinatif: imbuhan sering mengubah makna, bukan sekadar bentuk (*pengguna* = orang, *penggunaan* = proses; *peretas* = pelaku, *peretasan* = kejadian). Stemming menyatukan semuanya menjadi *guna* atau *retas*, sehingga kata kunci topik kehilangan informasi. Konsekuensinya, sebagian topik memuat dua bentuk dari satu kata dasar. Hal ini diukur di §9c (L1).

**Dual-track.** Teks bertokenisasi ini hanya dipakai untuk model berbasis kata (LSA, NMF, PLSA, LDA, kata kunci BERTopic, BoW CombinedTM). Embedding bge-m3 menerima **teks utuh** (`text_clean`) tanpa penghapusan stopword, karena model transformer memakai urutan dan kata fungsi untuk memahami konteks.
