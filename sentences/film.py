"""Render a human-speech listening comparison from verified model results."""
import sys
import math
import time
import subprocess
from analyze import read
from sentences.narrate import WORK, LINES, file
from sentences.prepare import ROOT
from regional.replay import tape, scalar, DELTA
from videos.layout import *
from videos.mix import draw_wave, read_audio, export_track, draw_caption

D = Path("videos")
NAME = "bangla-sentences"
recordings = ROOT/"run"
clips = {r["id"]:r for r in read(recordings/"source/results.json")}
result = read(ROOT/"matched/results.json")
rows = {r["id"]:r for r in result["cases"]}
stats=result["readback"]["summary"]["by_profile"]
strict=result["crosscheck"]["summary"]["by_profile"]
versions={v:(rows[k]["passes"]["crosscheck"],rows[k]["delivered_slots_ok"],*rows[k]["path_ms"])
          for v,k in enumerate(["weather_0","weather_1"])}
old,new,notice,issued=tape("weather",versions,8,"routine")[:4]
sample=tape("weather",versions,8,"routine")
state,left=scalar(sample,DELTA,False)
choice,right=scalar(sample,DELTA,True)
assert (state,choice,old,new,notice,issued,left,right)==(1,4,2051,5306,2454,2152,3251,6506)

def metrics(profile):
    return [tuple(profile["all"][a][k] for a in ("fixed","queue_wait"))
            for k in ("stale","final_slot_match","no_play","later_revised")]

assert metrics(stats["routine"])==[(959,188),(2423,2802),(1883,2275),(879,879)]
assert metrics(strict["routine"])==[(418,75),(963,1153),(4398,4551),(365,365)]
assert strict["routine"]["weather"]["queue_wait"]["final_slot_match"]-strict["routine"]["weather"]["fixed"]["final_slot_match"]==190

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

add("01   /   THE RECIPE","opening","bn:mix_1","spoons","method")
add("02   /   THE REVISION","context","bn:weather_0","bn:weather_1","clock")
start=events[-1][1]
cue(start+left/500,"bn:weather_0")
cue(start+right/500,"bn:weather_1")
events.append((start,start+19.5,"02   /   THE REVISION","replay"))
add("02   /   THE REVISION","after")
add("03   /   THE LANGUAGE CHECK","more","bn:cook_0","bn:cook_1","pond",
    "question","bn:query_1","answer")
