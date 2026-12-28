"""Replay the reference arm's input bytes. Change Bengali ASR only; score script-only MT too."""
import argparse
import json
import shutil
import time
import subprocess
from pathlib import Path
import torch
from safetensors.torch import load_file
import whisper
import pilot as p
from fetch_bn import NAME, REV, FOLDER


def specialized():
    # Reuse the same OpenAI decoding implementation for both checkpoints.
    config = json.loads((FOLDER / "config.json").read_text())
    dims = whisper.model.ModelDimensions(
        *(config[k] for k in ("num_mel_bins","max_source_positions","d_model","encoder_attention_heads",
            "encoder_layers","vocab_size","max_target_positions","d_model","decoder_attention_heads","decoder_layers")))
    model = whisper.model.Whisper(dims)
    keys = [("encoder.embed_positions.weight","encoder.positional_embedding"),
            ("decoder.embed_positions.weight","decoder.positional_embedding"),
            ("decoder.embed_tokens","decoder.token_embedding"),
            ("encoder.layer_norm","encoder.ln_post"),("decoder.layer_norm","decoder.ln"),
            (".layers.",".blocks."),(".self_attn_layer_norm.",".attn_ln."),
            (".encoder_attn_layer_norm.",".cross_attn_ln."),(".self_attn.",".attn."),
            (".encoder_attn.",".cross_attn."),(".final_layer_norm.",".mlp_ln."),
            (".fc1.",".mlp.0."),(".fc2.",".mlp.2."),(".k_proj.",".key."),
            (".q_proj.",".query."),(".v_proj.",".value."),(".out_proj.",".out.")]
    weights = {}
    for k,v in load_file(FOLDER / "model.safetensors").items():
        new = k.removeprefix("model.")
        for a,b in keys:
            new = new.replace(a,b)
        if new in weights:
            raise ValueError(new)
        weights[new] = v
    model.load_state_dict(weights,strict=True)
    return model.eval().cuda()


@torch.inference_mode()
def run(archive,dest):
    if dest.exists():
        raise FileExistsError(dest)
    gpu = subprocess.check_output(["nvidia-smi","--query-gpu=name,driver_version,memory.total,memory.used,utilization.gpu",
                                        "--format=csv,noheader,nounits"],text=True).strip().splitlines()[0]
    print("preflight",gpu)
    if int(gpu.split(",")[-1]) > 15 or int(gpu.split(",")[-2]) > 1200:
        raise RuntimeError("Defer while GPU busy")
    torch.set_num_threads(3)
    torch.cuda.set_per_process_memory_fraction(.73)
    torch.manual_seed(p.SEED)
    baseline = json.loads((archive/"results.json").read_text(encoding="utf8"))
    hashes = json.loads((archive/"audio_sha256.json").read_text())
    env = json.loads((archive/"environment.json").read_text())
    for file,h in env["scripts"].items():
        assert p.sha(p.ROOT/file)==h
    start = time.perf_counter()
    en,p.mt,p.tokenizer,p.voices = p.load()
    bn = specialized()
    env.update(device=gpu,bengali_recognizer=NAME,revision=REV,load_s=round(time.perf_counter()-start,2))
    env["scripts"].update({file:p.sha(p.ROOT/file) for file in ("paired.py","fetch_bn.py")})
    original = p.recognize

    def recognize(x,lang):
        p.asr = bn if lang=="bn" else en
        return original(x,lang)

    p.recognize = recognize
    for lang in p.LANG:
        msg = {"en":"Welcome","bn":"স্বাগতম"}[lang]
        y,_ = p.say(msg,lang,1)
        p.recognize(y,lang)
        p.translate(msg,lang,"bn" if lang=="en" else "en")
    dest.mkdir(parents=True)
    for name in ("inputs","candidates"):
        (dest/name).mkdir()
    p.dump(dest/"environment.json",env)
    results = []
    for i,ref in enumerate(baseline):
        key,src,tgt = ref["id"],ref["src"],ref["tgt"]
        keyfile = "inputs/"+key+".wav"
        assert p.sha(archive/keyfile) == hashes[keyfile]
        shutil.copyfile(archive/keyfile,dest/keyfile)
        sr,pcm = p.wavfile.read(dest/keyfile)
        assert sr==16000 and pcm.ndim==1
        x = pcm.astype(p.np.float32)/32768.
        r = p.process(x,src,tgt,i,dest/"candidates"/(key+".wav"),ref["restricted"],ref["mixed_channel"])
        for field in ("id","case","src","tgt","source","reference","duration_s","slots","conflict"):
            r[field] = ref[field]
        # Offline diagnostic only. The monitor does not see the script.
        oracle,_,_ = p.translate(r["source"],src,tgt)
        r.update(asr_chrf=p.score(r["asr"],r["source"]),mt_chrf=p.score(r["target"],r["reference"]),
                 heard_chrf=p.score(r["heard"],r["reference"]),back_source_chrf=p.score(r["back"],r["source"]),
                 script_mt=oracle,script_mt_chrf=p.score(oracle,r["reference"]))
        for stage in ("asr","target","heard","script_mt"):
            r[stage+"_slots"]=p.tags(r[stage])
            r[stage+"_match"]=r[stage+"_slots"]==r["slots"]
        results.append(r)
        p.dump(dest/"results.json",results)
        print(key,r["asr"],"->",r["target"],"->",r["heard"],r["flags"],flush=True)
    p.dump(dest/"audio_sha256.json",{f.relative_to(dest).as_posix():p.sha(f) for f in dest.glob("*/*.wav")})


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    run(args.baseline,args.out)
