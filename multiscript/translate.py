"""Stateless greedy Qwen inference, local CUDA only."""
import argparse
import json
import hashlib
import platform
from pathlib import Path
import torch
import transformers
from transformers import AutoTokenizer, AutoModelForCausalLM, GenerationConfig
from civilian_drill.speech import gpu
from sentences.prepare import save,digest
from .fetch import LOCAL, MODEL, REV
from .protocol import schedule

@torch.inference_mode()
def run(model_dir, out):
    if out.exists():
        raise FileExistsError(out)
    info=gpu()
    print("GPU",info,flush=True)
    # 4B BF16 weights take about 7.6 GiB. Leave headroom for the display.
    torch.cuda.set_per_process_memory_fraction(.83)
    tok=AutoTokenizer.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False)
    model=AutoModelForCausalLM.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False,
            use_safetensors=True,dtype=torch.bfloat16).eval().cuda()
    cfg=GenerationConfig(max_new_tokens=64,do_sample=False,num_beams=1,
        eos_token_id=model.generation_config.eos_token_id,pad_token_id=tok.pad_token_id)
    def translate(message):
        chat=tok.apply_chat_template([dict(role="user",content=message)],tokenize=False,add_generation_prompt=True)
        data=tok(chat,add_special_tokens=False,return_tensors="pt").to("cuda")
        n=data.input_ids.shape[1]
        result=model.generate(**data,generation_config=cfg)[0,n:].tolist()
        return dict(output=tok.decode(result,skip_special_tokens=True).strip(),eos=result[-1] in cfg.eos_token_id,
                    input_tokens=n,output_tokens=len(result))
    translate("Translate into English: ধন্যবাদ")
    records=[]
    out.mkdir(parents=True)
    save(out/"environment.json",dict(model=MODEL,revision=REV,gpu=info,precision="bfloat16",
         python=platform.python_version(),torch=torch.__version__,cuda=torch.version.cuda,
         transformers=transformers.__version__,max_new_tokens=64,greedy=True,
         code_hashes={k:digest(Path("multiscript")/k) for k in ("protocol.py","fetch.py","translate.py")}))
    for k,source,arm,text,request in schedule():
        torch.cuda.reset_peak_memory_stats()
        torch.cuda.synchronize()
        from time import perf_counter
        start=perf_counter()
        value=translate(request)
        torch.cuda.synchronize()
        elapsed=(perf_counter()-start)*1000
        records.append(dict(id=k,source=source,arm=arm,input=text,
            request_sha256=hashlib.sha256(request.encode()).hexdigest(),**value,
            mt_ms=round(elapsed,2),peak_mib=round(torch.cuda.max_memory_allocated()/2**20,1)))
        if len(records)%8==0:
            print("processed",len(records),flush=True)
    save(out/"outputs.json",records)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--models",type=Path,default=LOCAL)
    ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args()
    run(args.models,args.out)
