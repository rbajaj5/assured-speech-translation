"""Matched CUDA replay and independent scalar audit for the two-script factorial."""
import hashlib
import argparse
from pathlib import Path
import json
from analyze import read
from regional.replay import compare
from sentences.prepare import ROOT as PREVIOUS, save, digest
from sentences.replay import eligible, intent, evaluate as previous
from .protocol import ARMS, ROOT, schedule


def checked(folder):
    rows=read(folder/"outputs.json")
    hashes=read(folder/"environment.json")["code_hashes"]
    for p,h in hashes.items():
        assert digest(ROOT/p)==h
    index={}
    for row,(k,stream,arm,text,msg) in zip(rows,schedule(),strict=True):
        key=k,stream,arm
        assert (row["id"],row["source"],row["arm"])==key and key not in index
        assert text==row["input"] and hashlib.sha256(msg.encode()).hexdigest()==row["request_sha256"]
        assert row["mt_ms"]>0
        index[key]=row
    assert len(index)==104
    return index


def evaluate(folder,device):
    prior=previous(PREVIOUS/"run","cpu")
    assert json.loads(json.dumps(prior))==read(PREVIOUS/"matched/results.json")
    source=read(PREVIOUS/"run/source/results.json")
    shadow=read(PREVIOUS/"run/shadow.json")["rows"]
    direct=read(PREVIOUS/"run/direct/raw.json")
    translations=checked(folder)
    results={}
    for experiment,stream in (("asr","asr"),("transcript","transcript"),("measured","asr")):
        results[experiment]={}
        for arm in ARMS:
            versions={}
            tests=[]
            for r,s,t,case in zip(source,shadow,direct,prior["cases"],strict=True):
                key=r["id"]
                assert key==case["id"]==s["id"]==t["id"]
                mt=translations[key,stream,arm]
                sig=intent(mt["output"])
                passed=eligible([*case["signals"][:2],sig],t["eos"] and mt["eos"])
                # Preserve identical original branch times except in the timing sensitivity run.
                times=list(case["path_ms"])
                if experiment=="measured":
                    times[1]=round(s["asr_ms"]+mt["mt_ms"])
                versions.setdefault(r["topic"],{})[r["version"]]=(passed,case["delivered_slots_ok"],*times)
                tests.append(dict(id=key,mt_intent=sig,mt_match=sig==case["expected"],eligible=passed,path_ms=times))
            summary,examples=compare(versions,device)
            results[experiment][arm]=dict(cases=tests,summary=summary,examples=examples)
            print(experiment,arm,sum(c["mt_match"] for c in tests),sum(c["eligible"] for c in tests),
                  [[row[k] for k in ("stale","final_slot_match","no_play","later_revised")] for pol,row in
                   summary["by_profile"]["routine"]["all"].items() if pol in ("fixed","queue_wait")],flush=True)
    return results


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--run",type=Path,default=ROOT/"run")
    ap.add_argument("--out",type=Path)
    ap.add_argument("--device",choices=["cpu","cuda"],default="cpu")
    args=ap.parse_args()
    results=evaluate(args.run,args.device)
    if args.out:
        args.out.mkdir(parents=True,exist_ok=False)
        files=[ROOT/k for k in ("protocol.py","translate.py","replay.py","fetch.py")]
        files += [args.run/k for k in ("environment.json","outputs.json")]
        files += [Path("script_probe/spelling.py"),Path("script_probe/run/translations.json")]
        files += [PREVIOUS/"matched/results.json",PREVIOUS/"replay.py",Path("regional/replay.py"),Path("pilot.py")]
        env=dict(device=args.device,hashes={p.resolve().relative_to(Path.cwd()).as_posix():digest(p) for p in files})
        if args.device=="cuda":
            import torch
            env.update(gpu=torch.cuda.get_device_name(),torch=torch.__version__,cuda=torch.version.cuda)
        save(args.out/"environment.json",env)
        save(args.out/"results.json",results)
    else:
        assert json.loads(json.dumps(results))==read(ROOT/"matched/results.json")
