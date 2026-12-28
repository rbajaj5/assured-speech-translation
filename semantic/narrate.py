"""Offline English narration only. All study audio is from the existing recordings."""
from videos import voice
from videos.voice import WORK, file

LINES={
    "open":"How many ways can you ask about the weather? Listen to this request from West Bengal.",
    "words":"Both answers ask about today's weather. Our old checker rejected the second one because it didn't include the word tell.",
    "setup":"We ran the same twelve recordings through a new check. Three English versions must support each other, even when their wording differs.",
    "rule":"The model checks each pair in both directions. We also compare numbers, units, time and negation separately.",
    "controls":"The combined check accepted ten paraphrases and blocked fourteen changed meanings in a small, hand written test. Let's see how it handles real speech.",
    "sugar":"Here's an instruction from Bangladesh. Listen for the ingredient.",
    "rice":"The speaker said sugar. The second translator added rice. The old check let that through. The new one caught it.",
    "mistake":"But watch this next example.",
    "icing":"The model treated a statement about icing sugar as an instruction to add it. A high score can still be wrong.",
    "coat":"Back to the weather. Imagine the speaker changes the request to this.",
    "pair":"With the spelling key, only the Bangla version cleared both requests. The second translator wrote renkot, but the direct English audio said raincoat.",
    "clock":"Now listen for which request each policy selects. You'll hear the original Bengali clips. The clock runs at half speed.",
    "tick":"The notice arrives before the fixed timer plays the old request.",
    "outcome":"The queue played the revised question, just over three seconds later. Could it repeat that advantage across the experiment?",
    "gains":"With Bangla and the key, the queue turned a hundred and ninety stale plays into final matches. Nine more became silence.",
    "other":"None of the other three settings gained final matches. The alternate spelling passed the forecast, but not the raincoat question.",
    "fragile":"Every gain depended on one borderline word. Raising the threshold from point seven to point nine blocked the raincoat question. The gain disappeared.",
    "timing":"Using measured processing times changed the size of the gain. Losing every replacement message erased it.",
    "end":"The queue can wait for a better message only if one passes the language check and arrives in time. Bilingual listeners should judge the borderline cases."
}
voice.LINES=LINES
if __name__=="__main__":
    voice.main()
