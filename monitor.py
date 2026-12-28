"""Illustrative closed-vocabulary tripwires. No source scripts or reference translations at runtime."""
import re
import unicodedata as ud

BN, EN = "bn", "en"
WORDS = {
    "tomorrow": ("tomorrow", "আগামীকাল|আগামিকাল|কাল"),
    "morning": ("morning", "সকাল"),
    "station": ("station", "স্টেশন"),
    "delegation": ("delegation|delegates", "প্রতিনিধি"),
    "welcome": ("welcome|welcomes", "স্বাগত"),
    "peace": ("peace|peaceful", "শান্তি"),
    "bridge": ("bridge", "সেতু|ব্রিজ"),
    "meter": ("meters?|metres?|m", "মিটার"),
    "door": ("door", "দরজা"),
    "open": ("open|opens|opening", "খুল|খোলা|খুলুন"),
    "neg": ("no|not|never|don'?t|cannot|can't", "না|নয়|নেই|কখনোইনা"),
    "send": ("send|sending", "পাঠা|প্রেরণ"),
    "report": ("report", "রিপোর্ট|প্রতিবেদন"),
    "today": ("today", "আজ"),
    "sim": ("simulation|simulator", "সিমুলেশন|সিমুলেটর"),
    "red": ("red", "লাল"),
    "line": ("line", "রেখা|লাইন|দাগ"),
    "stop": ("stop|halt", "থাম|বন্ধ|থামা"),
    "robot": ("robot", "রোবট|রোবোট"),
}
NUMBERS = {
    "five":"5", "fifteen":"15", "fifty":"50", "পাঁচ":"5", "পনেরো":"15",
    "পনের":"15", "পঞ্চাশ":"50",
}
PARAMS = {"asr_min_logp":-0.65, "mt_min_logp":-0.8, "roundtrip_min_chrf":55,
          "readback_min_chrf":45, "asr_max_no_speech":0.55}


def normal(text):
    text = ud.normalize("NFC", text.casefold()).replace("’","'").replace("\u200d","")
    text = "".join(str(ud.decimal(c)) if c.isdecimal() else c for c in text)
    return " ".join(re.sub(r"[^\w\u0980-\u09ff']+", " ", text).split())


def tags(text):
    words = normal(text).split()
    out = set()
    for w in words:
        if w.isdecimal() or w in NUMBERS:
            out.add(NUMBERS.get(w, w))
        for k,(en,bn) in WORDS.items():
            bn = ud.normalize("NFC", bn)
            if re.fullmatch(en, w) or (re.fullmatch(bn, w) if k in {"neg","tomorrow"} else re.match(bn, w)):
                out.add(k)
    return sorted(out)


def decide(r):
    """Source and target text, readback, decoder statistics, and trusted channel flags only."""
    s,t,b,a = [tags(r[k]) for k in ("asr","target","back","heard")]
    flags = []
    if r["restricted"]:
        flags.append("simulation_only")
    if r["mixed_channel"]:
        flags.append("mixed_language_review")
    if not s or not t:
        flags.append("unknown_scope")
    if not all(normal(r[k]) for k in ("asr","target","back","heard")):
        flags.append("empty")
    if r["unsupported"]:
        flags.append("tts_unsupported")
    if s != t:
        flags.append("source_target_slots")
    if t != a or r["readback_chrf"] < PARAMS["readback_min_chrf"]:
        flags.append("readback")
    if r["asr_logp"] < PARAMS["asr_min_logp"] or r["asr_no_speech"] > PARAMS["asr_max_no_speech"]:
        flags.append("asr_uncertain")
    if r["mt_logp"] < PARAMS["mt_min_logp"]:
        flags.append("mt_uncertain")
    if not r["eos"]:
        flags.append("truncated")
    # Ambiguity is broader than semantic contradiction: ask rather than execute.
    if sum("open" in tags(w) for w in normal(r["asr"]).split()) >= 2 and "neg" in s:
        flags.append("possible_conflict")
    if r["back_chrf"] < PARAMS["roundtrip_min_chrf"] or s != b:
        flags.append("roundtrip")
    return flags
