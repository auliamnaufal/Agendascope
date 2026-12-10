# ---- modul uas/cleaning.py ----
import re

_DASH = r"\s*[-–—�]\s*"

# lead  = pola yang dibuang hanya di AWAL teks (diterapkan berurutan)
# lines = baris yang dibuang utuh bila cocok (di mana pun)
# tail  = pola yang dibuang di AKHIR teks
BOILERPLATE = {
    "kompas": {
        "lead": [r"(ringkasan|rangkuman)(\s+(berita|artikel))?\s*:\s*\n", r"kompas\.com\w*" + _DASH],
        "lines": [r"terima kasih atas dukungan kepada kompas\.com", r"a post shared by"],
    },
    "cnbc": {
        "lead": [r"[a-z .]{2,30},\s*cnbc indonesia" + _DASH],
        "lines": [],
    },
    "suara": {
        "lead": [r"(-\s[^\n]*\n)+", r"suara\.com" + _DASH],
        "lines": [],
    },
    "detik": {
        "lead": [r"[a-z .]{2,30}\s+-\s+"],
        "lines": [r"simak video", r"\[gambas:"],
        "tail": [r"\s*\([a-z]{2,5}(/[a-z]{2,5})+\)\s*$"],   # inisial redaksi, mis. (asj/fay)
    },
    "liputan6": {  # teks sudah dibersihkan pemilik dataset; aturan ini hanya jaga-jaga
        "lead": [r"liputan6\.com,\s*[a-z .]{2,30}" + _DASH],
        "lines": [],
    },
    "_common": {
        "lead": [],
        "lines": [r"baca juga", r"advertisement\s*$", r"scroll to continue",
                  r"(penulis|editor|sumber|reporter)\s*:"],
    },
}

_URL = re.compile(r"(https?://\S+|www\.\S+)", re.I)
_EMAIL = re.compile(r"\S+@\S+\.\S+")
_MD = re.compile(r"\*{1,2}([^*\n]+)\*{1,2}")


def clean_text(text, portal):
    """Buang boilerplate portal + umum, rapikan spasi. Mengembalikan teks berbaris (\\n)."""
    rules = BOILERPLATE.get(portal, {"lead": [], "lines": []})
    t = str(text).replace("\r\n", "\n").replace("\r", "\n").strip()
    for pat in rules["lead"]:
        t = re.sub("^" + pat, "", t, count=1, flags=re.I).lstrip()
    line_pats = [re.compile("^" + p, re.I) for p in rules["lines"] + BOILERPLATE["_common"]["lines"]]
    kept = []
    for line in t.split("\n"):
        line = line.strip()
        if not line or any(p.match(line) for p in line_pats):
            continue
        line = _MD.sub(r"\1", line)
        line = _URL.sub(" ", line)
        line = _EMAIL.sub(" ", line)
        line = line.replace("�", " ")
        line = re.sub(r"[ \t]+", " ", line).strip()
        if line:
            kept.append(line)
    out = "\n".join(kept)
    for pat in rules.get("tail", []):
        out = re.sub(pat, "", out, flags=re.I)
    return out