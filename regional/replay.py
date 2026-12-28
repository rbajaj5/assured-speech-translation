"""Single-playback civilian simulation with matched timing tapes; pure-Python audit + CUDA replay."""
import argparse
import csv
import hashlib
import json
import random
import re
import statistics
from collections import Counter
from pathlib import Path

from analyze import read, wav_hash

SEED = 281226
TRIALS = 1024
DELTA = 1200
NEVER = 10**7
SCENARIOS = {
    # p(revision), p(drop notice), p(drop corrected payload), deadline ms
    "unchanged": (0,0,0,9500),
    "routine": (.5,.05,.05,9500),
    "lost_notice": (.5,1,.05,9500),
    "lost_payload": (.5,.05,1,9500),
    "short_window": (.5,.05,.05,4500),
}
POLICIES = {"first_ready":(0,False), "fixed":(DELTA,False),
            "queue_now":(0,True), "queue_wait":(DELTA,True)}
OUTCOMES = ("no_play", "stale", "later_revised", "current_slot_miss", "final_slot_match")
WORDS = {"litres":"liter","litre":"liter","liters":"liter","bottles":"bottle",
         "blankets":"blanket","fifteen":"15","fifty":"50"}
ANCHORS = {"water","blanket","liter","bottle"}
VALUES = {"hot","cold","today","tomorrow","morning","afternoon"}
NEG = {"no","not","never","none","without","isn't","aren't"}
GOLD = {"volume":{"liter","water"}, "bottles":{"bottle","water"}, "blankets":{"blanket"},
        "distribution":{"water"}, "temperature":{"water"}, "delivery":{"water"}}


def slots(text):
    words = {WORDS.get(t,t) for t in re.findall("[a-z0-9']+",text.lower())}
    return (words & (ANCHORS | VALUES | NEG)) | {t for t in words if t.isdigit()}


def verify(candidates):
    # No reference, case ID, intended value or locale in this function.
    signals = [slots(x[k]) for x in candidates for k in ("target","heard")]
    a = signals[0]
    vals = {x for x in a if x in VALUES or x.isdigit()}
    return (len(candidates)==2 and all(x["eos"] for x in candidates)
            and bool(a & {"water","blanket"}) and len(vals)==1
            and not bool(a & NEG) and all(s==a for s in signals))


def load_evidence(folder):
    refs = read(folder/"source/results.json")
    direct = read(folder/"direct/raw.json")
    obs = read(folder/"direct/observer.json")["rows"]
    inputs, outputs = [read(folder/k/"audio_sha256.json") for k in ("source","direct")]
    assert len(refs)==len(direct)==len(obs)==24
    groups, cases = {}, []
    for r,t,o in zip(refs,direct,obs,strict=True):
        key = r["id"]
        assert key==t["id"]==o["id"]==f"{r['topic']}_{r['version']}_{r['agent']}"
        f,g = f"inputs/{key}.wav",f"candidates/{key}.wav"
        assert wav_hash(folder/"source"/f)==inputs[f]==t["input_sha256"]
        assert wav_hash(folder/"direct"/g)==outputs[g]
        intended = GOLD[r["topic"]] | {r["expected"]}
        assert intended==slots(r["reference"])
        row = dict(id=key,topic=r["topic"],version=r["version"],agent=r["agent"],
                   script=r["source"],reference=r["reference"],text=r["text"],
                   target=t["target"],heard=o["heard"],eos=t["eos"],
                   text_ok=slots(r["text"])==intended,target_ok=slots(t["target"])==intended,
                   heard_ok=slots(o["heard"])==intended,speech_ms=t["direct_ms"],
                   read_ms=o["ms"],text_ms=r["text_ms"])
        cases.append(row)
        group = groups.setdefault((r["topic"],r["version"]),{})
        assert r["agent"] not in group
        group[r["agent"]] = row
    assert len(groups)==12
    by_topic = {}
    for (topic,v),g in groups.items():
        pair = [g["A"],g["B"]]
        # At most one clip is played, A as a fixed tie-break, both agents must agree.
        accept = verify(pair)
        for r in pair:
            r["pair_pass"] = accept
        ok = all(r["target_ok"] and r["heard_ok"] for r in pair)
        by_topic.setdefault(topic,{})[v] = (accept,ok,
            *[round(r["speech_ms"]+r["read_ms"]) for r in pair])
    for v in (0,1):
        assert inputs[f"inputs/blankets_{v}_A.wav"]==inputs[f"inputs/blankets_{v}_B.wav"]
    return by_topic,cases


def tape(topic, versions, index, scene):
    # Each scenario reuses identical uniform draws. Per-topic deterministic, not hardware random.
    seed = f"{SEED}|{topic}|{index}"
    rng = random.Random(seed)
    prob,miss_header,miss_payload,budget = SCENARIOS[scene]
    revised = rng.random()<prob
    issue_time = rng.randint(500,6500)
    published = issue_time if revised else NEVER
    missing = rng.random()<miss_header
    latency = rng.randint(50,900)
    notice = NEVER if missing or not revised else published + latency
    lost = rng.random()<miss_payload
    first = index%2
    def arrival(v):
        allow,ok,a,b = versions[v]
        return max(a+rng.randint(0,2400), b+rng.randint(0,2400)),allow,ok
    a,pass0,ok0 = arrival(first)
    b,pass1,ok1 = arrival(1-first)
    return (a, published+b if revised and not lost else NEVER,
            min(notice,NEVER), published, budget, int(pass0), int(pass1), int(ok0), int(ok1))


