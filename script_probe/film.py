"""Render a human-speech listening comparison from verified model results."""
import sys
import math
import time
import subprocess
from analyze import read
from .narrate import WORK, LINES, file
from sentences.prepare import ROOT as PREV
from .replay import ROOT
from .spelling import BOOK
from regional.replay import tape, scalar, DELTA
from videos.layout import *
from videos.mix import draw_wave, read_audio, export_track, draw_caption

D = Path("videos")
NAME = "bangla-script"
recordings = PREV/"run"
clips = {r["id"]:r for r in read(recordings/"source/results.json")}
result = read(ROOT/"matched/results.json")
rows={r["id"]:r for r in read(PREV/"matched/results.json")["cases"]}
texts={(r["source"],r["id"]):r for r in read(ROOT/"run/translations.json")}
active=result["asr"]
assert active["restored"]==active["bangla"]
stats={k:d["summary"]["by_profile"]["routine"]["all"] for k,d in active.items()}
def numbers(k,policy):
    return [stats[k][policy][v] for v in ("stale","final_slot_match","no_play","later_revised")]
assert numbers("bangla","fixed")==[418,963,4398,365]
assert numbers("bangla","queue_wait")==[75,1153,4551,365]
assert numbers("raw","queue_wait")==[0,0,6144,0]
assert numbers("unmarked","queue_wait")==[27,462,5534,121]
assert texts["asr","weather_1"]["arms"]["raw"]["output"]=="Are you ready for the rainbow?"
NAST=WORK/"NotoNastaliqUrdu.ttf"
def rtl(im,x,y,s,size,color,maxw=810,direction=None):
    while True:
        m=shape(s,size,NAST,direction=direction)
        if m.width<=maxw: break
        size-=2
        assert size>=29
    im.paste(color,(x-m.width,round(y-m.height/2),x,round(y-m.height/2)+m.height),m)

versions={v:(rows[k]["passes"]["crosscheck"],rows[k]["delivered_slots_ok"],*rows[k]["path_ms"])
          for v,k in enumerate(["weather_0","weather_1"])}
old,new,notice,issued=tape("weather",versions,8,"routine")[:4]
sample=tape("weather",versions,8,"routine")
state,left=scalar(sample,DELTA,False)
choice,right=scalar(sample,DELTA,True)
assert (state,choice,old,new,notice,issued,left,right)==(1,4,2051,5306,2454,2152,3251,6506)

def audio_path(key):
    if key in LINES:
        return file(key)
    return Path("sentences/run/source/inputs")/(key.split(":")[-1]+".wav")

@lru_cache(None)
def sound(key):
    return read_audio(audio_path(key))

