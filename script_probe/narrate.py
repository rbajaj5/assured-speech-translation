"""Synthesize only English commentary. Bangla stays recorded speech."""
from videos import voice
from videos.voice import WORK,file

LINES = {
 "opening":"Listen to this question from West Bengal. Is the speaker asking about a raincoat, or a rainbow?",
 "reveal":"The speaker asks about needing a raincoat today. Look what happened when the same recognizer output reached the text translator in two different spellings.",
 "font":"This is a hypothetical spelling in Perso-Arabic letters. Nastaliq is how we display those letters. The model reads characters, not the font.",
 "control":"We kept all twelve Bengali recordings, the English speech candidates, and the arrival times fixed. Only the text sent to a second translator changed.",
 "recipe":"Here is a full sentence from Bangladesh. Listen for the cooking time.",
 "fifteen":"Using the published transcript, the model kept the time range in both versions. But only the Bengali script gave a clear instruction to cook.",
 "restore":"A small dictionary can reverse our spelling exactly. Across twelve transcripts and twelve speech recognition outputs, that reproduced every original translation, including mistakes.",
 "marks":"Take away the vowel marks and two different Bengali spellings can collapse into one. Our dictionary refuses to guess. The raincoat question is one of those cases.",
 "first":"Now listen to a weather request. Imagine the raincoat question replaces it while the translation waits to play.",
 "compare":"Both players wait one point two seconds. With the text restored, the timer plays the old request. The queue sees a correction coming and waits for the raincoat question.",
 "stall":"With the raw spelling, neither request passes the language check. No queue rule can rescue a message that never gets admitted.",
 "results":"Across six thousand, one hundred and forty four simulated schedules, the original Bengali and the restored text gave the same results. Checking the queue cut stale plays from four hundred and eighteen to seventy five.",
 "cost":"That meant a hundred and ninety more final matches, but also a hundred and fifty three more silent outcomes. All the extra matches came from the two weather requests.",
 "empty":"The raw spelling produced zero stale plays because it produced zero plays of any kind. That is a service failure, not a safety win.",
 "limit":"This tests one translator configured for Bengali script. It doesn't compare communities or prove one writing system is better.",
 "end":"Check the spelling before translation, the meaning before release, and the queue before playback."
}
voice.LINES=LINES
if __name__=="__main__":
    voice.main()
