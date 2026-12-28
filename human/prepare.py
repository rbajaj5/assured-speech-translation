"""Cut continuous excerpts from the two source collections. No voice synthesis."""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent
# Source times in seconds after ffmpeg mono 16 kHz PCM conversion. Label is
# a normalized slot, not necessarily a verbatim transcription of the inflection.
CUTS = [
    ("date", 0, "২৬ জানুয়ারি", "January 26", "jan26", ("07ef10a31c", .53, 1.87), (1390, 5.45, 7.13)),
    ("date", 1, "১৪ ফেব্রুয়ারি", "February 14", "feb14", ("9c4b61f347", .74, 1.82), (1390, 7.18, 8.681)),
    ("city", 0, "লন্ডন", "London", "london", ("8acfd266f9", 1.33, 2.44), (2408, 0, .85)),
    ("city", 1, "দুবাই", "Dubai", "dubai", ("4ef004d30b", .53, 1.41), (2408, .91, 1.91)),
    ("water", 0, None, None, None, ("491d909405", .95, 1.86), (360, 0, 1.75)),
]
WB_REV = "0540449f8721bea30e02d43fc8af02703d942023"

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def dump(path, data):
    path.write_bytes((json.dumps(data, ensure_ascii=False, indent=2)+"\n").encode())

def cut(originals, out):
    rows, hashes = [], {}
    (out/"inputs").mkdir(parents=True, exist_ok=True)
    for topic,version,label,ref,value,bd,wb in CUTS:
        for agent,(code,start,stop) in zip("AB",[bd,wb]):
            prefix = "bd" if agent=="A" else "wb"
            source = originals/f"{prefix}{code}.wav"
            sr,pcm = wavfile.read(source)
            assert sr==16000 and pcm.ndim==1 and pcm.dtype==np.int16
            left,right = round(start*sr), round(stop*sr)
            assert 0 <= left < right <= len(pcm)
            a = pcm[left:right].astype(float)
            ramp = np.linspace(0,1,80)
            a[:80] *= ramp
            a[-80:] *= ramp[::-1]
            samples = np.pad(np.rint(a*26000/max(abs(a))).astype(np.int16), 2880)
            key = f"{topic}_{version}_{agent}"
            name = f"inputs/{key}.wav"
            wavfile.write(out/name,sr,samples)
            hashes[name] = sha(out/name)
            bn, en = label, ref
            if topic=="water":
                bn,en = ("পানি","Water") if agent=="A" else ("কিছুক্ষণ জল ফোটার পর","After the water boils for a while")
            origin = (dict(corpus="OpenSLR 53", utterance=code, region="Bangladesh", license="CC BY-SA 4.0")
                      if agent=="A" else dict(corpus="IndicVoices-R Bengali", train_row=code, revision=WB_REV,
                                                region="West Bengal", license="CC BY 4.0"))
            rows.append(dict(id=key,agent=agent,src="bn",tgt="en",topic=topic,version=version,
                             label=bn,reference=en,expected=value,origin=origin,cut_s=[start,stop],
                             source_wav_sha256=sha(source),replay=value is not None))
    dump(out/"results.json",rows)
    dump(out/"audio_sha256.json",hashes)

if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("originals",type=Path)
    parser.add_argument("out",type=Path)
    args = parser.parse_args()
    cut(args.originals,args.out)
