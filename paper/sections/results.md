## 1. Pengaturan Eksperimen

Seluruh eksperimen dijalankan dalam satu kali *run* penuh di Kaggle (GPU T4 × 2) dengan *seed* 42, dengan total waktu 1,521.9 detik. Setiap portal dimodelkan terpisah dengan tiga metode dan k = 12 topik: LDA pada hitungan kata [@blei2003lda], NMF pada TF-IDF unigram dan bigram [@lee1999nmf], serta BERTopic pada *embedding* bge-m3 [@chen2024bgem3] dengan UMAP dan HDBSCAN [@grootendorst2022bertopic]. BERTopic dikurangi menjadi tepat 12 topik (di luar *outlier*) sehingga ke-15 model (5 portal × 3 metode) sebanding ukurannya.

Rata-rata lima portal, waktu per langkah adalah sekitar 80 detik untuk LDA (74.0–91.8), 7 detik untuk NMF (4.1–9.5), 152 detik untuk *embedding* bge-m3 (130.7–178.4), dan 52 detik untuk BERTopic di luar *embedding* (38.9–100.4; CNBC paling lama karena penggabungan topik lebih banyak). NMF karenanya paling murah dengan selisih satu orde besar, dan *embedding* mendominasi alur neural yang hanya praktis dijalankan di GPU. Langkah pemodelan memakan 1,454.6 detik dari total waktu; sisanya untuk pemuatan data, pembersihan, penyeimbangan, evaluasi, dan pembuatan grafik.

Kualitas topik diukur dengan koherensi u_mass (makin mendekati 0 makin baik), *topic diversity* (proporsi kata unik di antara 10 kata teratas seluruh topik; 1 berarti tidak ada kata yang dipakai bersama [@dieng2020etm]), dan persentase dokumen yang menjadi *outlier* pada BERTopic. Kesesuaian agenda diukur dengan korelasi Spearman ρ antara porsi bulanan sebuah topik dan minat Google Trends bulanan untuk istilah yang dipetakan padanya (11 titik bulanan; koreksi Benjamini–Hochberg per portal dan model [@benjamini1995fdr]).

## 2. Analisis Data Eksploratif

Korpus bersih mencakup 1 Januari–16 November 2026. Setelah penghapusan duplikat, penyaringan panjang, dan pembatasan pada rentang tanggal yang dimiliki semua portal, Liputan6 menjadi portal terkecil (3,907 dokumen). Setiap portal lalu disubsampel ke ukuran tersebut dengan strata bulan (19,535 dokumen secara total).

{{FIG fig_raw | Jumlah artikel mentah per bulan untuk setiap portal sebelum pembersihan dan penyeimbangan.}}

Gambar @fig_raw menunjukkan bahwa Kompas dan CNBC paling stabil (sekitar 520–715 artikel per bulan) dan Liputan6 paling sedikit (sekitar 290–460). Suara turun tajam dari 786 artikel pada April menjadi sekitar 330–480 per bulan setelah Juni. Semua portal turun pada November karena data bulan itu baru sampai pertengahan bulan (misalnya detikInet 296 artikel pada November terhadap 568 pada Oktober, atau 52%). Penurunan November merupakan efek kalender, sedangkan penurunan Suara sejak Juni belum dapat dijelaskan dan mungkin berasal dari berkurangnya publikasi atau pengambilan data yang tidak lengkap.

{{FIG fig_balanced | Jumlah dokumen per bulan untuk setiap portal setelah penyeimbangan berstrata bulan (N = 3,907 per portal). November hanya mencakup 16 hari.}}

Setelah penyeimbangan (Gambar @fig_balanced), CNBC, detikInet, dan Kompas tetap stabil pada kisaran 300–415 dokumen per bulan sebelum November, sedangkan Suara turun dari 518 pada April menjadi 240 pada Juli dan 230 pada Oktober; November hanya berisi 142–222 dokumen. Karena penyeimbangan mempertahankan bentuk bulanan aslinya, porsi topik Suara pada semester kedua dihitung dari dokumen yang lebih sedikit dan lebih berfluktuasi.

{{FIG fig_funnel | Corong pembersihan per portal: dokumen yang dibuang sebagai duplikat (ID atau judul), terlalu pendek, atau di luar rentang tanggal bersama, serta dokumen bersih yang dipertahankan. Garis putus-putus menandai ukuran seimbang N = 3,907.}}

