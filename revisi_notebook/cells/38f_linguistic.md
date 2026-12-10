## 9c. Interpretasi linguistik

Bagian ini menafsirkan hasil model dari sudut **bahasa**: bagaimana sifat bahasa Indonesia di berita teknologi membentuk topik, dan di mana keputusan *preprocessing* berpengaruh. Semua temuan disimpan di `linguistic_analysis.csv`.

| Kode | Fenomena | Analisis |
|---|---|---|
| L1 | **Morfologi** (afiks: *bayar, membayar, pembayaran*) | Kosakata dikelompokkan dengan stemmer Sastrawi (hanya untuk analisis, bukan preprocessing). Dihitung berapa kelompok kata dasar yang punya lebih dari satu bentuk turunan, dan berapa topik yang kata kuncinya memuat dua bentuk dari satu kata dasar. Ini alasan **tanpa stemming**: bentuk turunan sering beda makna (*pengguna* ≠ *penggunaan*), tetapi akibatnya sebagian topik mengulang kata dasar yang sama. |
| L2 | **Polisemi** (*air*, *mega*, *fire*, *fc*, *galaxy*, *awan*) | Kata yang sama ditampilkan bersama tetangga kookurensi terkuatnya di tiap portal. Tetangga yang berbeda berarti makna yang berbeda, misalnya *air* sebagai MacBook Air dan *air* sebagai air minum. |
| L3 | **Campur kode** Indonesia–Inggris | Proporsi kata kunci topik yang juga ada di kamus bahasa Inggris (NLTK `words`). Kata serapan yang ejaannya sama (*data*, *internet*) ikut terhitung, jadi angka ini batas atas. |
| L4 | **Entitas bernama dan kode produk** | Kata kunci yang di teks aslinya hampir selalu berhuruf kapital di tengah kalimat (nama diri), dan kata kunci yang memuat angka (*5g*, *s24*). Topik berita teknologi banyak bertumpu pada nama merek dan produk, bukan kata umum. |
| L5 | **Register per portal** | Kata paling khas tiap portal dengan *log-odds ratio* berprior Dirichlet informatif (Monroe, Colaresi & Quinn, 2008), ditambah panjang kalimat rata-rata. |
| L6 | **Artefak preprocessing** | Token gabungan (*amerikaserikat*, *dolaras*), token mata uang dan angka (*rp1*), dan token dua huruf yang masih tersisa di kata kunci. |
| L7 | **Unigram vs bigram** | Proporsi bigram di kata kunci tiap model dan selisih NPMI sebelum dan sesudah aturan bebas tumpang tindih (`npmi_raw` − `npmi_mean`). |
