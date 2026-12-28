"""Draw the film's comparison and outcome views. Run from the repository root."""
import time
from film import *


def title(im,d,key,local):
    txt(d,80,238,"Which number should play?",93,WHITE,BOLD)
    txt(d,83,347,"A Bengali speech translation experiment",46,SUB,REG)
    line(d,84,453,1835,453)
    for i,(label,value,col) in enumerate([("First recording","15 liters",ALERT),("Corrected recording","50 liters",A)]):
        xx=92+i*893
        shown=i==0 or key!="opening" or local>3.55
        tag(d,xx,531,label,col if shown else SUB)
        txt(d,xx,655,value if shown else "Pending",127,col if shown else SUB,BOLD,750)
        waveform(d,f"en:volume_{i}_A",xx,802,764,99,col,1 if shown else 0)


def clock_view(d,key,local):
    ms=local*500 if key=="replay" else (-1 if key=="setup" else 8250)
    txt(d,80,196,"One correction, two players",69,WHITE,BOLD)
    txt(d,1840,202,f"{max(0,ms)/1000:05.2f} s",50,A,MONO,420,"rm")
    text="Half-speed clock   /   Original-speed audio   /   Both wait 1.2 s"
    if key=="after":
        text="The old clip played 14 ms before the replacement was ready."
    txt(d,82,276,text,36,SUB,REG)
    milestones=[(0,"Original","15 liters"),(issued,"Correction","50 liters"),
                (notice,"Notice","Received"),(tnew,"Replacement","Audio ready")]
    for i,(mark,s,w) in enumerate(milestones):
        xx=90+i*448
        active=ms>=mark
        line(d,xx,350,xx+401,350,A if active else EDGE,6)
        txt(d,xx,397,s,32,WHITE if active else SUB,BOLD)
        txt(d,xx,452,w if active else "Pending",36,A if active else SUB)
        txt(d,xx+400,399,f"{mark*.001:.3f} s",26,SUB,MONO,161,"rm")
    line(d,949,516,949,873,EDGE,2)
    for i,(label,at,col,value) in enumerate([("Fixed wait",left,ALERT,"15 liters"),
                                             ("Queue-aware wait",right,A,"50 liters")]):
        xx=88+897*i
        fired=ms>=at
        tag(d,xx,554,label,col)
        state="Waiting"
        go=0
        text2="Checking the recording"
        if i and ms>=notice:
            state="Hold 15"
            text2="A newer version is pending"
        if ms>=(tnew if i else told):
            state="Timer running"
            text2=("New clip ready" if i else "Old clip ready") + "   /   1.2 s wait"
        if fired:
            state=value
            text2=("CURRENT" if i else "STALE")+f"    /    Played at {at/1000:.3f} s"
            go=min(1,((ms-at)/500)/(len(sound(f"en:volume_{i}_A"))/SR))
        txt(d,xx,657,state,85,col if fired else WHITE,BOLD,805)
        txt(d,xx,759,text2,34,WHITE if fired else SUB,SEMI,823)
        waveform(d,f"en:volume_{i}_A",xx,841,789,76,col,go)
    if key=="replay" and (left<=ms<=left+795 or right<=ms<=right+890):
        idx=int(ms>=right)
        txt(d,960,988,("Queue-aware: " if idx else "Fixed wait: ")+
            cases[f"volume_{idx}_A"]["target"],46,WHITE,SEMI,1670,"mm")


