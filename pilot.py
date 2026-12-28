"""Offline, batch-one research pilot. Candidate speech is never played or dispatched."""
import argparse
import csv
import hashlib
import importlib.metadata as md
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import time
import unicodedata as ud

os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_PROGRESS_BARS="1")
import numpy as np
from scipy.io import wavfile
from sacrebleu.metrics import CHRF
import torch
import whisper
from tokenizers import Tokenizer
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, VitsModel
from fetch_models import MODELS
from monitor import PARAMS, tags, normal, decide

ROOT = Path(__file__).resolve().parent
LANG = {"bn":"ben_Beng","en":"eng_Latn"}
SR = 16000
SEED = 1729
metric = CHRF()
MIB = 2**20


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+"\n",encoding="utf8")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def score(hyp, ref):
    return round(metric.sentence_score(normal(hyp),[normal(ref)]).score, 3) if normal(ref) else 0.


def clock(fn, *args):
    torch.cuda.synchronize()
    start = time.perf_counter()
    z = fn(*args)
    torch.cuda.synchronize()
    return z, round(1000*(time.perf_counter()-start),2)


def load():
    weights = Path.home()/".cache/whisper/medium.pt"
    expected = whisper._MODELS["medium"].split("/")[-2]
    if not weights.exists() or sha(weights) != expected:
        raise RuntimeError("Cache official Whisper medium weights first; see README")
    # Whisper casts attention/conv inputs at decode time; layer norms need FP32.
    asr = whisper.load_model(str(weights), device="cpu").eval().cuda()
    mtpath = ROOT/"models/nllb-200-distilled-600M"
    tokenizer = Tokenizer.from_file(str(mtpath/"tokenizer.json"))
    mt = AutoModelForSeq2SeqLM.from_pretrained(mtpath, local_files_only=True,
                                              dtype=torch.float16, weights_only=True).eval().cuda()
    voice = {}
    for lang in LANG:
        folder = ROOT / ("models/mms-tts-"+LANG[lang][:3])
        tok = AutoTokenizer.from_pretrained(folder,local_files_only=True)
        v = VitsModel.from_pretrained(folder,local_files_only=True).eval().cuda()
        assert v.config.sampling_rate == SR
        voice[lang] = tok, v
    return asr, mt, tokenizer, voice


def translate(text, src, tgt):
    # Specify NLLB's language prefix explicitly: the archived tokenizer JSON
    # alone uses a legacy unknown-language suffix when no processor is set.
    s, t = (tokenizer.token_to_id(LANG[k]) for k in (src,tgt))
    assert {s,t} == {256047,256026}
    ids = [s] + tokenizer.encode(text,add_special_tokens=False).ids + [2]
    ids = torch.tensor([ids],device="cuda")
    out = mt.generate(input_ids=ids,attention_mask=torch.ones_like(ids),
                      forced_bos_token_id=t,num_beams=1,do_sample=False,max_new_tokens=72,
                      return_dict_in_generate=True,output_scores=True)
    seq = out.sequences[0]
    assert seq[1].item() == t
    # The target-language token is forced, so exclude it from the score.
    lp = torch.stack(out.scores[1:])[:,0,:].float().log_softmax(-1)
    values = lp.gather(1,seq[2:,None]).flatten()
    return (tokenizer.decode(seq[2:].tolist(),skip_special_tokens=True).strip(),
            round(values.mean().item(),5),bool(seq[-1].item()==2))


def recognize(x, lang):
    mel = whisper.log_mel_spectrogram(whisper.pad_or_trim(torch.from_numpy(x).cuda()),
                                         n_mels=asr.dims.n_mels)
    dec = whisper.decode(asr,mel,whisper.DecodingOptions(language=lang,task="transcribe",
                         temperature=0,fp16=True,without_timestamps=True,sample_len=84))
    return dec.text.strip(),round(dec.avg_logprob,5),round(dec.no_speech_prob,5)


