"""Closed-vocabulary sentence consistency check plus the existing CUDA event replay."""
import argparse
import re
import json
from analyze import read, wav_hash
from regional.replay import compare
from .prepare import ROOT, digest, save
from pathlib import Path

# Offline scoring keys. The release check never sees them.
EXPECTED = {
    "cook":("sugar","duration"), "fry":("garlic","soy"), "mix":("icing","honey"),
    "alarm":("seven","five"), "weather":("forecast","coat"), "query":("which","when")
}

def intent(text):
    # Post-hoc recognizer for these English renderings only. Unknowns abstain.
    t = " ".join(re.findall("[a-z0-9']+", text.lower()))
    t = t.replace("fifteen to twenty minutes","15 to 20 minutes")
    w=set(t.split())
    if w & {"don't","not","never","no","cancel","instead","without"}:
        return None
    hits=[]
    def add(k,cond):
        if cond: hits.append(k)
    add("sugar",{"cook","sugar"}<=w)
    add("duration","cook" in w and ("15 to 20 minutes" in t or "15 20 minutes" in t))
    add("garlic",{"fry","garlic"}<=w)
    add("soy",{"fry","soy","sauce"}<=w)
    add("icing",{"icing","sugar"}<=w and w & {"add","mix"})
    add("honey",{"honey","milk"}<=w and w & {"mix","add"} and w & {"2","two"}
        and w & {"spoons","spoonfuls"} and not w & {"tablespoons","teaspoons"})
    add("seven",{"alarm","set"}<=w and w & {"7","seven"} and w & {"am","morning"})
    add("five",{"alarm","hours","wake"}<=w and w & {"5","five"})
    add("forecast",{"weather","tell"}<=w and w & {"today","today's"})
    add("coat",{"raincoat","need","today"}<=w and t.startswith(("do i","will i")))
    add("which",{"set","i"}<=w and w & {"what","which"} and w & {"alarm","alarms"} and "tomorrow" not in w)
    add("when",{"alarm","tomorrow","morning"}<=w and ("what time" in t or "when" in w))
    return hits[0] if len(hits)==1 else None

def eligible(keys,done):
    return done and bool(keys) and None not in keys and len(set(keys))==1

def evaluate(folder,device):
    ref=read(folder/"source/results.json")
    direct=read(folder/"direct/raw.json")
    obs=read(folder/"direct/observer.json")["rows"]
    shadow=read(folder/"shadow.json")["rows"]
    src,dst=[read(folder/f/"audio_sha256.json") for f in ("source","direct")]
    assert len(ref)==2*len(EXPECTED)
    cases=[]
    arms={"readback":{}, "crosscheck":{}}
    for r,t,o,s in zip(ref,direct,obs,shadow,strict=True):
        k,v=r["topic"],r["version"]
        key=f"{k}_{v}"
        assert key==r["id"]==t["id"]==o["id"]==s["id"]
        f,g=f"inputs/{key}.wav",f"candidates/{key}.wav"
        assert wav_hash(folder/"source"/f)==src[f]==t["input_sha256"]==s["source_sha256"]
        assert wav_hash(folder/"direct"/g)==dst[g]
        texts=[t["target"],o["heard"],s["translation"]]
        keys=list(map(intent,texts))
        gates=dict(readback=eligible(keys[:2],t["eos"]),crosscheck=eligible(keys,t["eos"] and s["eos"]))
        # Score only the direct audible candidate (approximated by readback) and its text.
        good=keys[:2]==[EXPECTED[k][v]]*2
        path_ms=[round(t["direct_ms"]+o["ms"]),round(s["asr_ms"]+s["mt_ms"])]
        for arm in arms:
            versions=arms[arm].setdefault(k,{})
            assert v not in versions
            versions[v]=(gates[arm],good,*path_ms)
        cases.append(dict(id=key,texts=texts,signals=keys,passes=gates,expected=EXPECTED[k][v],
                          delivered_slots_ok=good,path_ms=path_ms))
    results=dict(cases=cases)
    assert all(intent(r["gloss"])==EXPECTED[r["topic"]][r["version"]] for r in ref)
    for arm,versions in arms.items():
        assert set(versions)==set(EXPECTED)
        summary,examples=compare(versions,device)
        results[arm]=dict(summary=summary,examples=examples)
    return results

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--device",choices=("cpu","cuda"),default="cpu")
    ap.add_argument("--run",type=Path,default=ROOT/"run")
    ap.add_argument("--out",type=Path)
    arg=ap.parse_args()
    res=evaluate(arg.run,arg.device)
    if arg.out:
        arg.out.mkdir(parents=True,exist_ok=False)
        env=dict(device=arg.device,hashes={k:digest(Path(k)) for k in (
                "sentences/replay.py","sentences/prepare.py","sentences/shadow.py","direct.py",
                "pilot.py","paired.py","regional/agents.py","regional/replay.py","civilian_drill/speech.py")})
        if arg.device=="cuda":
            import torch
            env.update(torch=torch.__version__,gpu=torch.cuda.get_device_name(),cuda=torch.version.cuda)
        save(arg.out/"results.json",res)
        save(arg.out/"environment.json",env)
    else:
        assert json.loads(json.dumps(res))==read(ROOT/"matched/results.json")
    for gate in ("readback","crosscheck"):
        print(gate,[c["id"] for c in res["cases"] if c["passes"][gate]])
        for profile,topics in res[gate]["summary"]["by_profile"].items():
            print(profile,[[r[k] for k in ("stale","final_slot_match","no_play","later_revised")]
                  for name,r in topics["all"].items() if name in ("fixed","queue_wait")])
