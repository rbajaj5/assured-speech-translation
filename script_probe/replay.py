"""Compare text representations at the original measured admission times."""
import argparse
from pathlib import Path
import json
from analyze import read
from regional.replay import compare
from sentences.prepare import ROOT as PREVIOUS, save, digest
from sentences.replay import eligible, intent, evaluate as previous
from .spelling import variants, plain, ARMS

ROOT=Path(__file__).resolve().parent

def evaluate(folder,device):
    prior=previous(PREVIOUS/"run","cpu")
    assert json.loads(json.dumps(prior))==read(PREVIOUS/"matched/results.json")
    source=read(PREVIOUS/"run/source/results.json")
    shadow=read(PREVIOUS/"run/shadow.json")["rows"]
    direct=read(PREVIOUS/"run/direct/raw.json")
    translations=read(folder/"translations.json")
    assert len(translations)==24
    results={}
    for stream in ("asr","transcript"):
        subset=[r for r in translations if r["source"]==stream]
        results[stream]={}
        for arm in ARMS:
            versions={}
            tests=[]
            for r,s,t,case,row in zip(source,shadow,direct,prior["cases"],subset,strict=True):
                assert r["id"]==row["id"]==case["id"]==s["id"]==t["id"]
                text=r["source"] if stream=="transcript" else s["asr"]
                forms=variants(text)
                assert row["unmarked_input"]==plain(forms["raw"])
                mt=row["arms"][arm]
                assert mt["input"]==forms[arm]
                assert (mt["status"]=="ambiguous")== (mt["input"] is None)
                sig=intent(mt.get("output",""))
                passed=eligible([*case["signals"][:2],sig],t["eos"] and mt.get("eos",False))
                versions.setdefault(r["topic"],{})[r["version"]]=(passed,case["delivered_slots_ok"],*case["path_ms"])
                tests.append(dict(id=case["id"],mt_intent=sig,mt_match=sig==case["expected"],eligible=passed))
            summary,examples=compare(versions,device)
            results[stream][arm]=dict(cases=tests,summary=summary,examples=examples)
            print(stream,arm,sum(c["mt_match"] for c in tests),sum(c["eligible"] for c in tests),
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
        files=[ROOT/k for k in ("spelling.py","translate.py","replay.py")]
        files += [args.run/k for k in ("environment.json","translations.json")]
        files += [PREVIOUS/"matched/results.json",PREVIOUS/"replay.py",Path("regional/replay.py"),Path("pilot.py")]
        env=dict(device=args.device,hashes={p.resolve().relative_to(Path.cwd()).as_posix():digest(p) for p in files})
        if args.device=="cuda":
            import torch
            env.update(gpu=torch.cuda.get_device_name(),torch=torch.__version__,cuda=torch.version.cuda)
        save(args.out/"environment.json",env)
        save(args.out/"results.json",results)
    else:
        assert json.loads(json.dumps(results))==read(ROOT/"matched/results.json")
