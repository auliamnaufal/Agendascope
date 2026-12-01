Background: Portal berita teknologi menjadi sumber utama informasi tentang teknologi digital dan kecerdasan buatan (AI) di Indonesia, dan minat pencarian publik dapat diukur melalui Google Trends. Belum ada perbandingan sistematis antara topik yang diliput tiap portal teknologi Indonesia dan topik yang dicari publik, sementara LDA, NMF, dan BERTopic dapat berperilaku berbeda pada tiap portal. Arus berita AI dan gawai 2026 yang cepat membuat pilihan portal oleh pembaca dan pilihan model oleh peneliti menjadi penting.

Objective: Penelitian ini mengusulkan *pipeline* model topik per portal dengan k tetap, yang kesesuaian agendanya diukur melalui korelasi Spearman terhadap Google Trends dengan koreksi Benjamini–Hochberg.

Methods: Rubrik teknologi Kompas, CNBC Indonesia, detikInet, Suara, dan Liputan6 (1 Januari–16 November 2026) diseimbangkan menjadi 3,907 dokumen per portal. Setiap portal dimodelkan dengan LDA, NMF, dan BERTopic (k = 12), lalu porsi bulanan tiap topik dikorelasikan dengan minat pencarian bulanan satu dari 30 istilah.

Results: NMF paling koheren dan beragam (rata-rata u_mass −1.258, diversity 0.910) dibandingkan LDA (−1.401; 0.790) dan BERTopic (−1.441; 0.888; 21.9% dokumen outlier). Topik AI berkorelasi positif dengan minat pencarian di kelima portal (ρ maksimum 0.33–0.78). Rata-rata ρ per portal: detikInet +0.14, Liputan6 +0.13, Kompas +0.09, CNBC +0.01, dan Suara −0.05. Hanya 3 dari 94 topik yang signifikan dan deret hanya berisi 11 titik bulanan, sehingga urutan ini hanyalah kecenderungan.

Conclusion: NMF paling layak untuk menafsirkan berita teknologi Indonesia, dan pemberitaan AI cenderung bergerak bersama minat publik di semua portal. Perbedaan antarportal belum dapat dibuktikan.

Keywords: topic modelling; agenda-setting; Google Trends; berita teknologi Indonesia; korelasi Spearman
