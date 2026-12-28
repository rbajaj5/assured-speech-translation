"""Render from the retained experiment. Run from the repository root, on Windows."""
import csv
import json
import math
import re
import subprocess
import sys
import wave
from functools import lru_cache
from pathlib import Path

from layout import *
from mix import read_audio, draw_wave, draw_caption, export_track
from voice import WORK, LINES, file

D=Path("videos")
R=Path("regional")
NAME="bangla-queue"
def read(path):
    return json.loads(path.read_text(encoding="utf8"))

cases={r["id"]:r for r in csv.DictReader((R/"matched/cases.csv").open(encoding="utf-8-sig"))}
data=read(R/"matched/summary.json")
trace=read(R/"matched/examples.json")[0]
assert trace["kind"]==["routine","volume","final_slot_match"] and trace["index"]==0
told,tnew,notice,issued,deadline=trace["inputs"][:5]
left=trace["outcomes"]["fixed"][1]
right=trace["outcomes"]["queue_wait"][1]
counts=data["by_profile"]["routine"]["all"]
x,y=counts["fixed"],counts["queue_wait"]
lost=data["by_profile"]["lost_payload"]["all"]
assert (left,right,tnew-left,data["wait_ms"])==(5243,6457,14,1200)
assert (x["n"],x["stale"],y["stale"],y["final_slot_match"]-x["final_slot_match"],
        y["no_play"]-x["no_play"])==(6144,1140,151,520,469)
assert lost["queue_wait"]["final_slot_match"]==lost["fixed"]["final_slot_match"]==1225

def audio_path(name):
    if name in LINES:
        return file(name)
    folder,key=name.split(":")
    sub="source/inputs" if folder=="bn" else "direct/candidates"
    return R/"run"/sub/(key+".wav")

@lru_cache(None)
def sound(name):
    return read_audio(audio_path(name))

@lru_cache(None)
def peaks(key,n):
    s=sound(key)
    b=np.abs(s[:n*(len(s)//n)].reshape(n,-1))
    z=np.sqrt(np.mean(b*b,axis=1))
    return np.power(z/max(.0001,z.max()),.65)

def waveform(d,key,x,y,w,h,color,fill):
    draw_wave(d,peaks(key,w//8),x,y,w,h,color,fill)

events=[]
audio=[]
def cue(start,name):
    a=sound(name)
    if name in LINES:
        text=LINES[name]
    else:
        lang,key=name.split(":")
        text=cases[key]["script" if lang=="bn" else "target"]
    audio.append((start,start+len(a)/SR,name,text))
    return len(a)/SR

def add(section,name,tail=.45,head=.19):
    start=events[-1][1] if events else 0
    length=cue(start+head,name)
    stop=math.ceil((start+head+length+tail)*F)/F
    events.append((start,stop,section,name))

for key in ("opening","question"):
    add("01   /   THE QUESTION",key)
for key in ("words","context","bn:delivery_0_A","bn:delivery_0_B","outcomes",
            "en:delivery_0_A","en:delivery_0_B","miss","pair"):
    add("02   /   THE WORDS",key,.67 if ":" in key else .42)
for key in ("volume","bn:volume_0_A","bn:volume_1_A","setup"):
    add("03   /   THE CORRECTION",key,.59)

start=events[-1][1]
cue(start+notice/500,"notice")
cue(start+left/500,"en:volume_0_A")
cue(start+right/500,"en:volume_1_A")
events.append((start,start+16.5,"03   /   THE CORRECTION","replay"))
add("03   /   THE CORRECTION","after")
for key in ("scope","stale","balance","limit","end"):
    add("04   /   THE TRADEOFF",key,1.5 if key=="end" else .5)

duration=events[-1][1]
frames=round(duration*F)
mix=np.zeros(frames*(SR//F))
for j,(a,b,name,s) in enumerate(audio):
    assert not j or a>audio[j-1][1],name
    p=round(a*SR)
    mix[p:p+len(sound(name))]=sound(name)

def export():
    export_track(WORK,D,NAME,D/"timeline.json",audio,mix,LINES,audio_path)
    print("Duration",duration,"frames",frames,"audio events",len(audio))
    print([(round(start,2),name) for start,_,_,name in events])

def caption(d,t):
    draw_caption(d,t,audio,LINES)

def pair_view(im,d,key,progress,t):
    model=key.startswith("en:") or key in ("outcomes","miss","pair")
    volume=key=="volume" or key.startswith("bn:volume")
    active=key[-1] if ":" in key else ""
    if volume and ":" in key:
        active="A" if "_0_" in key else "B"
    title=("The amount changes" if volume else "What the translator said" if model else "Two words for water")
    txt(d,80,197,title,70,WHITE,BOLD)
    subtitle=("Same wording agent   /   Original and revised amounts" if volume else
              "Intended meaning: The water will arrive in the morning." if model else
              "Same synthetic voice   /   Different vocabulary, not different accents")
    txt(d,82,278,subtitle,37,SUB,REG)
    for i,col in enumerate((A,B)):
        letter="AB"[i]
        this=active==letter
        if volume:
            col=ALERT if i==0 else A
        yy=333+i*237
        case=cases[f"volume_{i}_A" if volume else "delivery_0_"+letter]
        if this:
            d.rectangle((80,yy,1840,yy+216),fill="#172f38")
        line(d,81,yy+3,81,yy+213,col,7)
        title=(["Original","Correction"][i] if volume else
               ["A   Bangladesh wording","B   West Bengal wording"][i])
        txt(d,113,yy+47,title,33,col,BOLD,420)
        if volume:
            txt(d,112,yy+134,["15 liters","50 liters"][i],62,WHITE,BOLD)
        else:
            bn(im,115,yy+135,["পানি","জল"][i],60,col)
            txt(d,295,yy+140,["pani","jol"][i],40,SUB,REG)
        if model:
            txt(d,570,yy+65,case["target"],47,WHITE,SEMI,1210)
        else:
            bn(im,570,yy+67,case["script"],61,WHITE,1195)
        which=("en:" if model else "bn:")+case["id"]
        waveform(d,which,570,yy+159,1190,83,col,
                 progress if this else 1 if active=="B" or key in ("miss","pair") else 0)
    note={"words":"The water will arrive in the morning.",
          "context":"The labels describe the scripts, not the speakers.",
          "outcomes":"Listen for the item and the time.",
          "miss":"Morning is still there. Water is missing from B.",
          "pair":"C    /    HOLD      The two candidates disagree about the item.",
          "volume":"First 15 liters, then 50 liters."}
    footer=note.get(key,"")
    if ":" in key:
        if volume:
            footer=cases[key.split(":")[1]]["reference"]
        elif model:
            footer="Playing the actual English candidate from "+active
        else:
            footer="The water will arrive in the morning."
    txt(d,80,849,footer,39,GOLD if key in ("miss","pair") else WHITE,SEMI)
