"""Produce CUDA pair scores for synthetic controls and fixed real-speech evidence."""
import argparse
from pathlib import Path
from time import perf_counter
import torch
import transformers
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from analyze import read
from civilian_drill.speech import gpu
from multiscript.protocol import ROOT as OLD, ARMS
from multiscript.replay import checked, PREVIOUS, save, digest
from .fetch import LOCAL, MODEL, REV
from .guard import CONTROLS, pairs, decision

ROOT=Path(__file__).resolve().parent


def requests(run):
    for name,_,a,b in CONTROLS:
        yield ("control",name,"pair"),[a,b],True
    direct=read(PREVIOUS/"run/direct/raw.json")
    observed=read(PREVIOUS/"run/direct/observer.json")["rows"]
    mt=checked(run)
    for stream in ("asr","transcript"):
        for t,o in zip(direct,observed,strict=True):
            k=t["id"]
            assert k==o["id"]
            for arm in ARMS:
                m=mt[k,stream,arm]
                yield (stream,k,arm),[t["target"],o["heard"],m["output"]],t["eos"] and m["eos"]


@torch.inference_mode()
def infer(run,out):
    if out.exists():
        raise FileExistsError(out)
    info=gpu()
    print(info,flush=True)
    tok=AutoTokenizer.from_pretrained(LOCAL,local_files_only=True,trust_remote_code=False)
    model=AutoModelForSequenceClassification.from_pretrained(LOCAL,local_files_only=True,
                use_safetensors=True,trust_remote_code=False).eval().cuda()
    assert model.config.id2label=={0:"contradiction",1:"entailment",2:"neutral"}
    def predict(texts):
        left,right=zip(*pairs(texts))
        batch=tok(list(left),list(right),padding=True,truncation=False,return_tensors="pt").to("cuda")
        assert batch.input_ids.shape[1]<=model.config.max_position_embeddings
        return model(**batch).logits.float().softmax(-1)[:,1].tolist()
    predict(["Turn left.","Go left.","Take a left."])
    torch.cuda.reset_peak_memory_stats()
    rows=[]
    for (source,name,arm),texts,complete in requests(run):
        torch.cuda.synchronize()
        start=perf_counter()
        scores=predict(texts)
        passed,reasons=decision(texts,scores,complete)
        torch.cuda.synchronize()
        elapsed=(perf_counter()-start)*1000
        rows.append(dict(source=source,id=name,arm=arm,texts=texts,complete=complete,
                         entailment=scores,accepted=passed,reasons=reasons,ms=round(elapsed,3)))
        if source=="control" or passed:
            print(source,name,arm,passed,round(min(scores),3),reasons,flush=True)
    code={p:digest(ROOT/p) for p in ["fetch.py","guard.py","infer.py"]}
    out.mkdir(parents=True)
    save(out/"scores.json",rows)
    save(out/"environment.json",dict(model=MODEL,revision=REV,torch=torch.__version__,
        cuda=torch.version.cuda,gpu=info,transformers=transformers.__version__,precision="float32",
        peak_mib=round(torch.cuda.max_memory_allocated()/2**20,1),hashes=code,
        outputs=digest(run/"outputs.json"),weights=digest(LOCAL/"model.safetensors")))
    current=checked(run)
    prior=checked(OLD/"run")
    print("Identical Qwen outputs",sum(current[k]["output"]==prior[k]["output"] for k in prior),"/",len(prior))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--run",type=Path,default=ROOT/"run")
    p.add_argument("--out",type=Path,default=ROOT/"nli")
    args=p.parse_args()
    infer(args.run,args.out)
