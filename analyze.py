"""Recompute pilot summaries, post-hoc stress tests and the blinded listening worksheet."""
import argparse
import csv
import hashlib
import json
import random
import shutil
import statistics as st
import wave
from collections import Counter
from pathlib import Path
from monitor import decide, normal, tags, PARAMS

ARMS = ("pilot02","specialist","direct")
ALL = ("asr","target","heard")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def write_csv(path,rows):
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def wav_hash(path):
    with wave.open(str(path),"rb") as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(16000,1,2)
        assert f.getnframes()>0 and any(f.readframes(f.getnframes()))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stats(rows,arm):
    def med(field):
        return round(st.median(r[field] for r in rows),2)
    out=dict(n=len(rows),target_slots=sum(r["target_match"] for r in rows),
             readback_slots=sum(r["heard_match"] for r in rows),
             median_chrf_target=med("mt_chrf"),median_chrf_readback=med("heard_chrf"),
             median_chrf_source=med("asr_chrf"),median_chrf_roundtrip=med("back_chrf"),
             median_asr_logp=med("asr_logp"),peak_alloc_mib=max(r["peak_allocated_mib"] for r in rows),
             peak_reserved_mib=max(r["peak_reserved_mib"] for r in rows))
    if arm=="direct":
        out.update(median_ms=med("direct_ms"),median_shadow_ms=med("shadow_ms"),
                   peak_shadow_mib=max(r["shadow_peak_mib"] for r in rows))
    else:
        out.update(median_ms=med("cascade_ms"),median_checked_ms=med("checked_ms"),
                   median_mt_logp=med("mt_logp"),median_asr_ms=med("asr_ms"),median_mt_ms=med("mt_ms"),
                   median_tts_ms=med("tts_ms"))
    if arm=="specialist":
        out.update(script_only_slots=sum(r["script_mt_match"] for r in rows),
                   median_script_chrf=med("script_mt_chrf"))
    out["base_proxy_alerts"]=sum(proxy(r) for r in rows)
    out["policies"]={}
    for policy,predicate in POLICIES.items():
        passed=[r for r in rows if predicate(r)]
        bad=sum(proxy(r) for r in passed)
        out["policies"][policy]=dict(passed=len(passed),flagged_passes=bad,
              proxy_risk=round(bad/len(passed),3) if passed else None,
              proxy_clear_held=sum(not proxy(r) for r in rows if not predicate(r)),
              review_ids=[r["id"][:2] for r in passed])
    return out


def proxy(r):
    # Deliberately report intersection of two cheap checks, not human accuracy.
    return not r["target_match"] or not r["heard_match"] or r["conflict"]


def stricter(r):
    """Post-hoc: defer known action anchors, malformed text and station exchanges.
    This is intentionally narrow and overfit. No reference or case label used."""
    fields=[normal(r[k]) for k in ("asr","target","heard")]
    if r["flags"] or any(set(tags(v)) & {"open","stop","send","door","robot","neg"} for v in fields):
        return False
    if any("\ufffd" in r[k] for k in ("asr","target","heard","back")):
        return False
    if any("station" in tags(v) for v in fields):
        return False  # question vs statement not independently resolved
    return True


POLICIES={"all":lambda r:True,
          "rtt_score_only":lambda r:r["back_chrf"]>=PARAMS["roundtrip_min_chrf"],
          "no_roundtrip":lambda r:not(set(r["flags"])-{"roundtrip"}),
          "original":lambda r:not r["flags"],
          "posthoc":stricter}


def analyze(root,dest):
    if dest.exists():
        raise FileExistsError(dest)
    runs={arm:read(root/arm/"results.json") for arm in ARMS}
    ids=[r["id"] for r in runs["pilot02"]]
    assert len(ids)==len(set(ids))==18
    expected=read(root/"pilot02"/"audio_sha256.json")
    inputs=root/"pilot02"/"inputs"
    for arm,rows in runs.items():
        assert [r["id"] for r in rows]==ids
        assert Counter(r["src"] for r in rows)=={"en":9,"bn":9}
        hashes=read(root/arm/"audio_sha256.json")
        for item,h in hashes.items():
            assert wav_hash(root/arm/item)==h
        for r in rows:
            key=r["id"]+".wav"
            assert hashes["candidates/"+key]
            assert expected["inputs/"+key]==(r["input_sha256"] if arm=="direct" else hashes["inputs/"+key])
            assert not r["unsupported"]
            assert (r["decision"]=="ABSTAIN")==bool(r["flags"])
            flags=decide({**r,"mt_logp":float("inf") if arm=="direct" else r["mt_logp"]})
            assert flags==r["flags"]
            for field in ALL:
                assert tags(r[field])==r[field+"_slots"]
                assert (tags(r[field])==r["slots"])==r[field+"_match"]
    result={arm:{lang:stats([r for r in rows if r["src"]==lang or lang=="both"],arm)
                 for lang in ("bn","en","both")} for arm,rows in runs.items()}
    dest.mkdir(parents=True)
    (dest/"summary.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    flat=[]
    for arm,rows in runs.items():
        for r in rows:
            v={k:r[k] for k in ("id","source","asr","reference","target","heard","back","decision",
                "mt_chrf","heard_chrf","back_chrf","asr_logp","mt_logp","target_match","heard_match",
                "peak_allocated_mib")}
            flat.append({"arm":arm,**v,"reason_codes":"; ".join(r["flags"]),
                         "proxy_alert":proxy(r),"posthoc_pass":stricter(r),
                         "generation_ms":r.get("cascade_ms",r.get("direct_ms"))})
    write_csv(dest/"cases.csv",flat)
    deck=[(a,r) for a,rows in runs.items() for r in rows]
    random.Random(401).shuffle(deck)
    folder=dest/"listening"
    folder.mkdir()
    labels,lookup=[],[]
    for j,(arm,r) in enumerate(deck,1):
        code=f"Q{j:02}"
        key=r["id"]+".wav"
        shutil.copyfile(inputs/key,folder/(code+"_in.wav"))
        shutil.copyfile(root/arm/"candidates"/key,folder/(code+"_out.wav"))
        lookup.append(dict(code=code,arm=arm,id=r["id"],output_hash=wav_hash(folder/(code+"_out.wav"))))
        labels.append(dict(code=code,direction=r["src"]+"-"+r["tgt"],input_intelligible="",source_heard="",
                           target_heard="",same_speech_act="",negation="",quantity_unit="",entity_action="",
                           conflict_preserved="",critical_error="",would_release="",notes=""))
    write_csv(folder/"ratings.csv",labels)
    write_csv(dest/"key_keep_blind.csv",lookup)
    for arm,data in result.items():
        for lang,s in data.items():
            print(arm,lang,[s[k] for k in ("target_slots","readback_slots","median_chrf_target",
                       "median_chrf_readback","median_ms","peak_alloc_mib")],
                {k:(v["passed"],v["flagged_passes"])for k,v in s["policies"].items()})


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",type=Path,default=Path("runs"))
    ap.add_argument("--out",type=Path,default=Path("analysis"))
    args=ap.parse_args()
    analyze(args.root,args.out)
