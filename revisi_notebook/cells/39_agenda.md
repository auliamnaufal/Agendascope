## 10. Kesesuaian agenda dengan Google Trends

Data Trends **dibekukan**: `trends.csv` diunduh dengan `pytrends` (wilayah Indonesia, 1 Jan–21 Nov 2026) dan dilampirkan sebagai dataset `google_trend_tm` dalam dua resolusi: **mingguan** (`trends_weekly_aligned.csv`, resolusi asli Google Trends, ±47 titik) dan **bulanan** (`trends.csv`, rata-rata mingguan per bulan, 11 titik). Notebook ini tidak mengunduh ulang Trends.

### Dasar pemilihan 30 istilah

Google Trends hanya membandingkan **maksimal 5 istilah per permintaan** dan menormalkan setiap permintaan ke nilai tertingginya sendiri. Karena itu setiap permintaan berisi 4 istilah + 1 **istilah jangkar** (`internet`) untuk menyamakan skala antarpermintaan, sehingga 30 istilah = 8 permintaan. Jumlah 30 dipilih agar setiap kategori pemberitaan teknologi punya 3–5 istilah, tanpa membuat permintaan terlalu banyak (setiap permintaan tambahan menambah galat penyelarasan jangkar):

| Kategori rubrik teknologi | Istilah | n |
|---|---|---|
| Kecerdasan buatan & robotika | ai, kecerdasan buatan, chatgpt, robot | 4 |
| Gawai & merek | iphone, android, samsung, xiaomi, laptop | 5 |
| Konektivitas & antariksa | internet, 5g, wifi, starlink, satelit | 5 |
| Keamanan & regulasi digital | data pribadi, keamanan siber, hacker, judi online, pinjol | 5 |
| Ekonomi digital & platform | e-commerce, shopee, tokopedia, gojek, ojek online | 5 |
| Aplikasi & layanan digital | whatsapp, telegram, netflix | 3 |
| Aset kripto | bitcoin, kripto | 2 |
| Kendaraan listrik | mobil listrik | 1 |

Kriteria setiap istilah: (1) kata/frasa yang benar-benar dipakai dalam judul berita teknologi, (2) bentuk yang lazim diketik pengguna Indonesia (mis. `pinjol`, bukan "pinjaman daring"), dan (3) cukup spesifik agar bisa dicocokkan ke kata kunci topik. Sel di bawah menguji ketiganya dengan data. **Uji kelayakan dilakukan SEBELUM korelasi**: istilah yang minatnya terlalu kecil (minat ≥ 0,5 di kurang dari 6 bulan) atau deretnya konstan tidak diuji, sehingga juga tidak ikut koreksi Benjamini–Hochberg. Dihitung juga berapa persen topik yang berhasil dipetakan ke salah satu istilah.

### Korelasi Spearman

Tiap topik dipetakan ke **satu** istilah secara mekanis (skor irisan token kata kunci; skor < 1 → tidak dipetakan).

**Unit analisis = istilah, bukan topik.** Beberapa topik dalam satu model bisa terpetakan ke istilah yang sama (misalnya dua topik AI ke `ai`). Kalau masing-masing dikorelasikan sendiri, ρ-nya tidak independen karena dibandingkan dengan deret Trends yang sama. Karena itu porsi semua topik yang terpetakan ke istilah yang sama **dijumlahkan**, sehingga setiap portal × model × istilah menghasilkan tepat satu ρ. Porsi istilah $t$ pada periode $b$:

$$s_{t,b} = \frac{|\{d : \text{istilah}(\text{topik}(d)) = t,\ \text{periode}(d) = b\}|}{|\{d : \text{periode}(d) = b\}|}$$

Korelasi peringkat Spearman (Spearman, 1904) dihitung antara $s_{t,b}$ dan minat pencarian $x_{t,b}$, $b = 1..n$:

$$\rho = 1 - \frac{6\sum_{b=1}^{n} d_b^{2}}{n\,(n^{2}-1)}, \qquad d_b = \operatorname{rank}(s_b) - \operatorname{rank}(x_b)$$

