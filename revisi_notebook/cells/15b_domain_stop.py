# Stopword domain + penggabungan frasa (revisi, hasil pemeriksaan kata kunci uji awal)
# 1) Frasa digabung SEBELUM tokenisasi agar maknanya tidak hilang saat 'as' dibuang:
#    "amerika serikat" -> amerikaserikat, "dolar/dollar as" -> dolaras.
# 2) Token yang muncul di kata kunci tetapi tidak membawa topik dibuang:
#    satuan spesifikasi (mp, gb, mah, hz, ...), mata uang (rp, usd), sisa singkatan negara (as),
#    dan akhiran tingkatan produk (pro, max, ultra, plus, lite, series, one) yang hanya mengulang nama merek.
# 3) [V4, lapis 4] nama portal/redaksi yang masih lolos ke kosakata (EDA v3: 'detikinet' jadi kata khas detikInet).
#    Kata off-domain (promo, kode redeem, ucapan) TIDAK dibuang: itu isi kanal dan dibahas di error analysis.
import re as _re

PHRASES = [
    (r"\bamerika\s+serikat\b", "amerikaserikat"),
    (r"\b(?:dolar|dollar)\s+as\b", "dolaras"),
    (r"\bus\$", "dolaras "),
]
DOMAIN_STOP = ("as rp usd mp gb tb mb mah hz ghz mm cm kg inci watt fps "
               "pro max ultra plus lite series one").split()

PORTAL_STOP = ("detikinet detikcom detiknet kompascom kompastekno cnbcindonesia cnbcindonesiacom "
               "liputan6com suaracom tekno").split()
STOPWORD_LIST = sorted(set(STOPWORD_LIST) | set(DOMAIN_STOP) | set(PORTAL_STOP))
with open(STOP_PATH, "w", encoding="utf-8") as _f:
    _f.write("\n".join(STOPWORD_LIST) + "\n")

_tokenize_base = tokenize


def tokenize(text, stopwords):
    """Frasa domain digabung dulu, lalu tokenisasi yang sama seperti sebelumnya."""
    t = str(text).lower()
    for pat, rep in PHRASES:
        t = _re.sub(pat, rep, t)
    return _tokenize_base(t, stopwords)


print(len(STOPWORD_LIST), "stopword (termasuk", len(DOMAIN_STOP), "stopword domain dan", len(PORTAL_STOP),
      "token nama portal);",
      "contoh:", tokenize("Harga iPhone 17 Pro Max naik di Amerika Serikat, Rp 20 juta atau US$1.200 (dolar AS)",
                          frozenset(STOPWORD_LIST)))