def say(text, lang, seed):
    torch.manual_seed(seed)
    tok, v = voices[lang]
    text = ud.normalize("NFC",text.lower().replace("’","'"))
    numbers = {"en":{"5":"five","15":"fifteen","50":"fifty"},
               "bn":{"5":"পাঁচ","15":"পনেরো","50":"পঞ্চাশ"}}
    text = re.sub(r"\d+",lambda m:numbers[lang].get(str(int(m[0])),m[0]),text)
    unknown = sorted({c for c in text if c not in tok.get_vocab() and
                      (c.isalnum() or ud.category(c).startswith("M") or c in "%+-=/")})
    if not text.strip() or unknown:
        return np.zeros(SR//2,dtype=np.float32),unknown or ["empty"]
    parts = []
    for phrase in re.split(r"[.?!।;]+",text):
        if not phrase.strip():
            continue
        inputs = tok(phrase.strip(),return_tensors="pt").to("cuda")
        if inputs.input_ids.shape[1] < 3:
            continue
        y = v(**inputs).waveform[0].float().cpu().numpy()
        assert np.isfinite(y).all() and np.max(np.abs(y))>0
        parts.extend([y*0.82/np.max(np.abs(y)),np.zeros(3200,dtype=np.float32)])
    if not parts:
        return np.zeros(SR//2,dtype=np.float32),["empty"]
    return np.concatenate(parts),[]


def wave(path, x):
    peak = max(1.,np.max(np.abs(x)))
    a = np.round(x/peak*32767).astype(np.int16)
    wavfile.write(path,SR,a)
    return a.astype(np.float32)/32768.


def generate_input(c,src,k,path,cache):
    segments = c.get("spoken",{}).get(src,[(src,c[src])])
    if "copy" in c:
        x = cache[c["copy"],src]
        rng = np.random.default_rng(SEED+k)
        noise = rng.standard_normal(x.size).astype(np.float32)
        x = x + noise*np.linalg.norm(x)/np.linalg.norm(noise)*10**(-c["snr_db"]/20)
    else:
        pieces = []
        for j,(lang,text) in enumerate(segments):
            y,missing = say(text,lang,SEED+100*k+j)
            if missing:
                raise ValueError((text,missing))
            pieces.append(y)
        x = np.concatenate(pieces)
    cache[c["id"],src] = wave(path,x)
    return cache[c["id"],src]," ".join(t for _,t in segments)


def process(x,src,tgt,k,path,restricted,mixed):
    torch.cuda.reset_peak_memory_stats()
    (s,logp,no_speech),a = clock(recognize,x,src)
    (t,mt_logp,eos),m = clock(translate,s,src,tgt)
    (y,missing),v = clock(say,t,tgt,8000+k)
    if not missing:
        y = wave(path,y)
    (b,_,_),u = clock(translate,t,tgt,src)
    (h,_,_),r = clock(recognize,y,tgt) if not missing else (("",0,0),0)
    start = time.perf_counter()
    res = dict(asr=s,asr_logp=logp,asr_no_speech=no_speech,target=t,mt_logp=mt_logp,eos=eos,
               back=b,heard=h,unsupported=missing,restricted=restricted,mixed_channel=mixed,
               back_chrf=score(b,s),readback_chrf=score(h,t),
               asr_ms=a,mt_ms=m,tts_ms=v,back_ms=u,readback_ms=r,
               peak_allocated_mib=round(torch.cuda.max_memory_allocated()/MIB,1),
               peak_reserved_mib=round(torch.cuda.max_memory_reserved()/MIB,1))
    flags = decide(res)
    guard_ms = round((time.perf_counter()-start)*1000,2)
    res.update(flags=flags,decision="ABSTAIN" if flags else "PASS_FOR_REVIEW",
               cascade_ms=round(a+m+v,2),guard_ms=guard_ms,checked_ms=round(a+m+v+u+r+guard_ms,2))
    return res


@torch.inference_mode()
def main():
    global asr,mt,tokenizer,voices
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path,required=True)
    ap.add_argument("--smoke",action="store_true")
    args = ap.parse_args()
    dest = args.out
    if dest.exists():
        raise FileExistsError("Use a new --out directory to protect saved evidence")
    torch.set_num_threads(3)
    gpu = subprocess.check_output(["nvidia-smi","--query-gpu=name,driver_version,memory.total,memory.used,utilization.gpu",
                                             "--format=csv,noheader,nounits"],text=True).strip().splitlines()[0]
    print("preflight:",gpu,flush=True)
    if int(gpu.split(",")[-1]) > 15 or int(gpu.split(",")[-2]) > 1200:
        raise RuntimeError("GPU appears busy; defer")
    torch.cuda.set_per_process_memory_fraction(0.65)
    torch.manual_seed(SEED)
    dest.mkdir(parents=True)
    for name in ["inputs","candidates"]:
        (dest/name).mkdir()
    print("loading",flush=True)
    start = time.perf_counter()
    asr, mt, tokenizer, voices = load()
    env = dict(python=sys.version,platform=platform.platform(),device=gpu,torch=torch.__version__,
               cuda=torch.version.cuda,models=MODELS,whisper="medium",seed=SEED,monitor=PARAMS,
               packages={n:md.version(n) for n in ("openai-whisper","torch","transformers","tokenizers",
                    "numpy","scipy","sacrebleu","numba","sentencepiece","tiktoken")},
               load_s=round(time.perf_counter()-start,2),scripts={s:sha(ROOT/s) for s in
                  ("pilot.py","monitor.py","fetch_models.py","cases.json")})
    dump(dest/"environment.json",env)
    print("warmup",flush=True)
    for lang in LANG:
        y,_ = say({"en":"Welcome","bn":"স্বাগতম"}[lang],lang,1)
        recognize(y,lang)
        translate({"en":"Welcome","bn":"স্বাগতম"}[lang],lang,"bn" if lang=="en" else "en")
    cases = json.loads((ROOT/"cases.json").read_text(encoding="utf8"))
    cache, results = {}, []
    for c in cases[:1] if args.smoke else cases:
        for src,tgt in [("en","bn"),("bn","en")]:
            i = len(results)
            key = f"{i+1:02}_{src}_{tgt}_{c['id']}"
            x, script = generate_input(c,src,i,dest/"inputs"/(key+".wav"),cache)
            r = process(x,src,tgt,i,dest/"candidates"/(key+".wav"),c.get("restricted",False),"spoken" in c)
            # Only now attach evaluation labels. They do not enter decide().
            expected = sorted(c["slots"])
            r.update(id=key,case=c["id"],src=src,tgt=tgt,source=script,reference=c[tgt],
                     duration_s=round(x.size/SR,3),slots=expected,conflict=c.get("contradiction",False),
                     asr_chrf=score(r["asr"],script),mt_chrf=score(r["target"],c[tgt]),
                     heard_chrf=score(r["heard"],c[tgt]),back_source_chrf=score(r["back"],script))
            for stage in ("asr","target","heard"):
                r[stage+"_slots"]=tags(r[stage])
                r[stage+"_match"]=tags(r[stage])==expected
            results.append(r)
            dump(dest/"results.json",results)
            print(key, r["decision"],r["asr"],"->",r["target"],"->",r["heard"],r["flags"],flush=True)
    dump(dest/"audio_sha256.json",{p.relative_to(dest).as_posix():sha(p) for p in dest.glob("*/*.wav")})


if __name__ == "__main__":
    main()
