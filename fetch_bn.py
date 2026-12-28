"""Optional Bengali-specific ASR for the second arm; only data files are fetched."""
from fetch_models import session, Path, hashlib

NAME = "Noobbbbb/whisper-small-bn-v2"
REV = "a074e215e3a2f90242057064da0e0355bc763e28"
FOLDER = Path("models/whisper-small-bn-v2")


if __name__ == "__main__":
    FOLDER.mkdir(exist_ok=True,parents=True)
    r = session.get(f"https://huggingface.co/api/models/{NAME}/revision/{REV}?blobs=true",timeout=40)
    r.raise_for_status()
    for entry in sorted(r.json()["siblings"],key=lambda e:e["size"]):
        file = entry["rfilename"]
        if "/" in file or not file.endswith((".json",".safetensors")):
            continue
        target = FOLDER / file
        if not target.exists():
            tmp = target.with_suffix(".part")
            with session.get(f"https://huggingface.co/{NAME}/resolve/{REV}/{file}",stream=True,timeout=100) as resp:
                resp.raise_for_status()
                with tmp.open("wb") as out:
                    for chunk in resp.iter_content(2**20):
                        out.write(chunk)
        else:
            tmp = target
        with tmp.open("rb") as f:
            h = hashlib.file_digest(f,"sha256").hexdigest()
        if tmp.stat().st_size!=entry["size"] or ("lfs" in entry and h!=entry["lfs"]["sha256"]):
            raise ValueError(file)
        if tmp != target:
            tmp.replace(target)
        print("verified",file,h[:12],flush=True)
