"""Local narration. Keep recorded Bengali examples unchanged."""
from videos import voice
from videos.voice import WORK, file

LINES={
    "open":"Listen to this cooking instruction from Bangladesh. How long should you cook?",
    "run":"Both translations kept fifteen to twenty minutes. But the one on the right tells you to run instead of cook.",
    "setup":"We used the same twelve Bengali recordings. Only the second translator saw the spelling change. This time it was a model that can read Persian.",
    "controls":"As a check, we gave it ordinary Persian and Urdu sentences. It translated both cooking times correctly. It missed both instructions about garlic.",
    "font":"Reading those letters is different from knowing our invented way of spelling Bengali. The model sees text. The calligraphy is just for us.",
    "hear":"Now listen to a speaker from West Bengal. For the rest of the experiment, we use the speech recognizer's text.",
    "tell":"Would you accept both of these? Our checker required the word tell. It rejected the question on the right.",
    "key":"We gave both sides the same seventy two word spelling key, with no English translations. Now the outputs agree.",
    "eligible":"Three checks must agree before playback: the direct translation, a readback of the English audio, and the second translator's answer.",
    "accept":"With the key, only the weather request passed on both sides. Without the key, our checker also accepted a sugar instruction that added rice.",
    "follow":"Imagine the weather request changes to this question about a raincoat.",
    "coat":"Neither spelling produced a clear raincoat translation with the key. The new request failed the check. What should happen to the old one?",
    "clock":"Both players wait one point two seconds. Listen for the original recording when the timer fires.",
    "tick":"The clock runs at half speed. The notice arrives before playback.",
    "veto":"The queue blocked the old request. The update failed the language check, so the listener got silence.",
    "counts":"Across six thousand one hundred forty four timing schedules, stale plays fell from a hundred and thirty six to twenty seven.",
    "cost":"Every one of those hundred and nine avoided plays became silence. The number of final matches stayed at four hundred and sixty two.",
    "rule":"In a separate test, we accepted the weather paraphrase. That alone changed the alternate spelling from zero passes to one, even without the key.",
    "end":"The queue can block a stale message. It cannot judge a paraphrase. That needs a better test, with bilingual listeners."
}

voice.LINES=LINES
if __name__=="__main__":
    voice.main()
