"""Download public research weights, without credentials, only on explicit request."""
import hashlib
import json
from pathlib import Path
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

MODELS = {
    "mms-tts-ben": "0da99de6074c8829121cdabfbdba423af18e8e56",
    "mms-tts-eng": "c71de0fe7204c83f1c10820a7d696d0b450048ba",
    "nllb-200-distilled-600M": "f8d333a098d19b4fd9a8b18f94170487ad3f821d",
}
session = requests.Session()
session.mount("https://", HTTPAdapter(max_retries=Retry(total=3, backoff_factor=2, status_forcelist=[429,502,503,504])))


def fetch(name, rev):
    folder = Path("models", name)
    folder.mkdir(exist_ok=True, parents=True)
    api = f"https://huggingface.co/api/models/facebook/{name}/revision/{rev}?blobs=true"
    r = session.get(api, timeout=45)
    r.raise_for_status()
    files = r.json()["siblings"]
    for entry in sorted(files, key=lambda x: x["size"]):
        file = entry["rfilename"]
        if file in (".gitattributes", "README.md") or (name.startswith("mms") and file.endswith(".bin")):
            continue
        dest = folder / file
        part = dest.with_suffix(dest.suffix + ".part")
        if not dest.exists():
            print(name, file, entry["size"], flush=True)
            url = f"https://huggingface.co/facebook/{name}/resolve/{rev}/{file}"
            with session.get(url, stream=True, timeout=(40,150)) as r:
                r.raise_for_status()
                with part.open("wb") as f:
                    for chunk in r.iter_content(2**20):
                        f.write(chunk)
        target = dest if dest.exists() else part
        if target.stat().st_size != entry["size"]:
            raise ValueError(file + ": partial file")
        with target.open("rb") as f:
            h = hashlib.file_digest(f, "sha256").hexdigest()
        if "lfs" in entry and h != entry["lfs"]["sha256"]:
            raise ValueError(file + ": failed LFS hash")
        if target == part:
            part.replace(dest)
        print("verified", file, h[:12], flush=True)


if __name__ == "__main__":
    for model, revision in MODELS.items():
        fetch(model, revision)
