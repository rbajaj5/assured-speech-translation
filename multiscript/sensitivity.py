"""Post-hoc, one-phrase sensitivity. Keep the primary gate and timing fixed."""
import argparse
import json
import re
from pathlib import Path
from .protocol import ARMS, ROOT
from .replay import checked, read, save, digest, PREVIOUS, eligible, intent, compare


def relaxed(text):
    # Explicitly chosen AFTER seeing this example, not a validation or a trained metric.
    if re.fullmatch(r"what about today's weather[?.]?",text.strip().lower()):
        return "forecast"
    return intent(text)


def check(device):
    rows=checked(ROOT/"run")
    prior=read(PREVIOUS/"matched/results.json")["cases"]
    direct=read(PREVIOUS/"run/direct/raw.json")
    primary=read(ROOT/"matched/results.json")["asr"]
    changed=[]
    scores={}
    for arm in ARMS:
        versions={}
        for case,record,base in zip(prior,direct,primary[arm]["cases"],strict=True):
            k=case["id"]
            assert k==record["id"]==base["id"]
            text=rows[k,"asr",arm]
            passed=eligible([*case["signals"][:2],relaxed(text["output"])],record["eos"] and text["eos"])
            if passed!=base["eligible"]:
                changed.append((arm,k,passed))
            topic,v=k.split("_")
            versions.setdefault(topic,{})[int(v)]=(passed,case["delivered_slots_ok"],*case["path_ms"])
        scores[arm]=compare(versions,device)[0]["by_profile"]["routine"]["all"]
    print(changed)
    return dict(changed=changed,scores=scores)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--save-cuda",action="store_true")
    save_cuda=ap.parse_args().save_cuda
    path=ROOT/"sensitivity.json"
    if save_cuda:
        import torch
        assert not path.exists()
        data=check("cuda")
        save(path,dict(result=data,device=torch.cuda.get_device_name(),
                       code=digest(Path(__file__)),primary=digest(ROOT/"matched/results.json")))
    else:
        saved=read(path)
        assert digest(Path(__file__))==saved["code"] and digest(ROOT/"matched/results.json")==saved["primary"]
        assert json.loads(json.dumps(check("cpu")))==saved["result"]
