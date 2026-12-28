"""Fetch only the pinned SeamlessM4T-v2 safetensors and inference metadata."""
from fetch_models import Path, session, hashlib

REV = '5f8cc790b19fc3f67a61c105133b20b34e3dcb76'
REPO = 'facebook/seamless-m4t-v2-large'
FOLDER = Path('models/seamless')


def main():
    FOLDER.mkdir(parents=True,exist_ok=True)
    r = session.get(f'https://huggingface.co/api/models/{REPO}/revision/{REV}?blobs=true',timeout=60)
    r.raise_for_status()
    for e in sorted(r.json()['siblings'],key=lambda x:x['size']):
        f=e['rfilename']
        if '/' in f or not f.endswith(('.safetensors','.model','.json')):
            continue
        path = FOLDER/f
        tmp=path if path.exists() else path.with_suffix(path.suffix+'.part')
        if tmp != path and (not tmp.exists() or tmp.stat().st_size != e['size']):
            print(f,e['size'],flush=True)
            with session.get(f'https://huggingface.co/{REPO}/resolve/{REV}/{f}',stream=True,timeout=(40,180)) as resp:
                resp.raise_for_status()
                with tmp.open('wb') as out:
                    for chunk in resp.iter_content(2**20):
                        out.write(chunk)
        with tmp.open('rb') as fp:
            h=hashlib.file_digest(fp,'sha256').hexdigest()
        if tmp.stat().st_size != e['size'] or ('lfs' in e and h!=e['lfs']['sha256']):
            raise ValueError(f)
        if tmp!=path:
            tmp.replace(path)
        print('verified',f,h[:12],flush=True)


if __name__=='__main__':
    main()