Bila ada nilai kembar (*ties*), ρ dihitung sebagai korelasi Pearson atas peringkat rata-rata. Inilah yang dilakukan `scipy.stats.spearmanr`.

**Mengapa Spearman, bukan Pearson:**
1. **Sampel kecil** (n = 11 bulan) dan tidak ada jaminan data berdistribusi normal. Spearman nonparametrik, jadi tidak mengasumsikan normalitas.
2. **Skala berbeda**: porsi topik berupa proporsi 0–1, sedangkan Trends berupa indeks relatif 0–100 yang sudah dinormalisasi. Yang bermakna hanyalah urutan naik-turunnya, dan itulah yang diukur Spearman.
3. **Hubungan yang dicari monoton**, belum tentu linear: saat minat publik naik, porsi berita ikut naik.
4. **Tahan pencilan**: satu bulan dengan lonjakan berita (mis. peluncuran produk) tidak mendominasi hasil.
5. **Sejalan dengan tradisi agenda-setting**: McCombs & Shaw (1972) mengukur kesesuaian agenda media dan publik dengan korelasi peringkat.

**ρ pada selisih antarperiode (ρΔ).** Banyak istilah Trends naik atau turun terus sepanjang 2026 (misalnya `laptop`, `ai`, `chatgpt` naik; `bitcoin`, `netflix` turun). Bila porsi berita juga bertren, ρ level bisa tinggi walau naik-turunnya tidak sinkron (korelasi semu karena tren bersama; Granger & Newbold, 1974). Karena itu dihitung juga

$$\rho_\Delta = \rho_{\text{Spearman}}\big(\Delta s_{t,b},\ \Delta x_{t,b}\big), \qquad \Delta s_{t,b} = s_{t,b} - s_{t,b-1}$$

yaitu apakah **perubahan** dari periode ke periode searah. Istilah dinyatakan **selaras kuat** hanya bila ρ dan ρΔ sama-sama signifikan (q < 0,05) **dan sama-sama positif**. Korelasi signifikan yang keduanya negatif dilaporkan terpisah sebagai **berlawanan arah** (†): berita naik saat pencarian turun. Hasil ini tidak berarti "selaras" dan perlu ditafsirkan tersendiri.

**Resolusi mingguan sebagai analisis utama.** Dengan n = 11 bulan, ρ baru signifikan (p < 0,05) bila |ρ| ≥ 0,60, sehingga hampir semua hubungan sedang tidak terdeteksi. Dengan ±47 minggu ambangnya turun ke |ρ| ≥ 0,29. Analisis bulanan tetap dilaporkan sebagai pembanding.

Syarat: minimal 20 minggu (atau 6 bulan) dengan deret tidak konstan. p-value ρ dan ρΔ masing-masing dikoreksi Benjamini–Hochberg (1995) per portal × model, atas semua istilah layak dan semua lag sekaligus.

**Model utama dan uji sensitivitas.** Kesimpulan agenda diambil dari **satu model utama**, yaitu model dengan rata-rata TQ tertinggi. Model ini ditetapkan di §8, sebelum data Trends dibuka. Enam model lain dilaporkan sebagai **uji sensitivitas**: apakah kesimpulan berubah bila model topiknya diganti (uji robustnes di akhir §10).

**Lag.** Lag 0 (minggu yang sama) adalah analisis utama. Lag ±1 minggu ditetapkan sejak awal sebagai analisis sekunder: +1 = porsi berita minggu *b* dibanding minat pencarian minggu *b*+1 (berita mendahului pencarian, arah *agenda-setting*), −1 = sebaliknya. Ketiga lag masuk satu koreksi BH, jadi mencoba banyak lag tidak menambah temuan palsu.

**Rujukan**: Spearman, C. (1904). *The proof and measurement of association between two things.* American Journal of Psychology, 15(1), 72–101. · McCombs, M. E., & Shaw, D. L. (1972). *The agenda-setting function of mass media.* Public Opinion Quarterly, 36(2), 176–187. · Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate.* JRSS-B, 57(1), 289–300. · Granger, C. W. J., & Newbold, P. (1974). *Spurious regressions in econometrics.* Journal of Econometrics, 2(2), 111–120.
