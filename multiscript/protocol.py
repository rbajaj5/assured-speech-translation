"""Matched controls for a fixed 12-recording audit. No reference gloss in prompts."""
from pathlib import Path
from analyze import read
from script_probe.spelling import BOOK, variants
from sentences.prepare import ROOT as ORIGINAL

ROOT=Path(__file__).resolve().parent
ARMS=("bangla","raw","bangla_key","raw_key")
# Separate ordinary-language positive controls, neither used as examples nor scored in replay.
CHECKS={
    "Urdu":[("coat","کیا مجھے آج برساتی کوٹ کی ضرورت ہے؟"),
            ("forecast","مجھے آج کے موسم کے بارے میں بتاؤ۔"),
            ("duration","پندرہ سے بیس منٹ تک پکائیں۔"),
            ("garlic","لہسن کے ساتھ تلیں۔")],
    "Persian":[("coat","آیا امروز به بارانی نیاز دارم؟"),
               ("forecast","دربارهٔ هوای امروز به من بگو."),
               ("duration","پانزده تا بیست دقیقه بپزید."),
               ("garlic","با سیر سرخ کنید.")],
}
HEADER=("Translate the following {lang} sentence into English. Preserve the action, numbers, units, "
        "negation and whether it is a question. Return only the English translation.")
HINT=(" The language is Bengali whether written in Bengali letters or phonetically in "
      "Perso-Arabic letters. Do not translate it as Urdu or Persian.")
KEY="\nSpelling key (Bengali = alternate spelling):\n"+"\n".join(
    f"{bn} = {other}" for bn,other in sorted(BOOK.items()))
def prompt(text,lang="Bengali",key=False):
    head=HEADER.format(lang=lang)
    if lang=="Bengali":
        head+=HINT
        if key:
            head+=KEY
    return head+"\nSentence: "+text

def schedule():
    # Interleave letter systems and key conditions, with independent, stateless calls.
    base=read(ORIGINAL/"run/source/results.json")
    recognized=read(ORIGINAL/"run/shadow.json")["rows"]
    original=read(ROOT.parent/"script_probe/run/translations.json")
    for i,(row,heard) in enumerate(zip(base,recognized,strict=True)):
        assert row["id"]==heard["id"]
        for j,(source,text) in enumerate([("asr",heard["asr"]),("transcript",row["source"])]):
            prior=original[i*2+j]
            assert prior["source"]==source and prior["id"]==row["id"]
            forms=variants(text)
            n=(i+j)%len(ARMS)
            for arm in ARMS[n:]+ARMS[:n]:
                mode=arm.split("_")[0]
                assert forms[mode]==prior["arms"][mode]["input"]
                yield row["id"],source,arm,forms[mode],prompt(forms[mode],key=arm.endswith("_key"))
    for lang,items in CHECKS.items():
        for name,text in items:
            yield name,"control",lang,text,prompt(text,lang)
