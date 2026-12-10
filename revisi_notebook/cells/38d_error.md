## 9b. Error analysis

Error analysis membedah **di mana dan mengapa** model gagal. Skor rata-rata tidak cukup untuk itu. Semua temuan disimpan di `error_analysis.csv`, dengan format panjang: kode, portal, model, item, nilai, keterangan.

| Kode | Jenis kesalahan | Cara mendeteksi | Pertanyaan yang dijawab |
|---|---|---|---|
| E1 | Topik tidak koheren | 5 topik dengan NPMI terendah di model acuan + contoh judul | Topik seperti apa yang gagal? Campuran tema, kata umum, atau artefak? |
| E2 | Topik redundan | Pasangan topik dalam satu model dengan Jaccard token kata kunci ≥ 0,3 | Model mana yang memecah satu tema jadi beberapa topik? |
| E3 | Kontaminasi luar domain | Topik yang kata kuncinya memuat leksikon luar teknologi (promo, kode redeem, ucapan, olahraga, …) | Seberapa banyak isi kanal teknologi yang sebenarnya bukan teknologi? |
| E4 | Kegagalan struktural | Konfigurasi yang ditolak aturan degeneratif, % outlier, porsi topik terbesar | Model mana yang cenderung kolaps (satu topik raksasa) atau membuang dokumen? |
| E5 | Dokumen berkeyakinan rendah | Bobot topik terpilih < 0,3 (model distribusional) + contoh judul | Dokumen apa yang sulit ditempatkan? |
| E6 | Ketidaksepakatan antarmodel | ARI dan NMI penugasan topik antarpasangan model per portal | Apakah model-model melihat struktur yang sama? |
| E7 | Pemetaan topik ke istilah | Cek manual 30 pemetaan (`pemetaan_cek_manual.csv`, §10) | Seberapa tepat aturan pemetaan mekanis? |
| E8 | Kesalahan demo | Artikel di luar sampel (tidak terpilih saat *undersampling*) + 3 teks luar domain diprediksi dengan `demo_predict` | Bagaimana model bereaksi pada teks baru dan teks luar domain? |

Kolom `kategori_manual` di `error_analysis_cek.csv` diisi tim setelah membaca contoh judul. Pilihan kategorinya: *campuran tema*, *kata umum*, *luar domain*, *artefak preprocessing*, *wajar*.
