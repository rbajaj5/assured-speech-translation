"""Rerun only the verifier's text translator. Use the original speech evidence."""
import argparse
import platform
from pathlib import Path
import pilot as p
from analyze import read
from civilian_drill.speech import gpu
from sentences.prepare import ROOT, save
from .spelling import variants, plain, ARMS

@p.torch.inference_mode()
def run(models,dest):
    if dest.exists():
        raise FileExistsError(dest)
    device=gpu()
    name="nllb-200-distilled-600M"
    path=models/name
    p.mt=p.AutoModelForSeq2SeqLM.from_pretrained(path,local_files_only=True,
              dtype=p.torch.float16,weights_only=True).eval().cuda()
    p.tokenizer=p.Tokenizer.from_file(str(path/"tokenizer.json"))
    p.translate("স্বাগতম","bn","en")
    dest.mkdir(parents=True)
    save(dest/"environment.json",dict(gpu=device,torch=p.torch.__version__,cuda=p.torch.version.cuda,
          python=platform.python_version(),mt=name,revision=p.MODELS[name],language=p.LANG,seed=p.SEED))
    rows=[]
    for i,(r,s) in enumerate(zip(read(ROOT/"run/source/results.json"),read(ROOT/"run/shadow.json")["rows"],strict=True)):
        assert s["id"]==r["id"]
        for source,text in (("asr",s["asr"]),("transcript",r["source"])):
            forms=variants(text)
            group=dict(id=r["id"],source=source,unmarked_input=plain(forms["raw"]),arms={})
            for arm in ARMS[i%4:]+ARMS[:i%4]:
                sentence=forms[arm]
                if sentence is None:
                    result=dict(input=None,status="ambiguous")
                else:
                    ids=p.tokenizer.encode(sentence,add_special_tokens=False).ids
                    p.torch.cuda.reset_peak_memory_stats()
                    (en,logp,eos),ms=p.clock(p.translate,sentence,"bn","en")
                    result=dict(input=sentence,status="translated",output=en,mt_ms=ms,eos=eos,
                                tokens=len(ids),unknown=ids.count(p.tokenizer.token_to_id("<unk>")),
                                logp=logp,peak_mib=round(p.torch.cuda.max_memory_allocated()/p.MIB,1))
                group["arms"][arm]=result
            rows.append(group)
            print(r["id"],source,*(group["arms"][k].get("output","HOLD")[:93] for k in ("bangla","raw")),flush=True)
    save(dest/"translations.json",rows)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--models",type=Path,default=Path("models"))
    ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args()
    run(args.models,args.out)
