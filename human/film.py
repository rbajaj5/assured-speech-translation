"""Render a human-speech listening comparison from verified model results."""
import sys
import math
import time
import subprocess
from analyze import read
from human.narrate import WORK, LINES, file
from human.replay import ROOT, evidence
from regional.replay import tape, scalar, DELTA
from videos.layout import *
from videos.mix import draw_wave, read_audio, export_track, draw_caption

D = Path("videos")
NAME = "bangla-human"
recordings = ROOT/"recordings"
clips = {r["id"]:r for r in read(recordings/"source/results.json")}
result = read(ROOT/"matched/results.json")
rows = {r["id"]:r for r in result["cases"]}
stats = result["slot"]["summary"]["by_profile"]
strict = result["strict"]["summary"]["by_profile"]
_, pairs = evidence(recordings)
versions = {v:(all(rows[r["id"]]["slot_pass"] for r in pairs["date",v]),True,
          *[round(r["translate_ms"]+r["readback_ms"]) for r in pairs["date",v]]) for v in (0,1)}
# A selected example with a correction notice inside the wait, before its payload.
sample = tape("date",versions,34,"routine")
old,new,notice,issued = sample[:4]
state,left = scalar(sample,DELTA,False)
choice,right = scalar(sample,DELTA,True)
assert (state,choice,old,new,notice,issued,left,right)==(1,4,1635,4153,1809,1391,2835,5353)

def metrics(profile):
    return [tuple(profile["all"][a][k] for a in ("fixed","queue_wait"))
            for k in ("stale","final_slot_match","no_play","later_revised")]

assert metrics(stats["routine"])==[(467,96),(1021,1377),(0,15),(560,560)]
assert metrics(strict["routine"])[:3]==[(365,76),(985,1160),(291,405)]
assert metrics(stats["lost_payload"])[:3]==[(482,102),(1006,1006),(0,380)]
assert rows["water_0_A"]["heard"]=="Walter."
assert rows["city_0_B"]["target"]=="London is the capital of England."

def audio_path(key):
    if key in LINES:
        return file(key)
    return Path("human/recordings/source/inputs")/(key.split(":")[-1]+".wav")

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
        label=f'[{row["origin"]["region"]}] {row["label"]} / {row["reference"]}'
    audio.append((start,start+seconds,key,label))
    return seconds

def add(section,*keys):
    for key in keys:
        a=events[-1][1] if events else 0
        length=cue(a+.2,key)
        gap=1.7 if key=="credits" else (.65 if ":" in key else .42)
        events.append((a,math.ceil((a+.2+length+gap)*F)/F,section,key))

add("01   /   LISTEN","listen","bn:date_0_A","bn:date_0_B","why",
    "source","bn:date_1_A","bn:date_1_B","check")
add("02   /   TWO PLAYERS","clock")
start=events[-1][1]
cue(start+left/500,"bn:date_0_A")
cue(start+right/500,"bn:date_1_A")
events.append((start,start+13.5,"02   /   TWO PLAYERS","replay"))
add("02   /   TWO PLAYERS","timed")
add("03   /   LANGUAGE CHECK","city","bn:city_0_A","bn:city_0_B","extra",
    "second","bn:city_1_A","bn:city_1_B")
