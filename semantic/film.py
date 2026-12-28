"""Render a human-speech listening comparison from verified model results."""
import sys
import math
import time
import subprocess
from analyze import read
from .narrate import WORK, LINES, file
from sentences.prepare import ROOT as PREV
from .replay import ROOT
from multiscript.protocol import ARMS
from regional.replay import tape,scalar,DELTA
from videos.layout import *
from videos.mix import draw_wave, read_audio, export_track, draw_caption

D = Path("videos")
NAME = "bangla-semantic"
recordings = PREV/"run"
clips = {r["id"]:r for r in read(recordings/"source/results.json")}
result = read(ROOT/"matched/results.json")
data={(r["source"],r["id"],r["arm"]):r for r in read(ROOT/"run/outputs.json")}
results=result["experiments"]
active=results["asr"]
nli={(r["source"],r["id"],r["arm"]):r for r in read(ROOT/"nli/scores.json")}
def check(k,arm="bangla"):
    return nli["asr",k,arm]

def numbers(arm,pol,mode="asr",scene="routine"):
    counts=results[mode][arm]["summary"]["by_profile"][scene]["all"][pol]
    return [counts[k] for k in ("stale","final_slot_match","no_play","later_revised")]

assert numbers("bangla_key","fixed")==[246,525,5120,253]
assert numbers("bangla_key","queue_wait")==[47,715,5129,253]
assert active["bangla_key"]["changes"]=={"stale to final_slot_match":190,"stale to no_play":9}
assert sum(c["expected"] for c in result["controls"])==10 and len(result["controls"])==24
assert all(c["expected"]==c["accepted"] for c in result["controls"])
versions={int(c["id"][-1]):(c["eligible"],c["delivered_slots_ok"],*c["path_ms"])
          for c in active["bangla_key"]["cases"] if c["id"].startswith("weather_")}
sample=tape("weather",versions,8,"routine")
old,new,notice,issued,budget=sample[:5]
state,left=scalar(sample,DELTA,False)
choice,right=scalar(sample,DELTA,True)
assert (state,choice,old,new,notice,issued,left,right)==(1,4,2051,5306,2454,2152,3251,6506)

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

