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

sys.path.insert(0,"verification/deps")
import freetype
import numpy as np
import uharfbuzz as hb
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import resample_poly
from voice import WORK, LINES, file

F=24
W,H=1920,1080
SR=48000
D=Path("videos")
R=Path("regional")
NAME="bangla-queue"
BOLD="segoeuib.ttf"
REG="segoeui.ttf"
SEMI="seguisb.ttf"
MONO="consolab.ttf"
FONTS=Path("C:/Windows/Fonts")
BG="#0c1920"
EDGE="#304650"
WHITE="#f5f6ed"
SUB="#aec4ca"
A="#67e4c9"
B="#9dc8ff"
ALERT="#ff977d"
GOLD="#ffd17d"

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

@lru_cache(None)
def font(size,family):
    return ImageFont.truetype(str(FONTS/family),size)

@lru_cache(None)
def bengali(s,px):
    raw=(FONTS/"Nirmala.ttc").read_bytes()
    face=hb.Face(raw,1)
    hf=hb.Font(face)
    hf.scale=(px*64,px*64)
    buf=hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(hf,buf)
    ft=freetype.Face(str(FONTS/"Nirmala.ttc"),index=1)
    ft.set_pixel_sizes(0,px)
    m=np.zeros((px*3,px*20),dtype="uint8")
    pen=px
    for info,pos in zip(buf.glyph_infos,buf.glyph_positions):
        assert info.codepoint!=0
        ft.load_glyph(info.codepoint,freetype.FT_LOAD_RENDER)
        g=ft.glyph
        bm=g.bitmap
        if bm.rows:
            a=np.array(bm.buffer,dtype="uint8").reshape((bm.rows,bm.pitch))[:,:bm.width]
            xx=round(pen+pos.x_offset/64)+g.bitmap_left
            yy=round(px*1.6-pos.y_offset/64)-g.bitmap_top
            part=m[yy:yy+bm.rows,xx:xx+bm.width]
            np.maximum(part,a,out=part)
        pen+=pos.x_advance/64
    im=Image.fromarray(m)
    return im.crop(im.getbbox())

def bn(im,x,y,s,h,c=WHITE,w=1600):
    m=bengali(s,h)
    assert m.width<w,(s,m.size)
    im.paste(c,(x,round(y-m.height/2),x+m.width,round(y-m.height/2)+m.height),m)

def txt(d,x,y,s,size,c=WHITE,f=SEMI,w=None,align="lm"):
    s=str(s)
    if w is None:
        w=(W-64-x if align=="lm" else W-140)
    while d.textlength(s,font=font(size,f))>w:
        size-=1
        assert size>=22,s
    d.text((int(x),int(y)),s,font=font(size,f),anchor=align,fill=c)

def line(d,x,y,u,v,col=EDGE,width=2):
    d.line((x,y,u,v),fill=col,width=width)

def audio_path(name):
    if name in LINES:
        return file(name)
    folder,key=name.split(":")
    sub="source/inputs" if folder=="bn" else "direct/candidates"
    return R/"run"/sub/(key+".wav")

@lru_cache(None)
def sound(name):
    with wave.open(str(audio_path(name))) as wav:
        assert wav.getsampwidth()==2 and wav.getnchannels()==1
        a=np.frombuffer(wav.readframes(wav.getnframes()),"<i2").astype(float)/32768
        a=resample_poly(a,SR//wav.getframerate(),1)
    # No time stretching, denoising, or speech replacement.
    active=a[np.abs(a)>.012]
    scale=min(.91/np.abs(a).max(), .17/np.sqrt((active*active).mean()))
    return a*scale

@lru_cache(None)
def peaks(key,n):
    s=sound(key)
    b=np.abs(s[:n*(len(s)//n)].reshape(n,-1))
    z=np.sqrt(np.mean(b*b,axis=1))
    return np.power(z/max(.0001,z.max()),.65)

def waveform(d,key,x,y,w,h,color,fill):
    vals=peaks(key,w//8)
    for i,v in enumerate(vals):
        xx=x+i*8
        length=max(2,round(v*h*.5))
        line(d,xx,y-length,xx,y+length,color if i/len(vals)<fill else "#44616b",5)
    if 0<fill<1:
        xx=round(x+w*fill)
        line(d,xx,y-h*.55,xx,y+h*.55,WHITE,3)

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

def stamp(t):
    ms=round(t*1000)
    return f"00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}"

def export():
    with wave.open(str(WORK/"mix.wav"),"wb") as out:
        out.setparams((1,2,SR,0,"NONE","not compressed"))
        out.writeframes((mix*32767).astype("<i2").tobytes())
    entries=[]
    for i,(a,b,name,s) in enumerate(audio):
        entries.append(f"{i+1}\n{stamp(a)} --> {stamp(b)}\n{s}\n")
    (D/f"{NAME}.srt").write_text("\n".join(entries),encoding="utf8")
    timeline=[dict(start_s=round(a,4),stop_s=round(b,4),
                   source="Kokoro" if n in LINES else audio_path(n).as_posix(),caption=s)
              for a,b,n,s in audio]
    (D/"timeline.json").write_text(json.dumps(timeline,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print("Duration",duration,"frames",frames,"audio events",len(audio))
    print([(round(start,2),name) for start,_,_,name in events])

def caption(d,t):
    segment=next((s for a,b,n,s in audio if a-.11<=t<=b+.18 and n in LINES),None)
    if not segment:
        return
    for size in (40,38,36,34,32):
        rows=[""]
        for word in segment.split():
            new=(rows[-1]+" "+word).strip()
            if d.textlength(new,font=font(size,REG))>1680:
                rows.append(word)
            else:
                rows[-1]=new
        if len(rows)<=2:
            break
    assert len(rows)<=2
    for j,s in enumerate(rows):
        txt(d,960,990+(j-(len(rows)-1)*.5)*51,s,size,WHITE,REG,1680,"mm")

def bg(section):
    im=Image.new("RGB",(W,H),BG)
    d=ImageDraw.Draw(im)
    for i,v in enumerate((13,27,41,19,35,21,10)):
        line(d,84+i*10,64-v/2,84+i*10,64+v/2,A,6)
    txt(d,170,63,"ASSURED SPEECH",28,WHITE,BOLD)
    txt(d,541,64,section,27,SUB,MONO)
    txt(d,1838,64,"SYNTHETIC AUDIO   /   BN → EN",26,SUB,SEMI,530,"rm")
    line(d,80,115,1840,115)
    d.rectangle((0,916,W,H),fill="#071115")
    return im

def tag(d,x,y,label,color):
    txt(d,x,y,label,31,color,BOLD)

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
