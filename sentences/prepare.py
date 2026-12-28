"""Whole utterances, no cuts, stitching, synthesis, or duration changes."""
import argparse
import hashlib
import json
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WB_REV = "0540449f8721bea30e02d43fc8af02703d942023"
# A topic's versions are fictional alternatives, not authentic pairs or conversations.
SENTENCES = {
    "cook": [
        ("bd00e1c4c2c0","চিনি দিয়ে রান্না করুন","Cook it with sugar."),
        ("bd350c0855fa","১৫-২০ মিনিট রান্না করুন","Cook it for fifteen to twenty minutes.")],
    "fry": [
        ("bd678f62abe3","রসুন দিয়ে ভাজুন","Fry it with garlic."),
        ("bd11c69426d5","সয়াসস দিয়ে ভাজুন","Fry it with soy sauce.")],
    "mix": [
        ("bd0ef064d4ad","এতে আইসিং সুগার মেশান","Mix icing sugar into it."),
        ("bd6f17030260","এরপর দুধে ২ চামচ মধু মেশান","Then mix two spoonfuls of honey into the milk.")],
    "alarm": [
        ("wb7458","সকাল সাতটায় আমার জন্য অ্যালার্ম দাও","Set an alarm for me at seven in the morning."),
        ("wb6901","পাঁচ ঘন্টা পর আমাকে ডেকে দেওয়ার জন্যে একটি অ্যালার্ম দাও","Set an alarm to wake me up in five hours.")],
    "weather": [
        ("wb3399","আমাকে আজকের আবহাওয়া জানাও","Tell me today's weather."),
        ("wb6560","আমার কি আজ রেনকোট লাগবে","Will I need a raincoat today?")],
    "query": [
        ("wb2417","তুমি কি বলতে পারবে আমি কী কী অ্যালার্ম সেট করেছি","Can you tell me which alarms I have set?"),
        ("wb9404","কাল সকালের জন্য কোন সময়ের অ্যালার্ম দেওয়া হয়েছে","What time is the alarm set for tomorrow morning?")],
}

def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def save(f,v):
    f.write_bytes((json.dumps(v,indent=2,ensure_ascii=False)+"\n").encode())

def prepare(catalog,out):
    (out/"inputs").mkdir(parents=True,exist_ok=False)
    rows, hashes = [], {}
    bd = {line.split()[0]:line.split("\t")[-1] for line in
          (catalog/"bd53.tsv").read_text(encoding="utf8").splitlines() if line.strip()}
    for topic, versions in SENTENCES.items():
        for v,(name,text,en) in enumerate(versions):
            src = catalog/"untrimmed"/(name+".wav")
            if name.startswith("wb"):
                i = int(name[2:])
                shard,offset = divmod(i,2494)
                data=json.loads((catalog/f"wb{shard}.json").read_text(encoding="utf8"))[offset]
                assert data["state"]==0 and data["text"]==text
                origin=dict(region="West Bengal",dataset="IndicVoices-R Bengali",train_row=i,
                            revision=WB_REV,license="CC BY 4.0")
            else:
                assert bd[name[2:]]==text
                origin=dict(region="Bangladesh",dataset="OpenSLR 53",utterance=name[2:],license="CC BY-SA 4.0")
            key=f"{topic}_{v}"
            file=f"inputs/{key}.wav"
            with wave.open(str(src)) as w:
                assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(16000,1,2)
                duration=w.getnframes()/16000
            (out/file).write_bytes(src.read_bytes())
            hashes[file]=digest(src)
            rows.append(dict(id=key,topic=topic,version=v,src="bn",tgt="en",source=text,
                             gloss=en,origin=origin,duration=duration))
    save(out/"results.json",rows)
    save(out/"audio_sha256.json",hashes)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("catalog",type=Path)
    ap.add_argument("out",type=Path)
    args=ap.parse_args()
    prepare(args.catalog,args.out)
