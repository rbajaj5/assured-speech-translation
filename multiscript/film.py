"""Render a human-speech listening comparison from verified model results."""
import sys
import math
import time
import subprocess
from analyze import read
from .narrate import WORK, LINES, file
from sentences.prepare import ROOT as PREV
from .replay import ROOT
from .protocol import ARMS
from videos.layout import *
from videos.mix import draw_wave, read_audio, export_track, draw_caption

D = Path("videos")
NAME = "bangla-multiscript"
recordings = PREV/"run"
clips = {r["id"]:r for r in read(recordings/"source/results.json")}
result = read(ROOT/"matched/results.json")
data={(r["source"],r["id"],r["arm"]):r for r in read(ROOT/"run/outputs.json")}
active=result["asr"]
stats={k:d["summary"]["by_profile"]["routine"]["all"] for k,d in active.items()}
def numbers(k,policy):
    return [stats[k][policy][v] for v in ("stale","final_slot_match","no_play","later_revised")]

assert numbers("raw_key","fixed")==[136,462,5425,121]
assert numbers("raw_key","queue_wait")==[27,462,5534,121]
assert stats["raw_key"]==stats["bangla_key"]
assert read(ROOT/"sensitivity.json")["result"]["changed"]==[["raw","weather_0",True]]
example=next(e for e in active["raw_key"]["examples"] if e["kind"]==["routine","weather","no_play"])
old,new,notice,issued,budget=example["inputs"][:5]
state,left=example["outcomes"]["fixed"]
assert example["outcomes"]["queue_wait"]==["no_play",-1]
assert (example["index"],state,left,old,notice,issued,new,budget)==(8,"stale",3251,2051,2454,2152,5306,9500)
NAST=WORK/"NotoNastaliqUrdu.ttf"
def rtl(im,x,y,s,size,color,maxw=810,direction=None):
    while True:
        m=shape(s,size,NAST,direction=direction)
        if m.width<=maxw: break
        size-=2
        assert size>=29
    im.paste(color,(x-m.width,round(y-m.height/2),x,round(y-m.height/2)+m.height),m)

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