Corong pada Gambar @fig_funnel memperlihatkan bahwa pembersihan sendiri membuang sedikit dokumen: 119 di Kompas (semuanya di luar rentang tanggal), 103 di CNBC, 110 di Suara, dan 60 di detikInet (39 judul kembar, 21 teks pendek). Kehilangan yang lebih besar merupakan harga perbandingan dengan ukuran sama: penyamaan ke 3,907 dokumen membuang 42.1% artikel bersih Kompas, 36.7% CNBC, 34.2% Suara, dan 29.1% detikInet.

{{FIG fig_length | Median panjang artikel dalam karakter (kiri) dan rata-rata jumlah token per dokumen setelah praproses (kanan) untuk setiap portal.}}

Jumlah dokumen yang sama tidak berarti volume teks yang sama (Gambar @fig_length). Median panjang artikel berkisar dari 2,461 karakter (Suara) dan 2,477 (CNBC) hingga 2,802 (detikInet), 3,145 (Kompas), dan 3,675 (Liputan6). Artikel Liputan6 sekitar 1.5 kali lebih panjang daripada Suara, dan rata-rata token per dokumen (333.2 di Liputan6, 214.5 di CNBC) berbeda dengan faktor serupa. Dokumen yang lebih panjang menyentuh lebih banyak topik sekaligus, sehingga dapat memengaruhi porsi topik.

{{FIG fig_terms | Dua belas kata dengan frekuensi dokumen tertinggi di setiap portal.}}

Tiga kata masuk 12 teratas di semua portal (Gambar @fig_terms): `indonesia`, `teknologi`, dan `utama`. Kata khas portal mencerminkan profilnya: `dunia`, `terkait`, dan `amerika` di CNBC (global dan geopolitik), `detikinet` dan `digital` di detikInet, `tersedia` di Kompas, serta `harga`, `baterai`, dan `hp` di Suara (berorientasi produk). Gambar ini juga memperlihatkan *boilerplate* yang masih tersisa: `dikutip` (dari frasa "dikutip dari ...") muncul pada sekitar separuh dokumen CNBC dan sekitar 35% dokumen detikInet, dan `detikinet`, nama kanal, muncul pada sekitar 35% dokumen detikInet. Kata generik seperti `utama`, `resmi`, `langsung`, `tersedia`, dan `terbaru` juga belum disaring. Celah *stopword* ini baru ditemukan setelah *run* dan tidak diperbaiki, sehingga kata generik dapat berbobot berlebih pada sebagian topik.

## 3. Perbandingan Kualitas Topik

{{TABLE tab_compare | Perbandingan metode pemodelan topik (rata-rata lima portal, k = 12 topik per model). u_mass: makin tinggi (mendekati 0) makin baik; diversity: makin tinggi makin baik; outlier: persentase dokumen yang tidak ditetapkan ke topik.}}
| No | Metode | u_mass | Diversity | Outlier (%) | Rata-rata ρ |
|---|---|---|---|---|---|
| 1 | LDA | -1.401 | 0.790 | 0.0 | 0.120 |
| 2 | NMF | **-1.258** | **0.910** | 0.0 | 0.054 |
| 3 | BERTopic | -1.441 | 0.888 | 21.9 | 0.021 |

Tabel @tab_compare adalah tabel perbandingan metode penelitian ini. Kolom *precision*, *recall*, dan F1 pada format perbandingan yang lazim tidak berlaku: pemodelan topik bersifat tak terawasi dan tidak ada label acuan untuk artikel-artikel ini, sehingga metode dibandingkan pada kualitas topik intrinsik dan statistik kesesuaian agenda. NMF memiliki rata-rata u_mass (−1.258) dan diversity (0.910) terbaik serta tanpa *outlier*. BERTopic memiliki diversity tertinggi kedua (0.888) tetapi u_mass rata-rata terendah (−1.441), dan rata-rata 21.9% dokumennya tidak ditetapkan ke topik. LDA memiliki diversity terendah (0.790). Kolom rata-rata ρ menempatkan metode dalam urutan berlawanan, tetapi itu bukan peringkat kualitas (Bagian 5).

