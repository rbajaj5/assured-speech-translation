"""Decode the MP4 and check its study clips against the original PCM recordings."""
import json
import subprocess
from pathlib import Path
import numpy as np

D=Path("videos")
movie=D/"bangla-queue.mp4"
cues=json.loads((D/"timeline.json").read_text(encoding="utf8"))
meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams",
                                         "-of","json",str(movie)]))
vid,snd=meta["streams"]
assert vid["codec_name"]=="h264" and vid["width"]==1920 and vid["height"]==1080
assert vid["r_frame_rate"]=="24/1" and snd["codec_name"]=="aac"
assert abs(float(vid["duration"])-float(snd["duration"]))<.05
assert len(cues)==24 and float(vid["duration"])>cues[-1]["stop_s"]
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
assert len(correlations)==8 and min(correlations)>.97
subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(movie),"-f","null","-"],check=True)
print(vid["nb_frames"],"frames",vid["duration"],"seconds; 16 narration segments and 8 clips verified")
