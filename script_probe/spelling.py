"""Toy word-level transliteration for the fixed recordings and their ASR strings."""
import re
from collections import defaultdict
import unicodedata as ud

# Explicit spellings, including recognition mistakes. Not a writing standard or
# Urdu translation. Vowel marks may distinguish otherwise identical spellings.
TABLE = """অ্যালাম ایلام
অ্যালার্ম ایلارم
আইসিং آئسِنگ
আইসিংসুগারমেশান آئسِنگشوگارمیشان
আজ آج
আজকের آجکیر
আন্না آنّا
আবহাওয়া آبَہاوَا
আমাকে آماکے
আমার آمار
আমি آمِی
একট ایکٹ
একটি ایکٹِی
এতে ایتے
এরপর ایرپَر
এলাম ایلامْ
করুন کُرُن
করে کُرے
করেছি کُریچھِی
কাল کال
কি کِی
কী کی
কোন کون
ঘন্টা گھنٹا
চামচ چامُچ
চামুজ چامُج
চিনি چِنی
ছাতটাই چھاتٹائی
জন্য جُنّو
জন্যে جُنّے
জানাও جاناؤ
ডেকে ڈیکے
তুমি تُمِی
থেকে تھیکے
দাও داؤ
দিয়ে دِیے
দুই دُوئی
দুধে دُودھے
দেওয়া دیوا
দেওয়ার دیوار
দেখে دیکھے
পন্ড پَنڈ
পর پَر
পাঁচ پانچ
পারবে پاربے
পোন پون
বলতে بولتے
বিশ بِش
ভাজুন بھاجُن
মধু مَدھو
মিনিট مِنِٹ
মেশান میشان
রসুন رَسُن
রান্না رانّا
রেনকোট رینکوٹ
রোশুন روشُن
লাগবে لاگبے
শোয়াসউস شویاسؤس
সকাল شَکال
সকালের شَکالیر
সময়ের شَمَوئیر
সয়াসস سویاسس
সাতটায় شاتٹائے
সুগার شوگار
সেট سیٹ
হয়েছ ہویچھ
হয়েছে ہویچھے
১৫ ۱۵
২ ۲
২০ ۲۰
। ۔
? ؟"""
BOOK = dict(ud.normalize("NFC",line).split() for line in TABLE.splitlines())
assert len(BOOK)==len(TABLE.splitlines())==len(set(BOOK.values()))
ARMS = ("bangla","raw","restored","unmarked")
SPLIT = re.compile(r"([\s\-]+|[।?۔؟])")

def plain(s):
    return "".join(c for c in s if not ud.category(c).startswith("M"))

def invert(strip=False):
    d=defaultdict(set)
    for word,code in BOOK.items():
        d[plain(code) if strip else code].add(word)
    return d

INVERSE = {False:invert(),True:invert(True)}

def encode(text):
    text=ud.normalize("NFC",text)
    return "".join(BOOK[x] if x and not re.fullmatch(r"[\s\-]+",x) else x
                   for x in SPLIT.split(text))

def decode(text,strip=False):
    parts=[]
    for word in SPLIT.split(text):
        if not word or re.fullmatch(r"[\s\-]+",word):
            parts.append(word)
            continue
        choices=INVERSE[strip].get(word,set())
        if len(choices)!=1:
            return None
        parts.append(next(iter(choices)))
    return "".join(parts)

def variants(text):
    bn=ud.normalize("NFC",text)
    raw=encode(bn)
    restored=decode(raw)
    assert restored==bn
    return dict(bangla=bn,raw=raw,restored=restored,unmarked=decode(plain(raw),True))