add("04   /   THE TRADEOFF","totals","loose","strict","scope","end")
duration=events[-1][1]
frames=round(duration*F)
mix=np.zeros(frames*(SR//F))
for j,(a,b,name,s) in enumerate(audio):
    assert j==0 or a>audio[j-1][1]
    p=round(a*SR)
    mix[p:p+len(sound(name))]=sound(name)

def export():
    export_track(WORK,D,NAME,D/"sentence-timeline.json",audio,mix,LINES,audio_path)
    print("Duration",duration,"frames",frames,"audio events",len(audio))
    print([(round(a,2),key) for a,b,_,key in events])

def screen(section):
    return bg(section,"RECORDED SPEECH   /   SIMULATED TIMING")

def heading(d,title,note):
    txt(d,79,199,title,73,WHITE,BOLD,1750)
    txt(d,82,297,note,37,SUB,REG,1752)

def source_view(im,d,key,local):
    item={"opening":"mix_1","spoons":"mix_1","context":"weather_0","more":"cook_0",
          "pond":"cook_1","question":"query_1","answer":"query_1"}.get(key,key.split(":")[-1])
    clip=clips[item]
    color=A if clip["origin"]["region"]=="Bangladesh" else B
    title={"mix_1":"How much honey?","weather_0":"The first request","weather_1":"The replacement",
           "cook_0":"Listen for the ingredient","cook_1":"How many minutes?","query_1":"Is it still a question?"}[item]
    heading(d,title,clip["origin"]["region"]+"    /    "+clip["origin"]["dataset"]+"    /    Full recording")
    size=78
    while bengali(clip["source"],size).width>1710:
        size-=2
    bn(im,88,413,clip["source"],size,color,1750)
    txt(d,85,536,clip["gloss"],50,WHITE,SEMI,1710)
    line(d,82,609,1834,609)
    if key in ("spoons","pond","answer"):
        for i,(stage,out) in enumerate(zip(("Direct translation","Separate path"),rows[item]["texts"][::2])):
            txt(d,85,686+110*i,stage,35,SUB)
            txt(d,485,686+110*i,out,43,WHITE if i==0 else GOLD,SEMI,1310)
        txt(d,83,864,"Decision: hold for review",32,ALERT,BOLD)
    else:
        name="bn:"+item
        progress=min(1,max(0,(local-.2)*SR/len(sound(name)))) if key==name else 0
        draw_wave(d,peaks(name,218),88,739,1744,160,color,progress)
        txt(d,86,856,"Bengali source    /    "+format(clip["duration"],".2f")+" s",30,SUB,REG)

def method(d):
    heading(d,"Can the English go out?","12 Bengali sentences   /   6 from each collection   /   Two paths for every recording")
    for i,(idx,title,note) in enumerate([
        ("A","Speech to speech","SeamlessM4T produces English text and audio. Whisper reads the audio back."),
        ("B","Second translation","Bengali speech recognition feeds a separate text translator."),
        ("C","Playback decision","Check key details, then look for a newer message in the queue.")]):
        y=405+i*170
        line(d,83,y-42,1834,y-42)
        txt(d,90,y+26,idx,73,(A,B,GOLD)[i],BOLD)
        txt(d,224,y,title,45,WHITE,BOLD)
        txt(d,224,y+66,note,35,SUB,REG,1580)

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

def score_page(d,key):
    stronger=key in ("strict","scope")
    values=metrics((strict if stronger else stats)["routine"])
    title="Requiring a second translation" if stronger else "Checking the English audio readback"
    heading(d,title,"6,144 matched schedules    /    12 sentences reused    /    Both players wait 1.2 s")
    txt(d,611,391,"Fixed wait",35,B,BOLD)
    txt(d,1252,391,"Queue-aware",35,A,BOLD)
    for i,(label,(a,b)) in enumerate(zip(["Already stale","Final intent matched","No playback","Revised after play"],values)):
        y=481+i*95
        txt(d,80,y,label,40,WHITE if i<3 else SUB,SEMI)
        for x,n,c in ((614,a,B),(1253,b,A)):
            line(d,x,y,x+430,y,EDGE,22)
            if n:
                line(d,x,y,x+430*n/6144,y,c,22)
            txt(d,x+560,y,f"{n:,}",44,c,MONO,124,"rm")
    note={"totals":"A final match checks selected details, not the full meaning of the sentence.",
          "loose":"771 fewer stale plays. 379 more final matches. 392 more silent outcomes.",
          "strict":"343 fewer stale plays. 190 more final matches. 153 more silent outcomes.",
          "scope":"All 190 extra matches came from the weather requests. No regional ranking is possible."}[key]
    txt(d,80,858,note,35,GOLD,SEMI,1740)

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
    if key=="method":
        method(d)
    elif key=="end":
        credits(d)
    elif key in ("clock","replay","after"):
        clock_page(d,key,t-a)
    elif key in ("totals","loose","strict","scope"):
        score_page(d,key)
    else:
        source_view(im,d,key,t-a)
    draw_caption(d,t,audio,LINES)
    line(d,0,H-3,round(W*t/duration),H-3,A,6)
    return im

def poster():
    im=screen("BANGLA    /    ENGLISH")
    d=ImageDraw.Draw(im)
    txt(d,77,224,"Can the translation wait?",99,WHITE,BOLD)
    txt(d,81,345,"Full sentences from Bangladesh and West Bengal.",48,SUB,REG)
    for i,(letter,region,col) in enumerate([("A","Bangladesh",A),("B","West Bengal",B)]):
        x=85+900*i
        line(d,x,445,x+820,445,EDGE)
        txt(d,x,511,region,41,col,BOLD)
        k=["cook_0","weather_1"][i]
        bn(im,x,635,clips[k]["source"],48,WHITE,810)
        draw_wave(d,peaks("bn:"+k,99),x,805,792,108,col,1)
    d.polygon([(92,956),(92,1024),(147,990)],fill=A)
    txt(d,178,989,"Watch the queue-aware comparison",43,WHITE,BOLD)
    txt(d,1837,989,f"{int(duration//60)}:{round(duration%60):02}   /   English captions",33,SUB,SEMI,530,"rm")
    im.resize((1280,720),Image.Resampling.LANCZOS).save(D/"sentences-preview.png")

def render():
    export()
    poster()
    if "--preview" in sys.argv:
        for k,(a,b,_,tagname) in enumerate(events):
            frame(round((a+b)/2*F)).resize((960,540)).save(WORK/f"sent{k:02}.png")
        return
    now=time.perf_counter()
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080",
        "-r",str(F),"-i","-","-i",str(WORK/(NAME+".wav")),"-c:v","libx264","-threads","5","-preset","veryfast",
        "-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",
        "-metadata","title=Can the translation wait? | Bengali voices and queue-aware translation",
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
