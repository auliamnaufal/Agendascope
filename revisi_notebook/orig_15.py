# stopword = NLTK 'indonesian' + istilah berita/portal + hari/bulan + kata fungsi Inggris
# (sama dengan pipeline/resources/stopwords_id.txt; 820 kata)
import nltk
nltk.download("stopwords", quiet=True)
from nltk.corpus import stopwords as _nltk_sw
EXTRA_STOP = (
    "kompas cnbc suara detik liputan6 com jakarta baca juga foto video simak berita artikel tekno inet "
    "ringkasan rangkuman kompascom suaracom detikcom "
    "senin selasa rabu kamis jumat sabtu minggu "
    "januari februari maret april mei juni juli agustus september oktober november desember "
    "the of and in to for with on is are by from this that at an be it its or "
    "kompastekno salah memiliki wib"
).split()
STOPWORD_LIST = sorted(set(_nltk_sw.words("indonesian")) | set(EXTRA_STOP))
STOP_PATH = "/kaggle/working/stopwords_id.txt"
os.makedirs("/kaggle/working", exist_ok=True)
with open(STOP_PATH, "w", encoding="utf-8") as _f:
    _f.write("\n".join(STOPWORD_LIST) + "\n")
print(len(STOPWORD_LIST), "stopword")