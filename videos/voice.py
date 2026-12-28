"""Synthesize only English commentary using local Kokoro. Never recreate study audio."""
import sys
import wave
import hashlib
from pathlib import Path

VOICE="af_heart"
RATE="1.0"
WORK=Path("verification/film")
LINES={
    "opening":"Imagine you're waiting for a water delivery. You hear fifteen liters. But the sender has already corrected that to fifty.",
    "question":"Could a translator catch the change before the wrong number plays?",
    "words":"First, listen for two Bengali words for water. Both sentences mean, the water will arrive in the morning.",
    "context":"One synthetic voice reads both scripts. We're changing the wording, not comparing accents or identifying speakers.",
    "outcomes":"Now listen to what the speech translator actually produced in English.",
    "miss":"The second version kept the morning, but lost the water. Our third agent checks whether the two translations and their audio readbacks agree on key details.",
    "pair":"In this case they disagree, so it holds the announcement. But even when both translations agree, a correction can still make them obsolete.",
    "volume":"Here are two announcements, first fifteen liters, then a correction to fifty. Listen for the change in quantity.",
    "setup":"Both versions passed the language checks. Now watch a single replay at half speed. Both players use the same one point two second wait.",
    "notice":"The notice arrives. The new recording isn't ready yet.",
    "after":"The timer played fifteen just fourteen milliseconds before the new clip was ready. The queue had already seen the notice, so it waited and played fifty.",
    "scope":"What happens if we change the timing? We replayed the same clips across six thousand, one hundred and forty four synthetic schedules.",
    "stale":"With a fixed wait, eleven hundred and forty messages were already stale when they played. Checking the queue cut that to a hundred and fifty one.",
    "balance":"The queue delivered five hundred and twenty more up-to-date messages with the expected details. But four hundred and sixty nine more schedules ended in silence.",
    "limit":"All the extra matches came from just two topics: liters and bottles. When every replacement recording was lost, the queue added no final matches at all.",
    "end":"So ask two separate questions. Did the translation preserve the meaning? And is this still the latest message? Listening tests with people from both communities come next."
}

def file(key):
    h=hashlib.sha256((VOICE+RATE+LINES[key]).encode()).hexdigest()[:10]
    return WORK/f"{key}-{h}.wav"

def main():
    sys.path.insert(0,"verification/voice")
    import numpy as np
    from kokoro_onnx import Kokoro
    engine=Kokoro(str(WORK/"kokoro-v1.0.onnx"),str(WORK/"voices-v1.0.bin"))
    WORK.mkdir(parents=True,exist_ok=True)
    for name,text in LINES.items():
        path=file(name)
        if path.exists() and path.stat().st_size>1000:
            continue
        samples,sr=engine.create(text,voice=VOICE,speed=float(RATE),lang="en-us")
        assert sr==24000 and len(samples)>sr and np.isfinite(samples).all()
        with wave.open(str(path),"wb") as w:
            w.setparams((1,2,sr,0,"NONE","not compressed"))
            w.writeframes((np.clip(samples,-1,1)*32767).astype("<i2").tobytes())
        print(name,len(samples)/sr,flush=True)

if __name__=="__main__":
    main()
