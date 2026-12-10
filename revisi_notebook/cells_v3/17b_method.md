## 1b. Alur penelitian dan algoritma

Gambar 1 (sel di bawah) adalah diagram alir untuk naskah: diawali **Start** dan diakhiri **End**, dengan tahap memakai istilah NLP baku. Tahap yang sebelumnya disebut "penyeimbangan" adalah ***stratified undersampling***: setiap portal dikurangi ke jumlah dokumen portal terkecil (N), dengan jatah per bulan sebanding volume aslinya, supaya model tidak didominasi portal yang paling banyak artikelnya dan porsi bulanan tetap mewakili sebaran waktu aslinya.

**Algoritma 1.** Pemodelan topik dan analisis kesesuaian agenda

```
Input  : D = {D_p} korpus artikel tiap portal p ∈ P (|P| = 5)
         T = deret minat Google Trends mingguan (dan bulanan) untuk 30 istilah
         M = {LDA, NMF, BERTopic, CombinedTM, ZeroShotTM, ETM, LDA-BERT, BERTopic-KMeans}
         G_m = grid hyperparameter model m
         S = {42, 7, 2026} seed untuk uji kestabilan
Output : model terbaik per (p, m), TQ mean ± sd, kata kunci topik, ρ Spearman per topik, Kendall W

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
12:     E_doc ← bge-m3(D_p);  E_word ← bge-m3(kosakata)
13:     for each m ∈ M do
14:         TQ* ← −∞
15:         for each θ ∈ G_m do
16:             R ← Fit(m, θ, X_bow, X_tfidf, E_doc, E_word)
17:             TQ ← NPMI(R) × Diversity(R)
18:             if TQ > TQ* then  R*_{p,m} ← R;  θ*_{p,m} ← θ;  TQ* ← TQ  end if
19:         end for                               ▷ |G_m| = 10 untuk semua m (anggaran sama)
20:         for each s ∈ S do                     ▷ m stokastik; NMF deterministik
21:             TQ_{p,m,s} ← TQ(Fit(m, θ*_{p,m}, seed = s))
22:         end for
23:     end for
24: end for
25: for each (p, m) do
26:     for each topik k ∈ R*_{p,m}: term(k) ← MapToTerm(kata kunci k)   ▷ null bila skor < 1
27:     for each istilah t dengan ≥ 1 topik terpetakan do      ▷ unit analisis = istilah
28:         s_t(b) ← |{d ∈ D_p : term(topik(d)) = t, minggu(d) = b}| / |{d ∈ D_p : minggu(d) = b}|
29:         ρ_t ← Spearman(s_t, T_t);  ρΔ_t ← Spearman(Δs_t, ΔT_t)    ▷ level dan selisih antarminggu
30:     end for
31:     q, qΔ ← BenjaminiHochberg(p-value ρ), BenjaminiHochberg(p-value ρΔ)
32:     selaras_kuat_t ← (q_t < 0,05) ∧ (qΔ_t < 0,05) ∧ sign(ρ_t) = sign(ρΔ_t)
33: end for
34: W ← KendallW(peringkat portal menurut rata-rata ρΔ, antar m ∈ M)
35: return R*, mean ± sd TQ_{p,m,·}, ρ, ρΔ, q, W
```