add("04   /   TIMING TEST","sample","count","cost","strict","lost")
add("05   /   LISTEN AGAIN","water","bn:water_0_A","bn:water_0_B","limit","credits")
duration=events[-1][1]
frames=round(duration*F)
mix=np.zeros(frames*(SR//F))
for j,(a,b,name,s) in enumerate(audio):
    assert j==0 or a>audio[j-1][1]
    p=round(a*SR)
    mix[p:p+len(sound(name))]=sound(name)

def export():
    export_track(WORK,D,NAME,D/"human-timeline.json",audio,mix,LINES,audio_path)
    print("Duration",duration,"frames",frames,"audio events",len(audio))
    print([(round(a,2),key) for a,b,_,key in events])

def screen(section):
    return bg(section,"RECORDED SPEECH   /   SIMULATED TIMING")

def heading(d,title,note):
    txt(d,79,199,title,73,WHITE,BOLD,1750)
    txt(d,82,297,note,37,SUB,REG,1752)

def source_page(im,d,key,local):
    if key.startswith("bn:"):
        pair=key[3:-2]
    elif key in ("listen","why"):
        pair="date_0"
    elif key in ("source","check"):
        pair="date_1"
    elif key in ("city","extra"):
        pair="city_0"
    elif key=="second":
        pair="city_1"
    else:
        pair="water_0"
    titles={
        "date_0":("What date did you hear?","The same calendar date, recorded in two different speech collections."),
        "date_1":("The date changes","Fictional calendar update    /    Two new excerpts from the same collections."),
        "city_0":("Did the translator add anything?","The speakers name a city. Compare their words with the English model text."),
        "city_1":("The other city","Both English outputs contain the second city name."),
        "water_0":("Two ways to say water","A word and a longer phrase, not equivalent messages. Excluded from the queue test.")}
    heading(d,*titles[pair])
    for i,(letter,col,region,corpus) in enumerate([("A",A,"Bangladesh","OpenSLR 53"),("B",B,"West Bengal","IndicVoices-R")]):
        y=363+i*218
        k=pair+"_"+letter
        name="bn:"+k
        active=name==key
        row=clips[k]
        if active:
            d.rectangle((80,y,1840,y+199),fill="#17333d")
        line(d,82,y+2,82,y+195,col,6)
        txt(d,120,y+56,region,43,col,BOLD)
        txt(d,121,y+128,corpus,30,SUB,REG)
        bn(im,525,y+54,row["label"],54,WHITE,920)
        txt(d,1807,y+55,row["reference"],37,WHITE,SEMI,660,"rm")
        if key in ("extra","check","limit"):
            text=rows[k]["target"]
            if key=="limit" and not i:
                text+="     /     Audio readback: "+rows[k]["heard"]
            txt(d,525,y+142,"Model text:   "+text,36,GOLD if key!="check" else col,SEMI,1270)
        else:
            fill=(local-.2)*SR/len(sound(key)) if active else float(key.endswith("_B") or key=="why")
            draw_wave(d,peaks(name,158),525,y+143,1264,75,col,min(1,max(0,fill)))
    note={"date_0":"Original date   /   January 26","date_1":"New date   /   February 14",
          "city_0":"Listen for a single name.","city_1":"One pair for London, one pair for Dubai.",
          "water_0":"Listen for pani in A and jol in B."}[pair]
    note={"why":"A correct date can still be the wrong one to play.",
          "check":"Both English texts and both audio readbacks agree on February 14.",
          "extra":"City-name check: pass      /      Stricter wording check: hold",
          "limit":"A readback mismatch does not tell us which model was wrong."}.get(key,note)
    txt(d,80,852,note,37,GOLD if key in ("extra","limit") else WHITE,SEMI,1740)

def clock_page(d,key,local):
    ms=local*500 if key=="replay" else (0 if key=="clock" else 6750)
    heading(d,"One date change, two players","Both wait 1.2 s. The clock runs at half speed. Bengali source clips play at normal speed.")
    txt(d,1838,202,f"{ms/1000:05.2f} s",54,A,MONO,320,"rm")
    for i,(event,title,sub) in enumerate([(issued,"Change issued","14 February"),(old,"Original ready","26 January"),
                                          (notice,"Notice arrives","Correction pending"),(new,"Update ready","14 February")]):
        x=85+i*450
        color=GOLD if ms>=event else SUB
        line(d,x,372,x+380,372,color if ms>=event else EDGE,5)
        txt(d,x,420,f"{event/1000:.3f} s",34,color,MONO)
        txt(d,x,469,title,38,WHITE if ms>=event else SUB,BOLD)
        txt(d,x,522,sub,30,color,REG)
    for j,(policy,at,val,col) in enumerate([("Fixed wait",left,"January 26",ALERT),("Queue-aware",right,"February 14",A)]):
        y=630+118*j
        txt(d,81,y,policy,44,col,BOLD)
        x=492
        width=800
        line(d,x,y,x+width,y,EDGE,9)
        play=x+width*at/6750
        line(d,x,y,x+width*min(ms,at)/6750,y,col,10)
        line(d,play,y-18,play,y+18,col,6)
        txt(d,play,y-42,f"{at/1000:.3f} s",27,SUB,MONO,166,"mm")
        status="Waiting" if ms>=old else "Processing"
        if j and ms>=notice:
            status="Holding" if ms<new else "New date ready"
        if ms>=at:
            status=val
        txt(d,1360,y,status,50,col if ms>=at else WHITE,BOLD,470)
    note="Routine date replay 34   /   Original source audio from Bangladesh"
    if ms>=notice:
        note="The queue knows a correction is pending." if ms<new else "The replacement is ready. Its own 1.2 s wait still applies."
    if ms>=right:
        note=f"The queue plays the new date {(right-left)/1000:.3f} s later than the fixed timer plays the stale date."
    txt(d,80,857,note,36,GOLD,SEMI)

def score_page(d,key):
    values=metrics(strict["routine"] if key=="strict" else stats["lost_payload" if key=="lost" else "routine"])
    title={"strict":"What if we reject extra wording?","lost":"What if the new audio never arrives?"}.get(key,"What changed across 2,048 schedules?")
    mode="Stricter wording" if key=="strict" else "Date or city name only"
    heading(d,title,f"{mode}    /    1,024 date schedules + 1,024 city schedules    /    Counts per policy")
    txt(d,611,391,"Fixed wait",35,B,BOLD)
    txt(d,1252,391,"Queue-aware",35,A,BOLD)
    for i,(label,(a,b)) in enumerate(zip(["Already stale","Final value matched","No playback","Revised after play"],values)):
        y=481+i*95
        txt(d,80,y,label,40,WHITE if i<3 else SUB,SEMI)
        for x,n,c in ((614,a,B),(1253,b,A)):
            line(d,x,y,x+430,y,EDGE,22)
            if n:
                line(d,x,y,x+430*n/2048,y,c,22)
            txt(d,x+560,y,f"{n:,}",44,c,MONO,124,"rm")
    note={"sample":"8 source clips reused across all schedules. These are not independent speech samples.",
          "count":"371 fewer messages were already out of date when playback started.",
          "cost":"356 more final matches, but 15 more silent outcomes.",
          "strict":"289 fewer stale playbacks. 175 more final matches. 114 more silent outcomes.",
          "lost":"380 fewer stale playbacks. 380 more silent outcomes. No additional final matches."}[key]
    txt(d,80,858,note,36,GOLD,SEMI)

def credits(d):
    heading(d,"Two checks before playback","Did the translation preserve the message? Is it still the latest version?")
    for i,(title,detail) in enumerate([
        ("Bangladesh   /   Google, Inc. (2016–18)","OpenSLR 53   ·   Kjartansson et al.   ·   CC BY-SA 4.0"),
        ("West Bengal   /   AI4Bharat","IndicVoices-R   ·   SPRINGLab Bengali mirror   ·   CC BY 4.0"),
        ("Narration   /   Kokoro","Human excerpts trimmed, resampled and leveled. Film: CC BY-SA 4.0.")]):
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
    if key=="credits":
        credits(d)
    elif key in ("clock","replay","timed"):
        clock_page(d,key,t-a)
    elif key in ("sample","count","cost","strict","lost"):
        score_page(d,key)
    else:
        source_page(im,d,key,t-a)
    draw_caption(d,t,audio,LINES)
    line(d,0,H-3,round(W*t/duration),H-3,A,6)
    return im

def poster():
    im=screen("BANGLA    /    ENGLISH")
    d=ImageDraw.Draw(im)
    txt(d,77,224,"Which date should play?",99,WHITE,BOLD)
    txt(d,81,345,"Listen to Bengali speakers from Bangladesh and West Bengal.",48,SUB,REG)
    for i,(letter,region,col) in enumerate([("A","Bangladesh",A),("B","West Bengal",B)]):
        x=85+900*i
        line(d,x,445,x+820,445,EDGE)
        txt(d,x,511,region,41,col,BOLD)
        k=f"date_0_{letter}"
        bn(im,x,635,clips[k]["label"],84,WHITE,810)
        draw_wave(d,peaks("bn:"+k,99),x,805,792,108,col,1)
    d.polygon([(92,956),(92,1024),(147,990)],fill=A)
    txt(d,178,989,"Watch the queue-aware comparison",43,WHITE,BOLD)
    txt(d,1837,989,f"{int(duration//60)}:{round(duration%60):02}   /   English captions",33,SUB,SEMI,530,"rm")
    im.resize((1280,720),Image.Resampling.LANCZOS).save(D/"human-preview.png")

def render():
    export()
    poster()
    if "--preview" in sys.argv:
        for k,(a,b,_,tagname) in enumerate(events):
            frame(round((a+b)/2*F)).resize((960,540)).save(WORK/f"human{k:02}.png")
        return
    now=time.perf_counter()
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080",
        "-r",str(F),"-i","-","-i",str(WORK/(NAME+".wav")),"-c:v","libx264","-threads","5","-preset","veryfast",
        "-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",
        "-metadata","title=Which date should play? | Bengali voices and queue-aware translation",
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