add("01   /   SAME SENTENCE","open","bn:cook_1","run","setup","controls","font")
add("02   /   THE SPELLING KEY","hear","bn:weather_0","tell","key","eligible","accept")
add("03   /   ONE CORRECTION","follow","bn:weather_1","coat","clock")
start=events[-1][1]
tick=cue(start+.15,"tick")
assert tick<left/500-.4
cue(start+left/500,"bn:weather_0")
veto=cue(start+11.3,"veto")
assert veto<7.65
events.append((start,start+19.25,"03   /   ONE CORRECTION","replay"))
add("04   /   THE TRADEOFF","counts","cost","rule","end")
duration=events[-1][1]
frames=round(duration*F)
mix=np.zeros(frames*(SR//F))
for j,(a,b,name,s) in enumerate(audio):
    assert j==0 or a>audio[j-1][1]
    p=round(a*SR)
    mix[p:p+len(sound(name))]=sound(name)

def export():
    export_track(WORK,D,NAME,D/"multi-timeline.json",audio,mix,LINES,audio_path)
    print("Duration",duration,"frames",frames,"audio events",len(audio))
    print([(round(a,2),key) for a,b,_,key in events])

def screen(section):
    return bg(section,"RECORDED SPEECH   /   SIMULATED TIMING")

def heading(d,title,note):
    txt(d,79,199,title,73,WHITE,BOLD,1750)
    txt(d,82,297,note,37,SUB,REG,1752)

def inputs(im,d,key,local):
    recipe=key in ("open","bn:cook_1","run")
    weather=key in ("hear","bn:weather_0","tell","key","rule")
    k="cook_1" if recipe else "weather_0" if weather else "weather_1"
    row=clips[k]
    keyed=key in ("key","coat","follow","bn:weather_1")
    view={arm:data["transcript" if recipe else "asr",k,arm+("_key" if keyed else "")] for arm in ("bangla","raw")}
    place=row["origin"]["region"]
    title="Cook or run?" if recipe else "One request, two phrasings" if weather else "The raincoat correction"
    if key=="key": title="Add the same 72-word spelling key"
    if key=="rule": title="A one-phrase change to the checker"
    heading(d,title,f"{place}    /    "+("Published transcript" if recipe else "Speech recognizer text")+"    /    "+("With key" if keyed else "No key"))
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
        if key in ("run","tell","key","coat","rule"):
            txt(d,x,675,value["output"],42,WHITE,SEMI,821)
        else:
            name="bn:"+k
            f=max(0,min(1,(local-.2)*SR/len(sound(name)))) if key==name else 0
            draw_wave(d,peaks(name,101),x,688,808,120,col,f)
    msg="Review gloss:  "+row["gloss"]
    if key=="rule": msg="Post-hoc check   /   Alternate without key: 0 → 1 eligible sentence out of 12"
    if key=="tell": msg="The original rule requires the word “tell” to identify a forecast request."
    txt(d,84,843,msg,39,GOLD,SEMI)

def checks(im,d):
    heading(d,"Can the model read these letters?","Separate controls   /   Original Persian and Urdu sentences   /   No spelling key")
    for i,lang in enumerate(("Persian","Urdu")):
        x=85+i*897
        color=(A,B)[i]
        line(d,x,350,x+822,350)
        txt(d,x,399,lang,37,color,BOLD)
        r=data["control","duration",lang]
        rtl(im,x+809,485,r["input"],48,color)
        txt(d,x,610,r["output"],39,WHITE,SEMI,821)
        txt(d,x,733,"Garlic test:  "+data["control","garlic",lang]["output"],37,ALERT,SEMI)
    txt(d,85,850,"Eight constructed checks. Neither language is a substitute for Bengali.",37,GOLD)

def path(d,key):
    pages={
        "setup":("What actually changed?","Qwen3-4B-Instruct-2507   /   RTX 5070 Ti Laptop GPU",[
            ("Recordings","6 full sentences from Bangladesh, 6 from West Bengal"),
            ("Held fixed","Speech recognition, direct English audio and its readback"),
            ("Changed","The second translator reads one of two spellings.")],
            "Same recordings as the earlier test. No new voices or training."),
        "font":("One language, two spellings","Bengali in both cases. The experiment does not compare national writing standards.",[
            ("Bangla","Original Bengali writing system"),
            ("Alternate","A reversible word list using Perso-Arabic letters"),
            ("Nastaliq","The display style here. The model reads Unicode text.")],
            "No claim that the model was trained on this particular spelling."),
        "eligible":("Can the message play?","A language check comes before the timing decision.",[
            ("Direct","Speech translation proposes English words and audio."),
            ("Readback","A recognizer transcribes that English audio."),
            ("Second path","Qwen translates the Bengali recognizer text separately.")],
            "All three must yield the same recognized intent. Otherwise, withhold playback.")
    }
    title,note,items,footer=pages[key]
    heading(d,title,note)
    for i,(name,detail) in enumerate(items):
        y=430+141*i
        line(d,85,y-59,1835,y-59)
        txt(d,85,y,name,41,(A,B,GOLD)[i],BOLD,375)
        txt(d,498,y,detail,40,WHITE,REG,1328)
    txt(d,85,845,footer,36,GOLD,SEMI)

def admissions(d):
    heading(d,"Which messages passed?","Eligible for playback out of 12 recordings   /   Speech recognizer text")
    for i,(arm,label) in enumerate(zip(ARMS,["Bangla","Alternate","Bangla + key","Alternate + key"])):
        y=421+98*i
        col=A if not i%2 else B
        accepted=[r["id"] for r in active[arm]["cases"] if r["eligible"]]
        txt(d,84,y,label,38,col,BOLD)
        for idx,r in enumerate(active[arm]["cases"]):
            x=518+48*idx
            d.rectangle((x,y-20,x+35,y+20),fill=col if r["eligible"] else EDGE)
        txt(d,1141,y,str(len(accepted))+" / 12",39,WHITE,MONO)
        txt(d,1390,y,["Sugar, weather","None","Weather","Weather"][i],35,col,SEMI,423)
    txt(d,85,851,"The checker missed “rice” in Qwen’s text. The direct English audio did not add rice.",35,GOLD)

def counts(d,key):
    heading(d,"What did the queue change?" if key=="counts" else "109 fewer stale plays, 109 more silences",
            "Both spellings with the key   /   6,144 matched schedules each   /   1.2 s wait")
    for x,label in zip((790,1170,1525,1836),("Stale","Final match","No playback","Revised later")):
        txt(d,x,408,label,36,SUB,SEMI,300,"rm")
    for i,(pol,label) in enumerate([("fixed","Fixed timer"),("queue_wait","Queue-aware"),(None,"Change")]):
        y=500+110*i
        line(d,82,y-55,1836,y-55)
        col=[WHITE,A,GOLD][i]
        txt(d,85,y,label,43,col,BOLD)
        values=numbers("raw_key",pol) if pol else [a-b for a,b in zip(numbers("raw_key","queue_wait"),numbers("raw_key","fixed"))]
        for x,n in zip((790,1170,1525,1836),values):
            txt(d,x,y,f"{n:+,}" if not pol and n else f"{n:,}",52,col,MONO,280,"rm")
    txt(d,85,849,"These are simulated delivery schedules for 12 recordings, not independent speakers.",36,SUB,SEMI)

def clock_page(d,key,local):
    ms=min(local*500,budget) if key=="replay" else 0
    heading(d,"A revision arrives","Weather replay 8   /   Alternate + key   /   Half-speed clock, original Bengali audio")
    txt(d,1838,202,f"{ms/1000:05.2f} s",54,A,MONO,320,"rm")
    for i,(at,title,sub) in enumerate([(old,"Original ready","Weather request"),(issued,"Change issued","Raincoat question"),
                                       (notice,"Notice arrives","Correction pending"),(new,"Update checked","Language check failed")]):
        x=85+i*450
        color=GOLD if ms>=at else SUB
        line(d,x,372,x+380,372,color if ms>=at else EDGE,5)
        txt(d,x,420,f"{at/1000:.3f} s",34,color,MONO)
        txt(d,x,469,title,38,WHITE if ms>=at else SUB,BOLD,399)
        txt(d,x,522,sub,30,color,REG)
    for j,(policy,at,col) in enumerate([("Fixed timer",left,ALERT),("Queue-aware",budget,A)]):
        y=636+119*j
        txt(d,81,y,policy,44,col,BOLD)
        x=487
        width=800
        line(d,x,y,x+width,y,EDGE,9)
        play=x+width*at/budget
        line(d,x,y,x+width*min(ms,at)/budget,y,col,10)
        line(d,play,y-18,play,y+18,col,6)
        txt(d,play,y-42,f"{at/1000:.3f} s",27,SUB,MONO,166,"mm")
        status="Waiting" if ms>=old else "Processing"
        if j and ms>=notice:
            status="Hold" if ms<new else "No playback"
        elif not j and ms>=left:
            status="Stale weather"
        txt(d,1360,y,status,49,col if ms>=notice else WHITE,BOLD,470)
    note="Both policies wait 1.2 seconds once a message is ready."
    if ms>=notice: note="The queue sees a pending correction before the timer fires."
    if ms>=new: note="The replacement fails verification. Neither policy can deliver the final request."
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
    if key in ("setup","font","eligible"):
        path(d,key)
    elif key=="controls":
        checks(im,d)
    elif key=="accept":
        admissions(d)
    elif key in ("clock","replay"):
        clock_page(d,key,t-a)
    elif key=="end":
        credits(d)
    elif key in ("counts","cost"):
        counts(d,key)
    else:
        inputs(im,d,key,t-a)
    draw_caption(d,t,audio,LINES)
    if key=="replay" and start+left/500<=t<start+left/500+len(sound("bn:weather_0"))/SR:
        txt(d,960,988,"Original recording   /   Tell me today's weather.",42,WHITE,SEMI,1750,"mm")
    line(d,0,H-3,round(W*t/duration),H-3,A,6)
    return im

def poster():
    im=screen("BANGLA    /    ENGLISH")
    d=ImageDraw.Draw(im)
    inputs(im,d,"run",0)
    d.polygon([(92,956),(92,1024),(147,990)],fill=A)
    txt(d,178,989,"Qwen3   /   Two spellings, one queue",43,WHITE,BOLD)
    txt(d,1837,989,f"{int(duration//60)}:{round(duration%60):02}   /   English captions",33,SUB,SEMI,530,"rm")
    im.resize((1280,720),Image.Resampling.LANCZOS).save(D/"multi-preview.png")

def render():
    export()
    poster()
    if "--preview" in sys.argv:
        for k,(a,b,_,tagname) in enumerate(events):
            frame(round((a+b)/2*F)).resize((960,540)).save(WORK/f"multi{k:02}.png")
        return
    now=time.perf_counter()
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080",
        "-r",str(F),"-i","-","-i",str(WORK/(NAME+".wav")),"-c:v","libx264","-threads","5","-preset","veryfast",
        "-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",
        "-metadata","title=Cook or run? | Bengali, Qwen3 and the playback queue",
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