def results(d,key,local):
    if key=="end":
        txt(d,80,219,"Two checks before playback",81,WHITE,BOLD)
        line(d,80,323,1840,323)
        for j,(k,head,body,cc) in enumerate([("01","Meaning","Did the item, amount and time survive translation?",B),
                                             ("02","Freshness","Is this still the latest version?",A)]):
            yy=434+j*191
            txt(d,81,yy,k,48,cc,MONO)
            txt(d,201,yy,head,56,cc,BOLD)
            txt(d,600,yy,body,43,WHITE,SEMI,1220)
        line(d,80,737,1840,737)
        txt(d,80,815,"Next: independent listening tests with both communities.",40,SUB)
        return
    if key=="limit":
        txt(d,80,203,"When the replacement never arrives",69,WHITE,BOLD)
        txt(d,80,287,"Stress test   /   All corrected audio lost   /   6,144 matched schedules",37,SUB,REG)
        for j,(category,cc,label) in enumerate([("fixed",B,"Fixed wait"),("queue_wait",A,"Queue-aware wait")]):
            xx=80+j*894
            r=lost[category]
            line(d,xx,367,xx+823,367,cc,5)
            tag(d,xx,424,label,cc)
            txt(d,xx,547,f"{r['final_slot_match']:,}",106,WHITE,BOLD)
            txt(d,xx+336,559,"final matches",42,WHITE)
            txt(d,xx,681,f"{r['no_play']:,} silent",49,GOLD)
        txt(d,84,836,"1,004 more silent schedules. No additional final matches.",43,WHITE,BOLD)
        return
    heading={"scope":"6,144 matched timing schedules","stale":"Fewer stale playbacks","balance":"What happened instead?"}[key]
    txt(d,80,203,heading,76,WHITE,BOLD)
    txt(d,80,293,"Routine simulation   /   24 synthetic inputs   /   Six topics   /   Same 1.2 s wait",36,SUB,REG)
    cols=["stale","final_slot_match","no_play","later_revised"]
    cc=[ALERT,A,GOLD,B]
    lab=["Stale at playback","Final slot match","No playback","Revised later"]
    for j,s in enumerate(lab):
        xx=594+j*317
        txt(d,xx,392,s,30,cc[j],BOLD,300)
    for i,(name,row) in enumerate([("Fixed wait",x),("Queue-aware wait",y)]):
        yy=491+i*154
        txt(d,80,yy,name,41,WHITE,BOLD,470)
        for j,c in enumerate(cols):
            xx=594+j*317
            val=row[c]
            txt(d,xx,yy,f"{val:,}",55,cc[j],BOLD)
            line(d,xx,yy+58,xx+265,yy+58,EDGE,12)
            frac=min(1,local/1.3) if key=="scope" else 1
            line(d,xx,yy+58,xx+265*val/4000*frac,yy+58,cc[j],12)
    line(d,80,766,1840,766)
    if key=="scope":
        txt(d,80,840,"Schedules reuse the same recordings. These are not independent listeners.",37,SUB)
    else:
        txt(d,80,840,"Change in count",36,SUB)
        for j,c in enumerate(cols):
            txt(d,594+j*317,840,f"{y[c]-x[c]:+,}" if y[c]!=x[c] else "0",50,cc[j],BOLD)


def frame(k):
    t=k/F
    a,b,section,key=next(item for item in events if item[0]<=t<item[1])
    local=t-a
    im=bg(section)
    d=ImageDraw.Draw(im)
    if key in ("opening","question"):
        title(im,d,key,local)
    elif key in ("setup","replay","after"):
        clock_view(d,key,local)
    elif key in ("scope","balance","limit","end","stale"):
        results(d,key,local)
    else:
        progress=max(0,min(1,(local-.19)*SR/len(sound(key))))
        pair_view(im,d,key,progress,t)
    caption(d,t)
    line(d,0,H-3,round(W*t/duration),H-3,A,6)
    return im

def poster():
    im=bg("BENGALI    /    ENGLISH")
    d=ImageDraw.Draw(im)
    txt(d,80,232,"Which number should play?",99,WHITE,BOLD)
    txt(d,81,367,"Two Bengali word choices. One late correction.",51,SUB,REG)
    line(d,80,451,1840,451)
    for i,(value,name,col) in enumerate([("15 liters","Fixed wait",ALERT),("50 liters","Queue-aware wait",A)]):
        xx=81+910*i
        tag(d,xx,526,name,col)
        txt(d,xx,650,value,133,col,BOLD,760)
        waveform(d,f"en:volume_{i}_A",xx,816,801,112,col,1)
    d.polygon([(90,954),(90,1025),(146,989)],fill=A)
    txt(d,186,989,"Watch the narrated comparison",44,WHITE,BOLD)
    txt(d,1837,989,f"{int(duration//60)}:{round(duration%60):02}   /   English captions",34,SUB,SEMI,580,"rm")
    im.resize((1280,720),Image.Resampling.LANCZOS).save(D/"preview.png")

def render():
    export()
    poster()
    if "--preview" in sys.argv:
        for k,(a,b,_,tagname) in enumerate(events):
            frame(round((a+b)/2*F)).resize((960,540)).save(WORK/f"prev{k:02}.png")
        return
    now=time.perf_counter()
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080",
        "-r",str(F),"-i","-","-i",str(WORK/(NAME+".wav")),"-c:v","libx264","-threads","5","-preset","veryfast",
        "-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",
        "-metadata","title=Which number should play? | Bengali speech and queue-aware translation",
        str(D/(NAME+".mp4"))],stdin=subprocess.PIPE)
    try:
        last=None
        for k in range(frames):
            t=k/F
            a,b,_,name=next(q for q in events if q[0]<=t<q[1])
            # Static frames stay byte-identical within each narration cue.
            state=(name,round(t*F) if name=="replay" or ":" in name or name=="scope" and t-a<1.4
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
