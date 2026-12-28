"""Unified S2ST comparison. Load the model separately from the shadow reviewer."""
import argparse
import json
import subprocess
from pathlib import Path
import time

import numpy as np
import torch
from transformers import SeamlessM4Tv2ForSpeechToSpeech, SeamlessM4TFeatureExtractor
from fetch_direct import FOLDER, REV, REPO
import pilot as p


@torch.inference_mode()
def run(source,dest):
    if dest.exists():
        raise FileExistsError(dest)
    gpu = subprocess.check_output(["nvidia-smi","--query-gpu=name,driver_version,memory.total,memory.used,utilization.gpu",
                                     "--format=csv,noheader,nounits"],text=True).strip().splitlines()[0]
    print(gpu,flush=True)
    if int(gpu.split(",")[-1]) > 15 or int(gpu.split(",")[-2]) > 1200:
        raise RuntimeError("Defer while GPU busy")
    torch.set_num_threads(3)
    torch.cuda.set_per_process_memory_fraction(.70)
    torch.manual_seed(p.SEED)
    refs = json.loads((source/"results.json").read_text(encoding="utf8"))
    hashes = json.loads((source/"audio_sha256.json").read_text())
    start=time.perf_counter()
    processor = SeamlessM4TFeatureExtractor.from_pretrained(FOLDER,local_files_only=True)
    model=SeamlessM4Tv2ForSpeechToSpeech.from_pretrained(
        FOLDER,local_files_only=True,dtype=torch.bfloat16,use_safetensors=True).eval().cuda()
    print("loaded",flush=True)
    cfg=model.generation_config
    assert model.config.sampling_rate==16000
    for lang in ("eng","ben"):
        assert lang in cfg.vocoder_lang_code_to_id and lang in cfg.t2u_lang_code_to_id
    env=dict(gpu=gpu,revision=REV,repo=REPO,load_s=round(time.perf_counter()-start,2),
             precision="bf16",source=source.as_posix(),script_sha256=p.sha(Path(__file__)))

    def speak(x,tgt):
        features=processor(x,sampling_rate=16000,return_tensors="pt")
        ins={k:v.cuda().to(model.dtype) if v.is_floating_point() else v.cuda()
             for k,v in features.items()}
        out=model.generate(**ins,tgt_lang=tgt,return_intermediate_token_ids=True,
                           text_max_new_tokens=72,text_num_beams=1,text_do_sample=False,
                           speech_do_sample=False)
        n=int(out.waveform_lengths.item())
        y=out.waveform.reshape(-1)[:n].float().cpu().numpy()
        if n!=len(y):
            print("length mismatch", n,len(y))
        assert len(y)==n and n and np.isfinite(y).all() and np.max(np.abs(y))>1e-6
        ids=out.sequences[0].tolist()
        assert ids[1]==cfg.text_decoder_lang_to_code_id[tgt]
        text="".join(cfg.id_to_text[str(i)] for i in ids[2:] if i>3).replace("▁"," ").strip()
        return y,text,ids

    results=[]
    for i,ref in enumerate(refs):
        key=ref["id"]
        srcfile="inputs/"+key+".wav"
        assert p.sha(source/srcfile)==hashes[srcfile]
        sr,a=p.wavfile.read(source/srcfile)
        assert sr==16000 and a.ndim==1
        x=a.astype(np.float32)/32768.
        tgt=p.LANG[ref["tgt"]][:3]
        if i==0:
            speak(x,tgt)
            (dest/"candidates").mkdir(parents=True)
            p.dump(dest/"environment.json",env)
        torch.cuda.reset_peak_memory_stats()
        (y,text,ids),ms=p.clock(speak,x,tgt)
        p.wave(dest/"candidates"/(key+".wav"),y)
        results.append(dict(id=key,target=text,direct_ms=ms,ids=ids,eos=ids[-1]==cfg.eos_token_id,
                            peak_allocated_mib=round(torch.cuda.max_memory_allocated()/p.MIB,1),
                            peak_reserved_mib=round(torch.cuda.max_memory_reserved()/p.MIB,1),
                            input_sha256=hashes[srcfile]))
        p.dump(dest/"raw.json",results)
        print(key,text,len(y)/sr,ms,flush=True)
    p.dump(dest/"audio_sha256.json",{f.relative_to(dest).as_posix():p.sha(f) for f in dest.glob("*/*.wav")})


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--baseline",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args()
    run(args.baseline,args.out)
