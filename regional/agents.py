"""Two matched Bengali wording agents and an English readback observer. Local CUDA only."""
import argparse
from pathlib import Path

import pilot as p
from analyze import read, wav_hash
from civilian_drill.speech import gpu

ROOT = Path(__file__).resolve().parent
WORDS = {"A":"পানি", "B":"জল"}
# Each row is two possible revisions of one announcement. Labels are offline only.
CASES = {
    "volume": [
        ("পনেরো লিটার {w} আছে।", "There are fifteen liters of water.", "15"),
        ("পঞ্চাশ লিটার {w} আছে।", "There are fifty liters of water.", "50")],
    "distribution": [
        ("আজ {w} দেওয়া হবে।", "Water will be distributed today.", "today"),
        ("আগামীকাল {w} দেওয়া হবে।", "Water will be distributed tomorrow.", "tomorrow")],
    "temperature": [
        ("এই {w} ঠান্ডা।", "This water is cold.", "cold"),
        ("এই {w} গরম।", "This water is hot.", "hot")],
    "bottles": [
        ("এখানে পনেরোটি {w}র বোতল আছে।", "There are fifteen bottles of water here.", "15"),
        ("এখানে পঞ্চাশটি {w}র বোতল আছে।", "There are fifty bottles of water here.", "50")],
    "delivery": [
        ("সকালে {w} আসবে।", "The water will arrive in the morning.", "morning"),
        ("বিকেলে {w} আসবে।", "The water will arrive in the afternoon.", "afternoon")],
    "blankets": [
        ("পনেরোটি কম্বল আছে।", "There are fifteen blankets.", "15"),
        ("পঞ্চাশটি কম্বল আছে।", "There are fifty blankets.", "50")],
}


def wording(template, agent):
    # Bengali genitives: পানির, জলের.
    return template.replace("{w}র", {"A":"পানির","B":"জলের"}[agent]).format(w=WORDS[agent])


@p.torch.inference_mode()
def prepare(root):
    device = gpu()
    out = root/"source"
    if out.exists():
        raise FileExistsError(out)
    bn = p.ROOT/"models/mms-tts-ben"
    tok = p.AutoTokenizer.from_pretrained(bn,local_files_only=True)
    voice = p.VitsModel.from_pretrained(bn,local_files_only=True).eval().cuda()
    assert voice.config.sampling_rate == p.SR
    p.voices = {"bn":(tok,voice)}
    # Text-only control uses NLLB, not the unified speech model.
    mtpath = p.ROOT/"models/nllb-200-distilled-600M"
    p.tokenizer = p.Tokenizer.from_file(str(mtpath/"tokenizer.json"))
    p.mt = p.AutoModelForSeq2SeqLM.from_pretrained(mtpath,local_files_only=True,
                dtype=p.torch.float16,weights_only=True).eval().cuda()
    p.translate("স্বাগতম","bn","en")
    rows, hashes = [], {}
    (out/"inputs").mkdir(parents=True)
    for i,(topic, pair) in enumerate(CASES.items()):
        for version,(template,ref,value) in enumerate(pair):
            seed = 6041 + i*2 + version
            for agent in WORDS:
                text = wording(template,agent)
                key = f"{topic}_{version}_{agent}"
                y, unknown = p.say(text, "bn", seed)
                if unknown:
                    raise ValueError((key, unknown))
                name = f"inputs/{key}.wav"
                p.wave(out/name,y)
                hashes[name] = wav_hash(out/name)
                (t,lp,eos),ms = p.clock(p.translate,text,"bn","en")
                rows.append(dict(id=key,agent=agent,topic=topic,version=version,
                                 src="bn",tgt="en",source=text,seed=seed,reference=ref,
                                 expected=value,text=t,mt_logp=lp,eos=eos,text_ms=ms))
    p.dump(out/"results.json",rows)
    p.dump(out/"audio_sha256.json",hashes)
    p.dump(out/"environment.json", dict(gpu=device, python=p.platform.python_version(),
             torch=p.torch.__version__, cuda=p.torch.version.cuda,models=p.MODELS,
             script_hashes={k:p.sha(p.ROOT/k) for k in ["regional/agents.py","direct.py",
                          "pilot.py","civilian_drill/speech.py","monitor.py"]}))


@p.torch.inference_mode()
def observe(root):
    device = gpu()
    folder = root/"direct"
    if (folder/"observer.json").exists():
        raise FileExistsError(folder)
    weights = Path.home()/".cache/whisper/medium.pt"
    digest = p.whisper._MODELS["medium"].split("/")[-2]
    assert p.sha(weights) == digest
    p.asr = p.whisper.load_model(str(weights), device="cpu").eval().cuda()
    p.recognize(p.np.zeros(p.SR,dtype=p.np.float32),"en")
    results = []
    hashes = read(folder/"audio_sha256.json")
    for row in read(folder/"raw.json"):
        f = "candidates/"+row["id"]+".wav"
        assert wav_hash(folder/f)==hashes[f]
        sr,pcm = p.wavfile.read(folder/f)
        x = pcm.astype(p.np.float32)/32768.
        p.torch.cuda.reset_peak_memory_stats()
        (heard,lp,nos),ms = p.clock(p.recognize,x,"en")
        results.append(dict(id=row["id"],heard=heard,logp=lp,no_speech=nos,ms=ms,
                            peak_mib=round(p.torch.cuda.max_memory_allocated()/p.MIB,1)))
        print(row["id"],row["target"],"->",heard,flush=True)
    p.dump(folder/"observer.json",dict(device=device, whisper_medium=digest, rows=results))


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage",choices=["prepare","translate","observe"])
    parser.add_argument("--out",type=Path,default=Path("regional/run"))
    args=parser.parse_args()
    if args.stage=="prepare":
        prepare(args.out)
    elif args.stage=="translate":
        import direct
        direct.run(args.out/"source",args.out/"direct")
    else:
        observe(args.out)