{{TABLE tab_eval | Kualitas topik per portal dan model. Huruf tebal menandai u_mass terbaik dan diversity terbaik di dalam setiap portal. Nilai u_mass hanya dapat dibandingkan di dalam satu portal.}}
| Portal | Model | u_mass | Diversity | Outlier (%) |
|---|---|---|---|---|
| CNBC | LDA | -1.581 | 0.842 | 0.0 |
| CNBC | NMF | **-1.372** | **0.917** | 0.0 |
| CNBC | BERTopic | -1.538 | 0.908 | 28.8 |
| detikInet | LDA | -1.533 | 0.817 | 0.0 |
| detikInet | NMF | **-1.247** | **0.950** | 0.0 |
| detikInet | BERTopic | -1.360 | 0.917 | 16.1 |
| Kompas | LDA | -1.343 | 0.800 | 0.0 |
| Kompas | NMF | **-1.134** | **0.917** | 0.0 |
| Kompas | BERTopic | -1.425 | 0.908 | 32.6 |
| Liputan6 | LDA | -1.280 | 0.750 | 0.0 |
| Liputan6 | NMF | **-1.225** | **0.900** | 0.0 |
| Liputan6 | BERTopic | -1.342 | 0.817 | 18.6 |
| Suara | LDA | **-1.268** | 0.742 | 0.0 |
| Suara | NMF | -1.314 | 0.867 | 0.0 |
| Suara | BERTopic | -1.539 | **0.892** | 13.4 |

{{FIG fig_eval | u_mass, topic diversity, dan persentase outlier untuk setiap portal dan model.}}

Tabel @tab_eval dan Gambar @fig_eval menunjukkan bahwa peringkat agregat konsisten tetapi tidak berlaku universal. NMF memiliki u_mass terbaik dan diversity terbaik di empat dari lima portal. Suara menjadi pengecualian pada keduanya: LDA memiliki u_mass lebih baik (−1.268 terhadap −1.314) dan BERTopic diversity lebih tinggi (0.892 terhadap 0.867). LDA memiliki diversity terendah di setiap portal (0.742–0.842), artinya kata kuncinya lebih sering dipakai bersama antartopik. BERTopic menyisihkan 13.4% (Suara) hingga 32.6% (Kompas) dokumen; dokumen ini tidak menyumbang pada porsi topik mana pun di Bagian 5. Setiap model hanya di-*fit* sekali (*seed* 42), sehingga selisih beberapa perseratus pada u_mass tidak memiliki estimasi kestabilan.

## 4. Topik yang Ditemukan

NMF dipakai sebagai model acuan interpretasi karena paling sering memberi u_mass terbaik dan tidak menghasilkan *outlier*.

{{TABLE tab_topics | Tiga topik NMF terbesar per portal beserta porsinya terhadap 3,907 dokumen portal. Label diberikan penulis berdasarkan kata kunci teratas (dalam tanda kurung).}}
| Portal | Peringkat | Topik (kata kunci teratas) | Porsi (%) |
|---|---|---|---|
| CNBC | 1 | Sains/bumi (bumi, peneliti, air, manusia) | 16 |
| CNBC | 2 | Digital Indonesia/telekomunikasi (digital, layanan, telkom) | 15 |
| CNBC | 3 | Keamanan siber (data, siber, penipuan, korban) | 11 |
| detikInet | 1 | Sains/bumi (bumi, air, wilayah, NASA) | 17 |
| detikInet | 2 | Gawai (pengguna, perangkat, fitur, pro) | 15 |
| detikInet | 3 | Geopolitik (iran, AS, musk, china, trump) | 12 |
| Kompas | 1 | AI (ai, openai, model, perusahaan) | 22 |
| Kompas | 2 | Aplikasi/WhatsApp (aplikasi, hp, whatsapp, google) | 17 |
| Kompas | 3 | Kamera ponsel (kamera, ponsel, layar, honor) | 13 |
| Liputan6 | 1 | Harga dan baterai HP (harga, baterai, daya, rp) | 15 |
| Liputan6 | 2 | Digital Indonesia (digital, indonesia, data, telkom) | 14 |
| Liputan6 | 3 | Aplikasi (aplikasi, whatsapp, google, android) | 14 |
| Suara | 1 | AI dan bisnis teknologi (ai, teknologi, indonesia, digital) | 20 |
| Suara | 2 | Aplikasi/layanan (aplikasi, pengguna, layanan) | 17 |
| Suara | 3 | HP murah (hp, kamera, harga, gb, ram) | 12 |

{{FIG fig_wordcloud | Awan kata tiga topik NMF terbesar per portal (baris: portal; kolom: topik berurutan menurut ukuran). Ukuran kata sebanding dengan frekuensinya pada dokumen topik.}}

