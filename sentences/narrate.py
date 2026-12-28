"""English narration only. The Bangla WAVs are uncut corpus utterances."""
from videos import voice
from videos.voice import WORK,file

LINES = {
    "opening":"How much honey goes into the milk? Listen to a full sentence recorded in Bangladesh.",
    "spoons":"The speaker says two spoonfuls. One model specified teaspoons. The other said tablespoons. No amount of waiting can settle that disagreement.",
    "method":"We tested twelve recorded sentences. For each one, a direct speech translator produced English audio. We checked its readback, then asked whether a separate transcription and translation agreed.",
    "context":"Now listen to two recordings from West Bengal. Imagine the first request is replaced by the second. These people weren't speaking to each other.",
    "clock":"Both messages passed both checks. Each player waits one point two seconds. Only one can see a pending correction. You'll hear the original Bengali for each choice.",
    "after":"The timer chose the weather report. The queue saw a change was coming, so it waited and chose the raincoat question instead.",
    "more":"Back in Bangladesh, listen for the ingredient in the first instruction, then the cooking time in the second.",
    "pond":"The direct translation got the time range. The second path lost the fifteen and introduced a pond. Requiring agreement blocked even the usable translation.",
    "question":"A different problem shows up in this question from West Bengal.",
    "answer":"The speaker asks what time the alarm is set for. The translator turned that into a statement. We checked for a question, so the message was held.",
    "totals":"We reused twelve sentences across six thousand, one hundred and forty four simulated schedules. The first check compares English text with the translated audio readback.",
    "loose":"Checking the queue prevented seven hundred and seventy one stale plays. Only three hundred and seventy nine became additional final matches. The rest became silence.",
    "strict":"Now require both translation paths to agree. The queue cut stale plays from four hundred and eighteen to seventy five. But nearly three quarters of the schedules ended in silence.",
    "scope":"All one hundred and ninety extra matches came from the two weather requests. No cooking sentence passed the stricter check. The tasks differ, so we can't rank regions.",
    "end":"Knowing when to wait helps with a late correction. When the translation itself is uncertain, we still need a bilingual listener."
}
voice.LINES=LINES

if __name__=="__main__":
    voice.main()
