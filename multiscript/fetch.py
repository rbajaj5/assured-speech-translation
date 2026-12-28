"""Fetch only the pinned tokenizer, config and safetensors, never remote code."""
from pathlib import Path
from hashlib import sha256, sha1, file_digest
import argparse
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

MODEL="Qwen/Qwen3-4B-Instruct-2507"
REV="cdbee75f17c01a7cc42f958dc650907174af0554"
LOCAL=Path("models/Qwen3-4B-Instruct-2507")

def fetch(folder):
    folder.mkdir(parents=True,exist_ok=True)
    url="https://huggingface.co"
    session=requests.Session()
    session.mount("https://",HTTPAdapter(max_retries=Retry(total=3,backoff_factor=.6,status_forcelist=[429,502,503,504])))
    r=session.get(f"{url}/api/models/{MODEL}/revision/{REV}?blobs=true",timeout=25)
    r.raise_for_status()
    data=r.json()
    assert data["sha"]==REV
    for row in sorted(data["siblings"],key=lambda x:x["size"]):
        name=row["rfilename"]
        if "/" in name or "\\" in name or not name.endswith((".json",".safetensors",".txt")):
            continue
        target=folder/name
        temp=target.with_suffix(target.suffix+".part")
        size=row["size"]
        if target.exists():
            temp=target
        else:
            offset=temp.stat().st_size if temp.exists() else 0
            if offset<size:
                headers={"Range":f"bytes={offset}-"} if offset else {}
                with session.get(f"{url}/{MODEL}/resolve/{REV}/{name}",headers=headers,stream=True,timeout=100) as resp:
                    if resp.status_code not in (200,206):
                        raise RuntimeError((name,resp.status_code))
                    if offset and resp.status_code!=206:
                        raise ValueError("Server did not honor resume range")
                    with temp.open("ab" if offset else "wb") as f:
                        for chunk in resp.iter_content(2**22):
                            f.write(chunk)
                            if f.tell()//(2**29)!=(f.tell()-len(chunk))//(2**29):
                                print(name, f.tell()//(2**20),"MiB",flush=True)
        assert temp.stat().st_size==size
        if "lfs" in row:
            with temp.open("rb") as f:
                assert file_digest(f,"sha256").hexdigest()==row["lfs"]["sha256"]
        else:
            assert sha1(f"blob {size}\0".encode()+temp.read_bytes()).hexdigest()==row["blobId"]
        if temp!=target:
            temp.rename(target)
        print(name, "verified",flush=True)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--folder",type=Path,default=LOCAL)
    fetch(ap.parse_args().folder)