Tabel @tab_topics dan Gambar @fig_wordcloud memperlihatkan profil portal yang berbeda. Topik terbesar di CNBC (16%) dan detikInet (17%) adalah sains dan alam (bumi, peneliti, NASA), sehingga rubrik "teknologi" kedua portal ini juga memuat berita sains yang tidak tercakup daftar istilah Trends. Kompas paling didominasi AI (22% dokumen). Liputan6 dan Suara condong ke topik konsumen (harga dan baterai ponsel di Liputan6, HP murah di Suara), meskipun AI dan bisnis teknologi menjadi topik terbesar di Suara (20%). Keamanan siber paling jelas di CNBC, dan geopolitik menjadi topik ketiga di detikInet. Topik di luar tiga teratas menunjukkan rubrik tidak homogen: topik advertorial promosi (bank, ritel, diskon) di detikInet dan topik kode *redeem* gim (gems, FC Mobile, kode redeem, rank up) di Suara. Keduanya klaster yang koheren tetapi bukan berita teknologi dalam arti sempit, sehingga "agenda teknologi" tidak terdefinisi setara di semua portal.

## 5. Kesesuaian Agenda dengan Google Trends

Setiap topik dipetakan secara mekanis ke paling banyak satu dari 30 istilah Trends berdasarkan irisan antara kata kunci topik dan token istilah. Topik tentang sains, *esports*, promosi, atau hal lain yang tidak ada dalam daftar istilah tetap tidak terpetakan. Pada semua model, setiap topik terpetakan juga memiliki nilai ρ, sehingga hanya satu jumlah yang dilaporkan di Tabel @tab_agenda.

{{TABLE tab_agenda | Kesesuaian agenda per portal dan model: topik yang terpetakan ke istilah Trends (semuanya memiliki ρ), rata-rata dan median ρ atas topik terpetakan, serta topik signifikan pada q < 0.05 setelah koreksi Benjamini–Hochberg.}}
| Portal | Model | Topik terpetakan (dari 12) | Rata-rata ρ | Median ρ | Signifikan (q<0.05) |
|---|---|---|---|---|---|
| CNBC | LDA | 7 | 0.062 | 0.209 | 0 |
| CNBC | NMF | 7 | 0.014 | 0.032 | 0 |
| CNBC | BERTopic | 7 | -0.051 | -0.209 | 0 |
| detikInet | LDA | 5 | 0.282 | 0.291 | 0 |
| detikInet | NMF | 6 | 0.118 | 0.114 | 0 |
| detikInet | BERTopic | 3 | 0.030 | 0.045 | 0 |
| Kompas | LDA | 8 | 0.102 | 0.191 | 1 |
| Kompas | NMF | 7 | 0.134 | 0.191 | 0 |
| Kompas | BERTopic | 5 | 0.044 | 0.045 | 0 |
| Liputan6 | LDA | 8 | 0.184 | 0.214 | 1 |
| Liputan6 | NMF | 7 | 0.056 | 0.309 | 1 |
| Liputan6 | BERTopic | 7 | 0.162 | 0.027 | 0 |
| Suara | LDA | 6 | -0.030 | -0.232 | 0 |
| Suara | NMF | 6 | -0.050 | -0.123 | 0 |
| Suara | BERTopic | 5 | -0.078 | -0.164 | 0 |

{{FIG fig_rho | Rata-rata korelasi Spearman ρ antara porsi topik dan minat Google Trends per portal dan model; label menunjukkan jumlah topik yang memiliki ρ.}}

Dirata-ratakan atas tiga model, urutan portal adalah detikInet (+0.143), Liputan6 (+0.134), Kompas (+0.093), CNBC (+0.008), dan Suara (−0.053) (Gambar @fig_rho). Suara memiliki rata-rata ρ negatif pada ketiga model, sedangkan detikInet, Liputan6, dan Kompas positif pada ketiganya. Urutan di antara portal terdepan bergantung pada model: detikInet pertama pada LDA (0.282) dan NMF (0.118) tetapi hanya memiliki 3 topik BERTopic terpetakan (rata-rata 0.030), sedangkan Liputan6 unggul pada BERTopic (0.162). Rata-rata dan median juga dapat berbeda jauh (Liputan6 NMF: rata-rata 0.056, median 0.309), yang mengisyaratkan adanya beberapa topik bernilai sangat negatif. Hanya 3 dari 94 topik ber-ρ yang signifikan pada q < 0.05: topik AI Kompas LDA (ρ = 0.78, q = 0.036), satu topik Liputan6 LDA, dan satu topik Liputan6 NMF. Dengan 11 titik bulanan, ρ harus melebihi sekitar 0.62 agar p < 0.05 pada satu uji, dan ambang setelah koreksi lebih tinggi. Urutan portal karenanya merupakan kecenderungan, bukan bukti statistik: selisih rata-rata ρ antarportal (perseratus hingga sekitar 0.2) kecil dibandingkan sebaran antartopik.

