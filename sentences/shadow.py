"""Independent Bengali ASR -> English text check on the same WAV as direct S2S."""
import argparse
from pathlib import Path
import paired
import pilot as p
from analyze import read, wav_hash
from civilian_drill.speech import gpu

@p.torch.inference_mode()
def run(root, models):
    out=root/"shadow.json"
    if out.exists():
        raise FileExistsError(out)
    device=gpu()
    paired.FOLDER=models/"whisper-small-bn-v2"
    p.asr=paired.specialized()
    path=models/"nllb-200-distilled-600M"
    p.mt=p.AutoModelForSeq2SeqLM.from_pretrained(path,local_files_only=True,
              dtype=p.torch.float16,weights_only=True).eval().cuda()
    p.tokenizer=p.Tokenizer.from_file(str(path/"tokenizer.json"))
    p.recognize(p.np.zeros(p.SR,dtype=p.np.float32),"bn")
    p.translate("স্বাগতম","bn","en")
    hashes=read(root/"source/audio_sha256.json")
    rows=[]
    for r in read(root/"source/results.json"):
        name="inputs/"+r["id"]+".wav"
        source=root/"source"/name
        assert wav_hash(source)==hashes[name]
        sr,x=p.wavfile.read(source)
        assert sr==p.SR
        p.torch.cuda.reset_peak_memory_stats()
        (bn,lp,nos),a=p.clock(p.recognize,x.astype(p.np.float32)/32768.,"bn")
        (en,mtlp,stop),t=p.clock(p.translate,bn,"bn","en")
        print(r["id"],bn,en,flush=True)
        rows.append(dict(id=r["id"],source_sha256=hashes[name],asr=bn,asr_ms=a,asr_logp=lp,
                         no_speech=nos,translation=en,mt_ms=t,mt_logp=mtlp,eos=stop,
                         peak_mib=round(p.torch.cuda.max_memory_allocated()/p.MIB,1)))
    p.dump(out,dict(gpu=device,asr=paired.NAME,asr_rev=paired.REV,
                     mt=p.MODELS["nllb-200-distilled-600M"],rows=rows))

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--models",type=Path,default=Path("models"))
    ap.add_argument("--run",type=Path,default=Path("sentences/run"))
    args=ap.parse_args()
    run(args.run,args.models)