add("01   /   SAME MEANING?","open","bn:weather_0","words","setup","rule","controls")
add("02   /   A DIFFERENT ACTION","sugar","bn:cook_0","rice","mistake","bn:mix_0","icing")
add("03   /   THE UPDATE","coat","bn:weather_1","pair","clock")
start=events[-1][1]
tick=cue(start+.15,"tick")
assert tick<left/500-.4
cue(start+left/500,"bn:weather_0")
cue(start+right/500,"bn:weather_1")
events.append((start,start+19.75,"03   /   THE UPDATE","replay"))
add("04   /   CORRECT PLAYBACK","outcome","gains","other","fragile","timing","end")
duration=events[-1][1]
frames=round(duration*F)
mix=np.zeros(frames*(SR//F))
for j,(a,b,name,s) in enumerate(audio):
    assert j==0 or a>audio[j-1][1]
    p=round(a*SR)
    mix[p:p+len(sound(name))]=sound(name)

def export():
    export_track(WORK,D,NAME,D/"semantic-timeline.json",audio,mix,LINES,audio_path)
    print("Duration",duration,"frames",frames,"audio events",len(audio))
    print([(round(a,2),key) for a,b,_,key in events])

def screen(section):
    return bg(section,"RECORDED SPEECH   /   SIMULATED TIMING")

def heading(d,title,note):
    txt(d,79,199,title,73,WHITE,BOLD,1750)
    txt(d,82,297,note,37,SUB,REG,1752)

def inputs(im,d,key,local):
    k=next(clip for clip,keys in {
        "weather_0":("open","bn:weather_0","words"),
        "weather_1":("coat","bn:weather_1","pair"),
        "cook_0":("sugar","bn:cook_0","rice"),
        "mix_0":("mistake","bn:mix_0","icing")
    }.items() if key in keys)
    title={"weather_0":"Would you accept both?", "weather_1":"Can the correction play?",
           "cook_0":"Where did the rice come from?", "mix_0":"A statement or a request?"}[k]
    row=clips[k]
    keyed=k=="weather_1"
    heading(d,title,row["origin"]["region"]+"    /    Recognized speech    /    "+("With spelling key" if keyed else "No key"))
    for i,(arm,col,label) in enumerate([("bangla",A,"Bangla script"),("raw",B,"Hypothetical Perso-Arabic spelling")]):
        x=85+i*895
        value=data["asr",k,arm+("_key" if keyed else "")]
        audit=check(k,value["arm"])
        line(d,x,355,x+830,355)
        txt(d,x,405,label,36,col,BOLD)
        if i==0:
            bn(im,x,499,value["input"],45,col,840)
        else:
            rtl(im,x+828,497,value["input"],50,col)
        if key in ("words","pair","rice","icing"):
            txt(d,x,614,value["output"],40,WHITE,SEMI,821)
            verdict="PASS" if audit["accepted"] else "HOLD"
            color=A if audit["accepted"] else ALERT
            p=min(audit["entailment"])
            line(d,x,699,x+800,699,EDGE,10)
            line(d,x,699,x+800*p,699,color,10)
            line(d,x+560,679,x+560,717,WHITE,3)
            label=f"{p:.3f}" if p>=.001 else "<0.001"
            txt(d,x,759,f"{verdict}    {label}",34,color,MONO)
            txt(d,x+560,759,"0.70",29,SUB,MONO,150,"mm")
        else:
            name="bn:"+k
            f=max(0,min(1,(local-.2)*SR/len(sound(name)))) if key==name else 0
            draw_wave(d,peaks(name,101),x,675,808,120,col,f)
    txt(d,85,848,"Direct English:  "+check(k)["texts"][0],40,GOLD,SEMI)

def method(d,key):
    title,sub,items,note={
        "setup":("Three versions of one message","12 Bengali recordings   /   Six from each collection   /   RTX 5070 Ti Laptop GPU",[
          ("Direct","Speech translator produces an English candidate."),
          ("Readback","A recognizer writes down what the English audio says."),
          ("Text check","Qwen3 translates the Bengali text in each spelling.")],
          "The spelling key pairs 72 words with alternate spellings. It gives no English answers."),
        "rule":("Does each version imply the others?","Three pairs, tested both ways   /   Keep the lowest of six DeBERTa scores",[
          ("1   Meaning","All six scores must reach 0.70. No reference answer is provided."),
          ("2   Details","Numbers, units, time words and negation must agree."),
          ("3   Timing","Check for a newer request before the English audio plays.")],
          "Scores measure agreement between texts. They are not probabilities of correct translation."),
        "controls":("A small check before playback","24 constructed English pairs   /   Not the Bengali recordings",[
          ("10 / 10 accepted","Paraphrases, including a weather question without “tell”"),
          ("14 / 14 blocked","Changes in action, quantity, timing, scope or other details"),
          ("Unit check","“Two spoons” and “two teaspoons” scored 0.997 but differ in units.")],
          "These examples test specific failure modes. They do not estimate real-world accuracy."),
    }[key]
    heading(d,title,sub)
    for i,(a,b) in enumerate(items):
        y=427+i*142
        line(d,82,y-59,1836,y-59)
        txt(d,85,y,a,40,(A,B,GOLD)[i],BOLD,386)
        txt(d,506,y,b,38,WHITE,REG,1322)
    txt(d,83,851,note,36,GOLD,SEMI)

def outcome(d,key):
    if key=="outcome":
        heading(d,"A correct update costs time","Weather replay 8   /   Bangla + key   /   Both wait 1.2 s after an eligible message")
        for y,label,desc,color in [(434,"Fixed timer","3.251 s     Forecast request is already stale.",ALERT),
                                    (579,"Queue-aware","6.506 s     Raincoat question is current.",A),
                                    (724,"Difference","+3.255 s   The listener waits for the update.",GOLD)]:
            line(d,85,y-62,1835,y-62)
            txt(d,85,y,label,42,color,BOLD)
            txt(d,570,y,desc,43,WHITE,SEMI,1240)
        txt(d,85,852,"One simulated revision, not a recorded conversation.",36,SUB)
        return
    if key=="gains":
        heading(d,"Where did 199 stale plays go?","Bangla + key   /   Fixed timer → queue-aware   /   6,144 matched schedules")
        for i,(label,x,y,col) in enumerate([("Stale",246,47,ALERT),("Final match",525,715,A),("No playback",5120,5129,GOLD),("Revised later",253,253,SUB)]):
            yp=410+i*107
            line(d,85,yp-51,1830,yp-51)
            txt(d,85,yp,label,39,col,BOLD)
            txt(d,923,yp,f"{x:,}  →  {y:,}",44,WHITE,SEMI,445,"rm")
            txt(d,1052,yp,f"{y-x:+}" if x!=y else "0",46,col,MONO)
            line(d,1287,yp,1287+abs(y-x)*2.6,yp,col,14)
        txt(d,85,853,"Final match: the direct text and audio readback match the last requested intent.",36,WHITE)
        return
    compare=key=="other"
    if compare:
        title="Only one setting gained final matches"
        sub="Same 6,144 simulated schedules per row   /   Same 12 recordings   /   0.70 threshold"
        entries=[(label,arm,"asr","routine") for label,arm in zip(
            ["Bangla","Alternate","Bangla + key","Alternate + key"],ARMS)]
        note="Only Bangla with the key passed both the weather request and the raincoat correction."
    else:
        title="The gain depends on one score" if key=="fragile" else "What if the correction never arrives?"
        sub="Bangla + key   /   6,144 schedules per row   /   Same 1.2 s wait for each policy"
        entries=[("Main test at 0.70","bangla_key","asr","routine"),
                 ("Stricter at 0.90","bangla_key","strict","routine"),
                 ("Measured processing","bangla_key","measured","routine"),
                 ("Replacement audio lost","bangla_key","asr","lost_payload")]
        note="Raincoat agreement: 0.748. The higher threshold rejects it." if key=="fragile" else "Losing the replacement audio still lets the queue block stale plays, but it adds no matches."
    heading(d,title,sub)
    for x,t in zip((933,1390,1825),("Timer matches","Queue matches","Change")):
        txt(d,x,397,t,33,SUB,SEMI,380,"rm")
    for i,(label,arm,mode,scene) in enumerate(entries):
        y=480+i*90
        line(d,85,y-44,1834,y-44)
        x1,x2=[numbers(arm,pol,mode,scene)[1] for pol in ("fixed","queue_wait")]
        txt(d,85,y,label,38,WHITE,BOLD,570)
        for x,val in zip((933,1390,1825),(x1,x2,f"+{x2-x1}" if x2!=x1 else "0")):
            txt(d,x,y,val,45,A if x1!=x2 else WHITE,MONO,338,"rm")
    txt(d,85,855,note,36,GOLD,SEMI)

def clock_page(d,key,local):
    ms=min(local*500,budget) if key=="replay" else 0
    heading(d,"A revision arrives","Weather replay 8   /   Bangla + key   /   Half-speed clock, original Bengali audio")
    txt(d,1838,202,f"{ms/1000:05.2f} s",54,A,MONO,320,"rm")
    for i,(at,title,sub) in enumerate([(old,"Original ready","Weather request"),(issued,"Change issued","Raincoat question"),
                                       (notice,"Notice arrives","Correction pending"),(new,"Update checked","Raincoat passed")]):
        x=85+i*450
        color=GOLD if ms>=at else SUB
        line(d,x,372,x+380,372,color if ms>=at else EDGE,5)
        txt(d,x,420,f"{at/1000:.3f} s",34,color,MONO)
        txt(d,x,469,title,38,WHITE if ms>=at else SUB,BOLD,399)
        txt(d,x,522,sub,30,color,REG)
    for j,(policy,at,col) in enumerate([("Fixed timer",left,ALERT),("Queue-aware",right,A)]):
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
            status="Hold" if ms<new else "Update ready" if ms<right else "Raincoat"
        elif not j and ms>=left:
            status="Stale weather"
        txt(d,1360,y,status,49,col if ms>=notice else WHITE,BOLD,470)
    note="Both policies wait 1.2 seconds once a message is ready."
    if ms>=notice: note="The queue sees a pending correction before the timer fires."
    if ms>=new: note="The updated question passed. Its own 1.2 s wait still applies."
    if ms>=right: note="The queue plays the revised request 3.255 seconds later than the timer."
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
    if key in ("setup","rule","controls"):
        method(d,key)
    elif key in ("clock","replay"):
        clock_page(d,key,t-a)
    elif key=="end":
        credits(d)
    elif key in ("outcome","gains","other","fragile","timing"):
        outcome(d,key)
    else:
        inputs(im,d,key,t-a)
    draw_caption(d,t,audio,LINES)
    if key=="replay":
        for when,k in [(left,"weather_0"),(right,"weather_1")]:
            if when/500<=t-a<when/500+len(sound("bn:"+k))/SR:
                txt(d,960,988,"Original recording   /   "+clips[k]["gloss"],42,WHITE,SEMI,1750,"mm")
    line(d,0,H-3,round(W*t/duration),H-3,A,6)
    return im

def poster():
    im=screen("BANGLA    /    ENGLISH")
    d=ImageDraw.Draw(im)
    inputs(im,d,"words",0)
    d.polygon([(92,956),(92,1024),(147,990)],fill=A)
    txt(d,178,989,"Can the queue deliver a correction?",43,WHITE,BOLD)
    txt(d,1837,989,f"{int(duration//60)}:{round(duration%60):02}   /   English captions",33,SUB,SEMI,530,"rm")
    im.resize((1280,720),Image.Resampling.LANCZOS).save(D/"semantic-preview.png")

def render():
    export()
    poster()
    if "--preview" in sys.argv:
        for k,(a,b,_,tagname) in enumerate(events):
            frame(round((a+b)/2*F)).resize((960,540)).save(WORK/f"semantic{k:02}.png")
        return
    now=time.perf_counter()
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080",
        "-r",str(F),"-i","-","-i",str(WORK/(NAME+".wav")),"-c:v","libx264","-threads","5","-preset","veryfast",
        "-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",
        "-metadata","title=Can the queue deliver a correction? | Semantic checks for Bengali speech",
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
