"""Offline shadow review for SeamlessM4T, in a separate GPU process."""
import argparse
import json
import subprocess
from pathlib import Path
import torch

import pilot as p
from paired import specialized


@torch.inference_mode()
def review(base, dest):
    if (dest/"results.json").exists():
        raise FileExistsError("Review exists")
    cpu = subprocess.check_output(["nvidia-smi","--query-gpu=memory.used,utilization.gpu",
                                "--format=csv,noheader,nounits"],text=True).splitlines()[0]
    used,busy=map(int,cpu.split(","))
    if used>1200 or busy>15:
        raise RuntimeError("GPU busy")
    torch.set_num_threads(3)
    torch.cuda.set_per_process_memory_fraction(.73)
    en,p.mt,p.tokenizer,unused = p.load()
    del unused
    bn = specialized()
    torch.cuda.empty_cache()
    scores=[]
    for lang,model in [("en",en),("bn",bn)]:
        p.asr = model
        p.recognize(p.np.zeros(16000,dtype=p.np.float32),lang)
        p.translate("Welcome" if lang=="en" else "স্বাগতম",lang,"bn" if lang=="en" else "en")
    refs=json.loads((base/"results.json").read_text(encoding="utf8"))
    raw=json.loads((dest/"raw.json").read_text(encoding="utf8"))
    assert len(refs)==len(raw)==18
    for ref,d in zip(refs,raw,strict=True):
        key=d["id"]
        src,tgt=ref["src"],ref["tgt"]
        inp=base/"inputs"/(key+".wav")
        assert key==ref["id"] and p.sha(inp)==d["input_sha256"]
        x,y=[p.wavfile.read(file)[1].astype(p.np.float32)/32768. for file in
             (inp,dest/"candidates"/(key+".wav"))]
        torch.cuda.reset_peak_memory_stats()
        p.asr=bn if src=="bn" else en
        (s,lp,nos),a=p.clock(p.recognize,x,src)
        p.asr=bn if tgt=="bn" else en
        (h,_,_),v=p.clock(p.recognize,y,tgt)
        (b,_,_),u=p.clock(p.translate,d["target"],tgt,src)
        t=d["target"]
        row=dict(**d,asr=s,asr_logp=lp,asr_no_speech=nos,heard=h,back=b,unsupported=[],
                 mixed_channel=ref["mixed_channel"],restricted=ref["restricted"],
                 back_chrf=p.score(b,s),readback_chrf=p.score(h,t),
                 asr_ms=a,readback_ms=v,back_ms=u,shadow_ms=round(a+v+u,2),
                 shadow_peak_mib=round(torch.cuda.max_memory_allocated()/p.MIB,1))
        # No comparable per-token logp from this interface: disable this test.
        flags=p.decide(dict(row,mt_logp=float("inf")))
        row.update(mt_logp=None,flags=flags,decision="ABSTAIN" if flags else "PASS_FOR_REVIEW")
        for field in ("case","src","tgt","source","reference","duration_s","slots","conflict"):
            row[field]=ref[field]
        for stage in ("asr","target","heard"):
            row[stage+"_slots"]=p.tags(row[stage])
            row[stage+"_match"]=row[stage+"_slots"]==row["slots"]
        row.update(asr_chrf=p.score(s,ref["source"]),mt_chrf=p.score(t,ref["reference"]),
                   heard_chrf=p.score(h,ref["reference"]),back_source_chrf=p.score(b,ref["source"]))
        scores.append(row)
        print(key, h, flags,flush=True)
    p.dump(dest/"results.json",scores)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--baseline",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    review(args.baseline,args.out)