Rata-rata ρ LDA (0.120) yang lebih tinggi daripada NMF (0.054) atau BERTopic (0.021) pada Tabel @tab_compare bukan peringkat model. Rata-rata dihitung atas himpunan topik terpetakan yang berbeda (34 topik LDA, 33 NMF, 27 BERTopic), dan *outlier* BERTopic mengubah porsi bulanan. Pemetaan mekanis juga keliru pada tiga kasus terdokumentasi: topik perang CNBC BERTopic dipetakan ke `internet`, topik gempa CNBC BERTopic ke `satelit`, dan topik pusat data CNBC LDA ke `data pribadi`. Tiga istilah Trends (`kecerdasan buatan`, `keamanan siber`, `kripto`) bernilai mendekati nol sepanjang bulan akibat penskalaan *batch*, sehingga topik yang dipetakan ke istilah tersebut tidak memiliki ρ yang dapat dipakai.

{{FIG fig_heatmap | ρ tertinggi per portal dan istilah Trends di antara semua topik dan model yang dipetakan ke istilah tersebut (kosong: tidak ada topik terpetakan).}}

Tampilan per istilah (Gambar @fig_heatmap) menunjukkan sumber kesesuaian. Setiap sel adalah nilai maksimum atas semua topik dan model yang dipetakan ke istilah, sehingga merupakan ringkasan optimistis, bukan rata-rata. `ai` adalah satu-satunya istilah dengan ρ positif di kelima portal (CNBC 0.75, detikInet 0.54, Kompas 0.78, Liputan6 0.33, Suara 0.65), dan ini hasil paling kokoh penelitian ini: pemberitaan AI cenderung naik-turun bersama minat pencarian di setiap portal. `iphone` positif di empat portal (0.29–0.76) tetapi negatif di Suara (−0.31). Istilah lain berbeda antarportal: `whatsapp` bernilai −0.34 di CNBC dan −0.30 di detikInet tetapi 0.58 di Liputan6, dan `laptop` bernilai −0.72 di Liputan6, yaitu pemberitaan laptop berkurang pada bulan ketika pencarian laptop lebih tinggi. Sebagian besar sel berada di bawah ambang signifikansi dan hanya bersifat deskriptif.

{{FIG fig_trend_a | Porsi topik bulanan (garis tebal) dan minat Google Trends (garis putus-putus) untuk tiga topik NMF dengan ρ tertinggi di CNBC, detikInet, dan Kompas; keduanya dinormalisasi z-score.}}

{{FIG fig_trend_b | Lanjutan gambar sebelumnya: porsi topik bulanan (garis tebal) dan minat Google Trends (garis putus-putus) untuk tiga topik NMF dengan ρ tertinggi di Liputan6 dan Suara.}}

Gambar @fig_trend_a dan Gambar @fig_trend_b mengilustrasikan keselarasan naik-turun pada model acuan NMF. Topik yang ditampilkan adalah yang ber-ρ tertinggi (misalnya topik iPhone di CNBC, ρ = 0.64), sehingga panel menunjukkan kasus terbaik, bukan yang tipikal.

**Jawaban RQ1.** detikInet (+0.143) dan Liputan6 (+0.134) adalah portal dengan agenda paling sesuai dengan minat pencarian, disusul Kompas (+0.093); CNBC (+0.008) netral dan Suara (−0.053) paling tidak sesuai. Hanya 3 dari 94 topik yang signifikan, sehingga urutan ini merupakan kecenderungan, bukan bukti. Hasil paling jelas ialah pemberitaan AI mengikuti minat pencarian di kelima portal (ρ maksimum 0.33–0.78), sejalan dengan premis *agenda-setting* bahwa perhatian media dan perhatian publik dapat bergerak bersama [@mccombs1972agenda]. **Jawaban RQ2.** NMF menghasilkan topik yang paling mudah ditafsirkan: koherensi dan diversity terbaik di empat dari lima portal, tanpa *outlier*, dan kata kunci bigram yang spesifik. BERTopic menghasilkan topik yang baik tetapi menyisihkan 13–33% dokumen, dan LDA memiliki kata kunci yang paling banyak tumpang tindih. Kesimpulan ini bertumpu pada satu kali *fit* per model (*seed* 42) dan satu ukuran koherensi; kestabilan antar-*seed* belum diuji.
