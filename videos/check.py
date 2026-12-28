"""Decode the MP4 and check its study clips against the original PCM recordings."""
import json
import subprocess
from pathlib import Path
import numpy as np

D=Path("videos")
import argparse

parser=argparse.ArgumentParser()
group=parser.add_mutually_exclusive_group()
group.add_argument("--human",action="store_true")
group.add_argument("--sentences",action="store_true")
group.add_argument("--script",action="store_true")
group.add_argument("--multi",action="store_true")
group.add_argument("--semantic",action="store_true")
args=parser.parse_args()
human=args.human
movie=D/("bangla-human.mp4" if human else "bangla-queue.mp4")
timeline=D/("human-timeline.json" if human else "timeline.json")
narrations,excerpts=(17,12) if human else (16,8)
if args.sentences:
    movie=D/"bangla-sentences.mp4"
    timeline=D/"sentence-timeline.json"
    narrations,excerpts=15,8
if args.script:
    movie=D/"bangla-script.mp4"
    timeline=D/"script-timeline.json"
    narrations,excerpts=16,5
if args.multi:
    movie=D/"bangla-multiscript.mp4"
    timeline=D/"multi-timeline.json"
    narrations,excerpts=19,4
if args.semantic:
    movie=D/"bangla-semantic.mp4"
    timeline=D/"semantic-timeline.json"
    narrations,excerpts=19,6
cues=json.loads(timeline.read_text(encoding="utf8"))
if args.semantic:
    assert [Path(x["source"]).stem for x in cues if x["source"]!="Kokoro"]==[
        "weather_0","cook_0","mix_0","weather_1","weather_0","weather_1"]
    assert [row["caption"] for row in cues]==[
        item.split("\n",2)[2] for item in movie.with_suffix(".srt").read_text(encoding="utf8").strip().split("\n\n")]
if args.multi:
    assert [Path(x["source"]).stem for x in cues if x["source"]!="Kokoro"]==[
        "cook_1","weather_0","weather_1","weather_0"]
if args.script:
    assert [Path(x["source"]).stem for x in cues if x["source"]!="Kokoro"]==[
        "weather_1","cook_1","weather_0","weather_0","weather_1"]
if args.sentences:
    assert [Path(x["source"]).stem for x in cues if x["source"]!="Kokoro"]==[
        "mix_1","weather_0","weather_1","weather_0","weather_1","cook_0","cook_1","query_1"]
if human:
    assert {x["source"] for x in cues if x["source"]!="Kokoro"}=={
           p.as_posix() for p in Path("human/recordings/source/inputs").glob("*.wav")}
meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams",
                                         "-of","json",str(movie)]))
vid,snd=meta["streams"]
assert vid["codec_name"]=="h264" and vid["width"]==1920 and vid["height"]==1080
assert vid["r_frame_rate"]=="24/1" and snd["codec_name"]=="aac"
assert abs(float(vid["duration"])-float(snd["duration"]))<.05
assert len(cues)==narrations+excerpts and float(vid["duration"])>cues[-1]["stop_s"]
assert all(a["stop_s"]<b["start_s"] for a,b in zip(cues,cues[1:]))

def pcm(path):
    raw=subprocess.check_output(["ffmpeg","-v","error","-xerror","-i",str(path),
                                  "-vn","-ar","16000","-ac","1","-f","f32le","-"])
    return np.frombuffer(raw,dtype="<f4")

track=pcm(movie)
assert np.isfinite(track).all() and np.max(np.abs(track))<1
correlations=[]
for row in cues:
    start=round(row["start_s"]*16000)
    clip=track[start:round(row["stop_s"]*16000)]
    assert np.sqrt(np.mean(clip**2))>.01,row
    if row["source"]=="Kokoro":
        continue
    original=pcm(row["source"])
    assert abs(len(clip)-len(original))<4
    score=max(np.corrcoef(original,track[start+i:start+i+len(original)])[0,1]
              for i in range(-3,4))
    print(row["source"],round(score,5))
    correlations.append(score)
assert len(correlations)==excerpts and min(correlations)>.97
subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(movie),"-f","null","-"],check=True)
print(vid["nb_frames"],"frames",vid["duration"],f"seconds; {narrations} narration segments and {excerpts} clips verified")