@lru_cache(None)
def peaks(key,n):
    a=sound(key)
    levels=np.sqrt(np.mean(a[:n*(len(a)//n)].reshape(n,-1)**2,axis=1))
    return (levels/max(.0001,levels.max()))**.65

events=[]
audio=[]

def cue(start,key):
    seconds=len(sound(key))/SR
    if key in LINES:
        label=LINES[key]
    else:
        row=clips[key.split(":")[-1]]
        label=f'[{row["origin"]["region"]}] {row["source"]} / {row["gloss"]}'
    audio.append((start,start+seconds,key,label))
    return seconds

def add(section,*keys):
    for key in keys:
        a=events[-1][1] if events else 0
        length=cue(a+.2,key)
        gap=1.7 if key=="credits" else (.65 if ":" in key else .42)
        events.append((a,math.ceil((a+.2+length+gap)*F)/F,section,key))

add("01   /   TWO SPELLINGS","opening","bn:weather_1","reveal","font","control")
add("02   /   THE TEXT PATH","recipe","bn:cook_1","fifteen","restore","marks")
add("03   /   QUEUE REPLAY","first","bn:weather_0","compare")
start=events[-1][1]
cue(start+left/500,"bn:weather_0")
cue(start+right/500,"bn:weather_1")
events.append((start,start+19.5,"03   /   QUEUE REPLAY","replay"))
add("03   /   QUEUE REPLAY","stall")
add("04   /   THE COST","results","cost","empty","limit","end")
duration=events[-1][1]
frames=round(duration*F)
mix=np.zeros(frames*(SR//F))
for j,(a,b,name,s) in enumerate(audio):
    assert j==0 or a>audio[j-1][1]
    p=round(a*SR)
    mix[p:p+len(sound(name))]=sound(name)

def export():
    export_track(WORK,D,NAME,D/"script-timeline.json",audio,mix,LINES,audio_path)
    print("Duration",duration,"frames",frames,"audio events",len(audio))
    print([(round(a,2),key) for a,b,_,key in events])

def screen(section):
    return bg(section,"RECORDED SPEECH   /   SIMULATED TIMING")

def heading(d,title,note):
    txt(d,79,199,title,73,WHITE,BOLD,1750)
    txt(d,82,297,note,37,SUB,REG,1752)

def inputs(im,d,key,local):
    recipe=key in ("recipe","bn:cook_1","fifteen")
    weather=key in ("first","bn:weather_0")
    k="cook_1" if recipe else "weather_0" if weather else "weather_1"
    row=clips[k]
    view=texts["transcript" if recipe else "asr",k]["arms"]
    place=row["origin"]["region"]
    title="What is the cooking time?" if recipe else "The first request" if weather else "Raincoat or rainbow?"
    heading(d,title,f"{place}    /    "+("Published transcript" if recipe else "Speech recognizer text")+"    /    Same Bengali audio")
    for i,(arm,col,label) in enumerate([("bangla",A,"Bangla script"),("raw",B,"Hypothetical spelling in Nastaliq")]):
        x=85+i*895
        line(d,x,360,x+830,360)
        txt(d,x,414,label,36,col,BOLD)
        value=view[arm]
        if i==0:
            bn(im,x,535,value["input"],45 if weather else 51,col,840)
        else:
            if recipe:
                # Two RTL number blocks in logical reading order, with the range
                # isolated as a single LTR run rather than reversing its digits.
                digits,words=value["input"].split(" ",1)
                rtl(im,x+830,533,digits,47,col,260,"ltr")
                rtl(im,x+563,533,words,50,col,540)
            else:
                rtl(im,x+828,530,value["input"],54,col)
        if key in ("reveal","font","fifteen","stall"):
            txt(d,x,675,value["output"],42,WHITE,SEMI,821)
        else:
            name="bn:"+k
            f=max(0,min(1,(local-.2)*SR/len(sound(name)))) if key==name else 0
            draw_wave(d,peaks(name,101),x,688,808,120,col,f)
    txt(d,84,843,"English meaning:  "+row["gloss"],42,GOLD,SEMI)

def paths(im,d,key):
    if key=="marks":
        heading(d,"What happens without the marks?","One example: these two entries no longer have a unique reverse spelling.")
        for i,word in enumerate(("কি","কী")):
            y=446+i*164
            bn(im,121,y,word,86,A)
            txt(d,432,y,"→",63,SUB)
            rtl(im,862,y,BOOK[word],79,B)
            txt(d,1075,y,"→",63,SUB)
            rtl(im,1472,y,"کی",79,GOLD)
        txt(d,84,811,"Three of twelve recognized sentences now need a decision the dictionary cannot make.",36,WHITE)
        return
    heading(d,"One recording, two checks" if key=="control" else "A reversible spelling test",
            "Only the second translator receives the alternative spelling. Its language setting stays Bengali.")
    for i,(tag1,tag2,col) in enumerate([
        ("Original","Bengali speech → English speech → English readback",A),
        ("Text check","Bengali speech → Bengali transcript → spelling choice → English",B),
        ("Decision","Check agreement, then check the queue for a newer request.",GOLD)]):
        y=426+i*145
        line(d,83,y-55,1833,y-55)
        txt(d,90,y,tag1,40,col,BOLD)
        txt(d,465,y,tag2,39,WHITE,SEMI,1350)
    txt(d,85,851,"24 of 24 English outputs reproduced after conversion back to Bangla." if key=="restore"
        else "12 recorded sentences   /   6 from Bangladesh and 6 from West Bengal",38,A)

def counts(d,key):
    heading(d,"Silence is not success" if key in ("empty","limit") else "What the queue changed",
            "6,144 matched timing schedules per row    /    Speech recognizer text    /    1.2 s wait")
    cols=[818,1118,1512,1838]
    for x,name in zip(cols,["Stale","Final match","No playback","Revised later"]):
        txt(d,x,390,name,34,SUB,BOLD,295,"rm")
    for i,(arm,title,pol) in enumerate([("bangla","Bangla  /  timer","fixed"),
                 ("bangla","Bangla  /  queue","queue_wait"),("restored","Restored  /  queue","queue_wait"),
                 ("unmarked","No marks  /  queue","queue_wait"),("raw","Raw input  /  queue","queue_wait")]):
        y=473+i*75
        color=(WHITE,A,A,GOLD,ALERT)[i]
        line(d,81,y-39,1836,y-39)
        txt(d,85,y,title,35,color,BOLD)
        for x,n in zip(cols,numbers(arm,pol)):
            txt(d,x,y,f"{n:,}",43,color,MONO,280,"rm")
    note={"results":"The restored text matches the Bangla baseline, including its failures.",
          "cost":"343 fewer stale plays = 190 more final matches + 153 more silent outcomes.",
          "empty":"Raw alternate text: no sentence passed the language check.",
          "limit":"These are timing simulations, not 6,144 speakers or a comparison of regional ability."}
    txt(d,85,856,note[key],35,WHITE)

def clock_page(d,key,local):
    ms=local*500 if key=="replay" else (0 if key=="clock" else 9750)
    heading(d,"One change, two players","Both wait 1.2 s. The clock runs at half speed. Bengali source clips play at normal speed.")
    txt(d,1838,202,f"{ms/1000:05.2f} s",54,A,MONO,320,"rm")
    for i,(event,title,sub) in enumerate([(old,"Original ready","Weather request"),(issued,"Change issued","Raincoat question"),
                                          (notice,"Notice arrives","Correction pending"),(new,"Update ready","Raincoat question")]):
        x=85+i*450
        color=GOLD if ms>=event else SUB
        line(d,x,372,x+380,372,color if ms>=event else EDGE,5)
        txt(d,x,420,f"{event/1000:.3f} s",34,color,MONO)
        txt(d,x,469,title,38,WHITE if ms>=event else SUB,BOLD)
        txt(d,x,522,sub,30,color,REG)
    for j,(policy,at,val,col) in enumerate([("Fixed wait",left,"Weather",ALERT),("Queue-aware",right,"Raincoat",A)]):
        y=630+118*j
        txt(d,81,y,policy,44,col,BOLD)
        x=492
        width=800
        line(d,x,y,x+width,y,EDGE,9)
        play=x+width*at/9750
        line(d,x,y,x+width*min(ms,at)/9750,y,col,10)
        line(d,play,y-18,play,y+18,col,6)
        txt(d,play,y-42,f"{at/1000:.3f} s",27,SUB,MONO,166,"mm")
        status="Waiting" if ms>=old else "Processing"
        if j and ms>=notice:
            status="Holding" if ms<new else "Update ready"
        if ms>=at:
            status=val
        txt(d,1360,y,status,50,col if ms>=at else WHITE,BOLD,470)
    note="Weather replay 8   /   Original source audio from West Bengal"
    if ms>=notice:
        note="The queue knows a correction is pending." if ms<new else "The replacement is ready. Its own 1.2 s wait still applies."
    if ms>=right:
        note=f"The queue plays the new request {(right-left)/1000:.3f} s later than the fixed timer plays the stale request."
    txt(d,80,857,note,36,GOLD,SEMI)

def credits(d):
    heading(d,"Two checks before playback","Did the translation preserve the message? Is it still the latest version?")
    for i,(title,detail) in enumerate([
        ("Bangladesh   /   Google, Inc. (2016–18)","OpenSLR 53   ·   Kjartansson et al.   ·   CC BY-SA 4.0"),
        ("West Bengal   /   AI4Bharat","IndicVoices-R   ·   SPRINGLab Bengali mirror   ·   CC BY 4.0"),
        ("Narration   /   Kokoro","Full recordings resampled and leveled. Film: CC BY-SA 4.0.")]):
        y=420+i*135
        line(d,82,y-56,1838,y-56)
        txt(d,85,y,title,35,A,SEMI,713)
        txt(d,852,y,detail,32,WHITE,REG,977)
    txt(d,83,846,"Sources and experiment: github.com/rbajaj5/assured-speech-translation",37,GOLD)

def frame(k):
    t=k/F
    a,b,section,key=next(item for item in events if item[0]<=t<item[1])
    im=screen(section)
    d=ImageDraw.Draw(im)
    if key in ("control","restore","marks"):
        paths(im,d,key)
    elif key=="replay":
        clock_page(d,key,t-a)
    elif key=="compare":
        clock_page(d,"clock",0)
    elif key=="end":
        credits(d)
    elif key in ("results","cost","empty","limit"):
        counts(d,key)
    else:
        inputs(im,d,key,t-a)
    draw_caption(d,t,audio,LINES)
    line(d,0,H-3,round(W*t/duration),H-3,A,6)
    return im

def poster():
    im=screen("BANGLA    /    ENGLISH")
    d=ImageDraw.Draw(im)
    inputs(im,d,"reveal",0)
    d.polygon([(92,956),(92,1024),(147,990)],fill=A)
    txt(d,178,989,"Watch the queue-aware comparison",43,WHITE,BOLD)
    txt(d,1837,989,f"{int(duration//60)}:{round(duration%60):02}   /   English captions",33,SUB,SEMI,530,"rm")
    im.resize((1280,720),Image.Resampling.LANCZOS).save(D/"script-preview.png")

def render():
    export()
    poster()
    if "--preview" in sys.argv:
        for k,(a,b,_,tagname) in enumerate(events):
            frame(round((a+b)/2*F)).resize((960,540)).save(WORK/f"script{k:02}.png")
        return
    now=time.perf_counter()
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080",
        "-r",str(F),"-i","-","-i",str(WORK/(NAME+".wav")),"-c:v","libx264","-threads","5","-preset","veryfast",
        "-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",
        "-metadata","title=Raincoat or rainbow? | Bengali voices and queue-aware translation",
        str(D/(NAME+".mp4"))],stdin=subprocess.PIPE)
    try:
        last=None
        for k in range(frames):
            t=k/F
            a,b,_,name=next(q for q in events if q[0]<=t<q[1])
            # Static frames stay byte-identical within each narration cue.
            state=(name,round(t*F) if name=="replay" or ":" in name
                   else int(t*4))
            if state!=last:
                pixels=frame(k).tobytes()
                last=state
            p.stdin.write(pixels)
            if k%720==0:
                print(k,frames,round(time.perf_counter()-now,1),"s",flush=True)
    finally:
        p.stdin.close()
        rc=p.wait()
    assert rc==0
    print("Render and encode seconds",round(time.perf_counter()-now,2))

if __name__=="__main__":
    render()
