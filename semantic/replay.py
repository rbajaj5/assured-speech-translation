"""Matched playback experiments. Generate a CUDA run, or audit it from saved pair scores."""
import argparse
import json
from collections import Counter
from pathlib import Path

from analyze import read
from multiscript.replay import ARMS, PREVIOUS, checked, previous, save, digest, ROOT as OLD
from regional.replay import compare, tape, scalar, POLICIES, OUTCOMES, TRIALS
from .guard import decision, CONTROLS, PRIMARY, THRESHOLDS

ROOT=Path(__file__).resolve().parent
MODES={"asr":("asr",PRIMARY),"strict":("asr",THRESHOLDS[-1]),"loose":("asr",THRESHOLDS[0]),
       "transcript":("transcript",PRIMARY),"measured":("asr",PRIMARY)}


def verify_inputs(run,nli):
    from .infer import requests
    env=read(nli/"environment.json")
    assert env["outputs"]==digest(run/"outputs.json")
    for f,h in env["hashes"].items():
        assert digest(ROOT/f)==h
    old=checked(OLD/"run")
    fresh=checked(run)
    assert all((fresh[k]["output"],fresh[k]["eos"])==(r["output"],r["eos"]) for k,r in old.items())
    rows={}
    for r,(key,texts,done) in zip(read(nli/"scores.json"),requests(run),strict=True):
        assert key==(r["source"],r["id"],r["arm"]) and key not in rows
        assert texts==r["texts"] and done==r["complete"]
        assert decision(texts,r["entailment"],done)==(r["accepted"],r["reasons"])
        assert all(0<=p<=1 for p in r["entailment"])
        rows[key]=r
    assert len(rows)==120
    return fresh,rows


def transitions(versions,summary):
    # Count paired switches, rather than inferring individual changes from net totals.
    counts=Counter()
    for k,items in versions.items():
        for i in range(TRIALS):
            row=tape(k,items,i,"routine")
            pair=tuple(OUTCOMES[scalar(row,*POLICIES[p])[0]] for p in ("fixed","queue_wait"))
            counts[pair]+=1
    for i,policy in enumerate(("fixed","queue_wait")):
        for name in OUTCOMES:
            assert sum(n for pair,n in counts.items() if pair[i]==name)==summary[policy][name]
    return {a+" to "+b:n for (a,b),n in sorted(counts.items()) if a!=b}


def evaluate(run,nli,device):
    # The speech evidence and offline playback labels must be identical to the first study.
    ref=previous(PREVIOUS/"run","cpu")
    assert json.loads(json.dumps(ref))==read(PREVIOUS/"matched/results.json")
    candidates,rows=verify_inputs(run,nli)
    shadow=read(PREVIOUS/"run/shadow.json")["rows"]
    data={}
    for mode,(stream,threshold) in MODES.items():
        data[mode]={}
        for arm in ARMS:
            versions={}
            cases=[]
            for case,asr in zip(ref["cases"],shadow,strict=True):
                k=case["id"]
                assert k==asr["id"]
                topic,v=k.split("_")
                row=rows[stream,k,arm]
                passed,reasons=decision(row["texts"],row["entailment"],row["complete"],threshold)
                a,b=case["path_ms"]
                if mode=="measured":
                    # A common post-join verifier runs after the slower branch.
                    b=round(asr["asr_ms"]+candidates[k,stream,arm]["mt_ms"])
                    a+=round(row["ms"])
                    b+=round(row["ms"])
                versions.setdefault(topic,{})[int(v)]=(passed,case["delivered_slots_ok"],a,b)
                cases.append(dict(id=k,eligible=passed,blocked_by=reasons,min_score=min(row["entailment"]),
                                  delivered_slots_ok=case["delivered_slots_ok"],path_ms=[a,b]))
            summary,examples=compare(versions,device)
            totals=summary["by_profile"]["routine"]["all"]
            moves=transitions(versions,totals)
            data[mode][arm]=dict(threshold=threshold,cases=cases,changes=moves,summary=summary,examples=examples)
            print(mode,arm,moves,flush=True)
    controls=[dict(name=name,expected=expected,accepted=rows["control",name,"pair"]["accepted"])
              for name,expected,_,_ in CONTROLS]
    return dict(controls=controls,experiments=data)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--run",type=Path,default=ROOT/"run")
    ap.add_argument("--nli",type=Path,default=ROOT/"nli")
    ap.add_argument("--out",type=Path)
    args=ap.parse_args()
    result=evaluate(args.run,args.nli,"cuda" if args.out else "cpu")
    if args.out:
        import torch
        args.out.mkdir(parents=True,exist_ok=False)
        files=[ROOT/k for k in ["replay.py","guard.py","infer.py","fetch.py"]]
        files += [args.run/k for k in ["outputs.json","environment.json"]]
        files += [args.nli/k for k in ["scores.json","environment.json"]]
        files += [PREVIOUS/"matched/results.json",PREVIOUS/"replay.py",Path("regional/replay.py"),
                  OLD/"replay.py",OLD/"matched/results.json",OLD/"run/outputs.json"]
        hashes={p.resolve().relative_to(Path.cwd()).as_posix():digest(p) for p in files}
        save(args.out/"results.json",result)
        save(args.out/"environment.json",dict(device=torch.cuda.get_device_name(),cuda=torch.version.cuda,
                                             torch=torch.__version__,hashes=hashes))
    else:
        assert json.loads(json.dumps(result))==read(ROOT/"matched/results.json")
