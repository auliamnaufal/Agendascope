## 1b. Alur penelitian dan algoritma

Gambar 1 (sel di bawah) adalah diagram alir untuk naskah: diawali **Start** dan diakhiri **End**, dengan tahap memakai istilah NLP baku. Tahap yang sebelumnya disebut "penyeimbangan" adalah ***stratified undersampling***: setiap portal dikurangi ke jumlah dokumen portal terkecil (N), dengan jatah per bulan sebanding volume aslinya, supaya model tidak didominasi portal yang paling banyak artikelnya dan porsi bulanan tetap mewakili sebaran waktu aslinya.

**Algoritma 1.** Pemodelan topik dan analisis kesesuaian agenda

```
Input  : D = {D_p} korpus artikel tiap portal p ∈ P (|P| = 5)
         T = deret minat Google Trends mingguan (dan bulanan) untuk 30 istilah
         M = {LSA, NMF | PLSA, LDA | BERTopic | CombinedTM, BERTopic-KMeans}   ▷ aljabar | probabilistik | neural | hybrid
         G_m = grid hyperparameter model m
         S = {42, 7, 2026} seed untuk uji kestabilan
Output : model terbaik per (p, m), TQ mean ± sd, perplexity, kata kunci topik, ρ dan ρΔ per istilah, Kendall W

 1: for each p ∈ P do
 2:     D_p ← Clean(D_p)                          ▷ buang boilerplate, URL, e-mail
 3:     D_p ← RemoveDuplicates(D_p)               ▷ ID URL dan judul ternormalisasi
 4:     D_p ← {d ∈ D_p : |d| ≥ 600 karakter}
 5: end for
 6: W ← ∩_p rentang tanggal(D_p)                  ▷ jendela waktu bersama
 7: N ← min_p |D_p ∩ W|
 8: for each p ∈ P do
 9:     D_p ← StratifiedUndersample(D_p ∩ W, N)   ▷ jatah per bulan proporsional, seed 42
10:     D_p ← Tokenize(D_p); hapus stopword
11:     X_bow, X_tfidf ← Vectorize(D_p)           ▷ unigram+bigram, min_df = 5, max_df = 0,5
12:     E_doc ← bge-m3(teks utuh D_p)                ▷ dual-track: embedding tanpa hapus stopword
13:     for each m ∈ M do
14:         TQ* ← −∞
15:         for each θ ∈ G_m do
16:             R ← Fit(m, θ, X_bow, X_tfidf, E_doc)
17:             if maks_k |{d : topik(d) = k}| > 0,5·|D_p|  or  |topik(R)| < 5 then continue   ▷ aturan tolak
18:             TQ ← NPMI(R) × Diversity(R)
19:             if TQ > TQ* then  R*_{p,m} ← R;  θ*_{p,m} ← θ;  TQ* ← TQ  end if
20:         end for                               ▷ |G_m| = 10 untuk semua m (anggaran sama)
21:         for each s ∈ S do                     ▷ m stokastik; LSA dan NMF deterministik
22:             TQ_{p,m,s} ← TQ(Fit(m, θ*_{p,m}, seed = s))
23:         end for
24:         if m ∈ {PLSA, LDA, CombinedTM} then PPL_{p,m} ← Perplexity(m, θ*_{p,m}, 90% latih / 10% uji)
25:     end for
26: end for
27: m* ← argmax_m mean_p TQ*_{p,m}                ▷ model utama, ditetapkan SEBELUM membuka data Trends
28: V ← {t ∈ istilah : minat(t) ≥ 0,5 di ≥ 6 bulan ∧ deret tidak konstan}   ▷ istilah layak
29: for each (p, m) do
30:     for each topik k ∈ R*_{p,m}: term(k) ← MapToTerm(kata kunci k)   ▷ null bila skor < 1
31:     for each t ∈ V dengan ≥ 1 topik terpetakan, for each lag ℓ ∈ {0, −1, +1} do
32:         s_t(b) ← |{d ∈ D_p : term(topik(d)) = t, minggu(d) = b}| / |{d ∈ D_p : minggu(d) = b}|
33:         ρ_{t,ℓ} ← Spearman(s_t(b), T_t(b+ℓ));  ρΔ_{t,ℓ} ← Spearman(Δs_t(b), ΔT_t(b+ℓ))
34:     end for
35:     q, qΔ ← BenjaminiHochberg(semua p-value ρ dan ρΔ dalam (p, m), semua t dan ℓ)
36:     selaras_kuat ← (q < 0,05) ∧ (qΔ < 0,05) ∧ ρ > 0 ∧ ρΔ > 0
37:     berlawanan   ← (q < 0,05) ∧ (qΔ < 0,05) ∧ ρ < 0 ∧ ρΔ < 0
38: end for
39: W ← KendallW(peringkat portal menurut rata-rata ρΔ pada istilah bersama, antar m ∈ M)
40: return R*, mean ± sd TQ, PPL, ρ, ρΔ, q, W     ▷ kesimpulan agenda dari m*; m lain = uji sensitivitas
```
