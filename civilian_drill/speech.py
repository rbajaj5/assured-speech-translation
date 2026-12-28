"""Generate offline bilingual candidates. No audio playback or external services."""
import argparse
import subprocess
from pathlib import Path

import pilot as p
from analyze import read, wav_hash

ROOT = Path(__file__).resolve().parent
PROMPTS = {
    "hall": [
        ("The community hall is open.", "কমিউনিটি হল খোলা আছে।", "open"),
        ("The community hall is closed.", "কমিউনিটি হল বন্ধ আছে।", "closed"),
    ],
    "meeting": [
        ("The volunteer meeting is today.", "স্বেচ্ছাসেবকদের সভা আজ।", "today"),
        ("The volunteer meeting is tomorrow.", "স্বেচ্ছাসেবকদের সভা আগামীকাল।", "tomorrow"),
    ],
    "blankets": [
        ("There are fifteen blankets.", "পনেরোটি কম্বল আছে।", "15"),
        ("There are fifty blankets.", "পঞ্চাশটি কম্বল আছে।", "50"),
    ],
    "practice": [
        ("The practice session is in the morning.", "অনুশীলন সকালে হবে।", "morning"),
        ("The practice session is in the afternoon.", "অনুশীলন বিকেলে হবে।", "afternoon"),
    ],
}


def gpu():
    info = subprocess.check_output(["nvidia-smi",
        "--query-gpu=name,driver_version,memory.total,memory.used,utilization.gpu",
        "--format=csv,noheader,nounits"], text=True).strip().splitlines()
    if len(info) != 1:
        raise RuntimeError("Requires an isolated single visible GPU")
    if int(info[0].split(",")[-2]) > 1200 or int(info[0].split(",")[-1]) > 15:
        raise RuntimeError("GPU busy; defer")
    p.torch.cuda.set_per_process_memory_fraction(.65)
    p.torch.set_num_threads(3)
    p.torch.manual_seed(p.SEED)
    return info[0]


@p.torch.inference_mode()
def prepare(folder):
    dev = gpu()
    p.voices = {}
    for lang, token in p.LANG.items():
        directory = p.ROOT / "models" / ("mms-tts-" + token[:3])
        tok = p.AutoTokenizer.from_pretrained(directory, local_files_only=True)
        model = p.VitsModel.from_pretrained(directory, local_files_only=True).eval().cuda()
        assert model.config.sampling_rate == 16000
        p.voices[lang] = tok, model
    samples = []
    for topic, pair in PROMPTS.items():
        for choice, (en, bn, value) in enumerate(pair):
            for src, tgt, text, ref in (("en","bn",en,bn),("bn","en",bn,en)):
                key = f"{src}_{topic}_{choice}"
                y, unknown = p.say(text, src, p.SEED+len(samples))
                if unknown:
                    raise ValueError((text, unknown))
                samples.append((dict(id=key, src=src, tgt=tgt, source=text, reference=ref,
                                     topic=topic, choice=choice, value=value), y))
    (folder/"inputs").mkdir(parents=True)
    hashes = {}
    for row, y in samples:
        name = "inputs/" + row["id"] + ".wav"
        p.wave(folder/name, y)
        hashes[name] = wav_hash(folder/name)
    p.dump(folder/"results.json", [r for r,y in samples])
    p.dump(folder/"audio_sha256.json", hashes)
    p.dump(folder/"environment.json",dict(device=dev, seed=p.SEED, torch=p.torch.__version__,
           python=p.platform.python_version(), cuda=p.torch.version.cuda,
           scripts={s:p.sha(p.ROOT/s) for s in ("pilot.py","direct.py","paired.py","monitor.py",
                                                 "civilian_drill/speech.py")},
           voices={k:v for k,v in p.MODELS.items() if "mms" in k}))


@p.torch.inference_mode()
def listen(root):
    from paired import specialized
    from fetch_bn import REV
    folder = root/"direct"
    if (folder/"observer.json").exists():
        raise FileExistsError("Use a fresh output directory")
    dev = gpu()
    weights = Path.home()/".cache/whisper/medium.pt"
    digest = p.whisper._MODELS["medium"].split("/")[-2]
    assert p.sha(weights) == digest
    models = {"bn":specialized(), "en":p.whisper.load_model(str(weights), device="cpu").eval().cuda()}
    refs = read(root/"source/results.json")
    hashes = read(folder/"audio_sha256.json")
    out = []
    for ref, gen in zip(refs, read(folder/"raw.json"), strict=True):
        assert ref["id"] == gen["id"]
        file = "candidates/" + gen["id"] + ".wav"
        assert wav_hash(folder/file) == hashes[file]
        sr, pcm = p.wavfile.read(folder/file)
        x = p.torch.from_numpy(pcm.astype(p.np.float32)/32768.).cuda()
        lang = ref["tgt"]
        model = models[lang]
        mel = p.whisper.log_mel_spectrogram(p.whisper.pad_or_trim(x), n_mels=model.dims.n_mels)
        opts = p.whisper.DecodingOptions(language=lang, task="transcribe", temperature=0,
                                         fp16=True, without_timestamps=True, sample_len=224)
        dec = p.whisper.decode(model, mel, opts)
        out.append(dict(id=ref["id"], heard=dec.text.strip(), tokens=len(dec.tokens),
                        logp=round(dec.avg_logprob,5), duration_s=len(pcm)/sr))
    p.dump(folder/"observer.json",dict(device=dev, english=digest, bengali=REV, rows=out))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=["prepare","translate","listen"])
    cli.add_argument("--out", type=Path, default=ROOT/"audio")
    args = cli.parse_args()
    if args.stage == "prepare":
        prepare(args.out/"source")
    elif args.stage == "translate":
        import direct
        direct.run(args.out/"source", args.out/"direct")
    else:
        listen(args.out)
