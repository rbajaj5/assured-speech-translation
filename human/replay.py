"""Replay the recorded speech checks, preserving the synthetic study's timing model."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from analyze import read, wav_hash
from regional.replay import compare

ROOT = Path(__file__).resolve().parent
SLOTS = {"january 26":"jan26", "february 14":"feb14", "london":"london", "dubai":"dubai"}


def parse(text, strict):
    # Closed vocabulary, not a general translation-quality estimator.
    s = " ".join(re.findall("[a-z0-9']+",text.lower()))
    s = re.sub(r"\b(26|14)th\b",r"\1",s)
    if strict:
        if s in ("the city of london", "the city of dubai"):
            s = s[12:]
        return SLOTS.get(s)
    if set(s.split()) & {"no","not","never","isn't","without"}:
        return None
    matches = [v for phrase,v in SLOTS.items() if f" {phrase} " in f" {s} "]
    return matches[0] if len(matches)==1 else None


def agree(pair, strict):
    signals = [parse(row[key],strict) for row in pair for key in ("target","heard")]
    return (len(pair)==2 and all(row["eos"] for row in pair)
            and None not in signals and len(set(signals))==1)


def evidence(folder):
    refs = read(folder/"source/results.json")
    targets = read(folder/"direct/raw.json")
    obs = read(folder/"direct/observer.json")["rows"]
    x,y = [read(folder/n/"audio_sha256.json") for n in ("source","direct")]
    assert len(refs)==len(targets)==len(obs)==10
    cases, pairs = [], {}
    for ref,t,o in zip(refs,targets,obs,strict=True):
        key = ref["id"]
        assert key==t["id"]==o["id"]==f"{ref['topic']}_{ref['version']}_{ref['agent']}"
        f,g = f"inputs/{key}.wav",f"candidates/{key}.wav"
        assert wav_hash(folder/"source"/f)==x[f]==t["input_sha256"]
        assert wav_hash(folder/"direct"/g)==y[g]
        assert ref["origin"]["region"]=={"A":"Bangladesh","B":"West Bengal"}[ref["agent"]]
        case = dict(id=key,target=t["target"],heard=o["heard"],eos=t["eos"],
                    expected=ref["expected"],translate_ms=t["direct_ms"],readback_ms=o["ms"])
        cases.append(case)
        if ref["replay"]:
            assert parse(ref["reference"],True)==ref["expected"]
            pairs.setdefault((ref["topic"],ref["version"]),[]).append(case)
        else:
            assert ref["topic"]=="water"
    assert set(pairs)=={(k,v) for k in ("date","city") for v in (0,1)}
    return cases,pairs


def evaluate(folder,device):
    cases,pairs = evidence(folder)
    result = dict(cases=cases)
    for gate in ["slot","strict"]:
        versions = {}
        for (k,v),pair in pairs.items():
            assert len(pair)==2 and pair[0]["id"].endswith("_A") and pair[1]["id"].endswith("_B")
            passed = agree(pair,gate=="strict")
            # Gold labels are used only for scoring. Same endpoint in both conditions.
            correct = all(parse(r[name],False)==r["expected"] for r in pair for name in ("target","heard"))
            versions.setdefault(k,{})[v] = (passed,correct,
                *[round(r["translate_ms"]+r["readback_ms"]) for r in pair])
            for r in pair:
                r[gate+"_pass"] = passed
        summary,examples = compare(versions,device)
        result[gate] = dict(summary=summary,examples=examples)
    return result


if __name__=="__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--device",choices=("cuda","cpu"),default="cpu")
    ap.add_argument("--run",type=Path,default=ROOT/"recordings")
    ap.add_argument("--out",type=Path)
    args = ap.parse_args()
    result = evaluate(args.run,args.device)
    if args.out:
        args.out.mkdir(parents=True,exist_ok=False)
        env = dict(device=args.device, scripts={k:hashlib.sha256(Path(k).read_bytes()).hexdigest()
                   for k in ["regional/replay.py","human/replay.py","human/prepare.py",
                             "direct.py","pilot.py","regional/agents.py","civilian_drill/speech.py"]})
        if args.device=="cuda":
            import torch
            env.update(gpu=torch.cuda.get_device_name(),torch=torch.__version__,cuda=torch.version.cuda)
        for k,v in [("results",result),("environment",env)]:
            (args.out/f"{k}.json").write_bytes((json.dumps(v,indent=2)+"\n").encode())
    else:
        assert json.loads(json.dumps(result))==read(ROOT/"matched/results.json")
        print("Matched retained results.")
    for name in ("slot","strict"):
        for scenario,groups in result[name]["summary"]["by_profile"].items():
            print(name,scenario,[(k,row["stale"],row["final_slot_match"],row["no_play"])
                  for k,row in groups["all"].items() if k in ("fixed","queue_wait")])