def scalar(row,wait,aware):
    """Independent event-level oracle. Only the scorer accesses issue time and gold."""
    a,b,notice,pub,limit,ok0,ok1,score0,score1 = row
    ready = sorted([(a,0,ok0),(b,1,ok1)],key=lambda t:(t[0],-t[1]))
    for at,version,eligible in ready:
        play = at+wait
        if play>limit or not eligible:
            continue
        if aware and version==0 and min(notice,b)<=play:
            continue
        if version==0 and pub<=play:
            return 1,play
        if version==0 and pub<NEVER:
            return 2,play
        return (4 if (score1 if version else score0) else 3),play
    return 0,-1


def replay(rows,device):
    if device=="cpu":
        return {k:[scalar(r,*policy) for r in rows] for k,policy in POLICIES.items()}
    import torch
    from civilian_drill.speech import gpu
    info = gpu()
    arr = torch.tensor(rows,dtype=torch.int64,device="cuda")
    a,b,notice,pub,limit,ok0,ok1,score0,score1 = arr.T
    result = {}
    for k,(wait,aware) in POLICIES.items():
        x = torch.where(ok0.bool(),a+wait,NEVER)
        y = torch.where(ok1.bool(),b+wait,NEVER)
        if aware:
            x = torch.where(torch.minimum(notice,b)<=x,NEVER,x)
        first = x<y
        when = torch.minimum(x,y)
        match = torch.where(first,score0,score1)
        outcome = torch.where(when>limit,0,torch.where(first & (pub<=when),1,
                  torch.where(first & (pub<NEVER),2,3+match)))
        result[k] = list(map(tuple,torch.stack([outcome,torch.where(when>limit,-1,when)],1).cpu().tolist()))
        assert result[k]==[scalar(r,wait,aware) for r in rows],k
    print("CUDA replay verified against scalar simulation",info,len(rows)*len(POLICIES))
    return result


def summarize(outputs):
    c = Counter(v for v,t in outputs)
    times = [t for v,t in outputs if v!=0]
    return dict(n=len(outputs),**{k:c[i] for i,k in enumerate(OUTCOMES)},
                played=len(times),median_play_ms=statistics.median(times) if times else None)


def compare(versions,device):
    """Use identical profiles, tapes and playback rules for either speech collection."""
    scenes = list(SCENARIOS)
    topics = list(versions)
    trace = [(s,k,i) for s in scenes for k in topics for i in range(TRIALS)]
    rows = [tape(k,versions[k],i,s) for s,k,i in trace]
    outputs = replay(rows,device)
    summaries = {}
    for s in scenes:
        parts = {}
        summaries[s] = parts
        for topic in ["all"]+topics:
            idx = [j for j,(ss,k,_) in enumerate(trace) if ss==s and topic in (k,"all")]
            parts[topic] = {a:summarize([v[i] for i in idx]) for a,v in outputs.items()}
    examples = []
    for j,(s,k,i) in enumerate(trace):
        if s in ("routine","lost_payload") and outputs["fixed"][j][0]==1:
            new = outputs["queue_wait"][j][0]
            kind = (s,k,OUTCOMES[new])
            if any(e["kind"]==kind for e in examples):
                continue
            examples.append(dict(kind=kind,index=i,initial=i%2,inputs=rows[j],
                outcomes={a:(OUTCOMES[v[j][0]],v[j][1]) for a,v in outputs.items()}))
    summary = dict(seed=SEED,draws=TRIALS,wait_ms=DELTA,never=NEVER,profiles=SCENARIOS,
                   policies=POLICIES,sha256_tapes=hashlib.sha256(json.dumps(rows).encode()).hexdigest(),
                   by_profile=summaries)
    return summary,examples


def evaluate(folder,device):
    versions,cases = load_evidence(folder)
    summary,examples = compare(versions,device)
    methods = {}
    for agent in ["A","B"]:
        chosen = [r for r in cases if r["agent"]==agent]
        methods[agent]={}
        for name,sub in [("all",chosen),("wording",[r for r in chosen if r["topic"]!="blankets"])]:
            methods[agent][name] = dict(n=len(sub),
                 **{k:sum(r[k] for r in sub) for k in ("text_ok","target_ok","heard_ok","pair_pass")},
                 **{k:round(statistics.median(r[k] for r in sub),2) for k in ("speech_ms","read_ms","text_ms")})
    summary["methods"] = methods
    return summary,cases,examples


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run",type=Path,default=Path("regional/run"))
    parser.add_argument("--out",type=Path,default=Path("regional/analysis"))
    parser.add_argument("--device",choices=["cpu","cuda"],default="cpu")
    args = parser.parse_args()
    summary,cases,examples=evaluate(args.run,args.device)
    args.out.mkdir(parents=True,exist_ok=False)
    for filename,data in [("summary",summary),("examples",examples)]:
        (args.out/(filename+".json")).write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
    with (args.out/"cases.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(cases[0]))
        w.writeheader()
        w.writerows(cases)
    print(summary["methods"])
    for scene,res in summary["by_profile"].items():
        print(scene,{a:[r[k] for k in OUTCOMES] for a,r in res["all"].items()})
