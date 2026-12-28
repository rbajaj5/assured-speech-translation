"""Post-hoc sensitivity to Whisper's decode cap, not an independent test set."""
import argparse
import json
import shutil
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import whisper

import paired
import review_direct
import pilot as p
from analyze import read, wav_hash


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arm", choices=("specialist", "direct"))
    ap.add_argument("--root", type=Path, default=Path("runs"))
    ap.add_argument("--dest", type=Path, default=Path("cap224"))
    args = ap.parse_args()
    base = args.root / "pilot02"
    orig = args.root / args.arm
    dest = args.dest / args.arm
    if dest.exists():
        raise FileExistsError(dest)
    prior = read(orig / "results.json")
    assert len(prior) == 18
    original_decode = whisper.decode
    counts = []

    def longer(m, mel, opt):
        assert opt.sample_len == 84
        result = original_decode(m, mel, replace(opt, sample_len=224))
        counts.append(len(result.tokens))
        return result

    with patch.object(whisper, "decode", longer):
        if args.arm == "specialist":
            paired.run(base, dest)
        else:
            # No regeneration: the only possible change here is the reviewer.
            (dest / "candidates").mkdir(parents=True)
            for name, h in read(orig / "audio_sha256.json").items():
                assert name in {"candidates/" + row["id"] + ".wav" for row in prior}
                assert wav_hash(orig / name) == h
                shutil.copyfile(orig / name, dest / name)
            for name in ("raw.json", "environment.json", "audio_sha256.json"):
                shutil.copyfile(orig / name, dest / name)
            review_direct.review(base, dest)
    rows = read(dest / "results.json")
    assert len(counts) == 2 + 2 * len(rows)  # one warm-up per language
    audit = []
    for i, (s, t) in enumerate(zip(prior, rows, strict=True)):
        assert s["id"] == t["id"]
        a, h = counts[2+2*i:4+2*i]
        audit.append(dict(id=s["id"], source_tokens=a, readback_tokens=h,
                          source_changed=s["asr"] != t["asr"],
                          target_changed=s["target"] != t["target"],
                          readback_changed=s["heard"] != t["heard"],
                          old=s["decision"], new=t["decision"]))
    p.dump(dest / "sensitivity.json",
           dict(limit=224, previous_limit=84, mode=args.arm,
                original_results_sha256=p.sha(orig / "results.json"),
                script_sha256=p.sha(Path(__file__)), rows=audit))


if __name__ == "__main__":
    main()
