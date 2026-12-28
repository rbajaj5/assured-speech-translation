"""The only synthesized voice in the human-input film is the English narrator."""
from videos import voice
from videos.voice import file, WORK

LINES = {
    "listen": "Listen to two people say the same date in Bengali.",
    "why": "Both said January twenty sixth. What if the date changes while the translation is waiting to play?",
    "source": "These are human recordings from Bangladesh and West Bengal. The calendar change is fictional. Here's the new date.",
    "check": "Both translations now say February fourteenth. A third agent checks the English text against what it hears in the translated audio. But a correct translation can still be out of date.",
    "clock": "Watch the two players. Both wait one point two seconds. Only the second checks for a correction. You'll hear the original Bengali for each choice.",
    "timed": "The timer picked January. The queue saw a correction notice, dropped the old date, and played February about two and a half seconds later.",
    "city": "We also tried city names. Listen to how little the speakers actually say.",
    "extra": "One translation added a whole claim about London. A check for the city name alone missed that. A stricter wording check held it back.",
    "second": "Here is the other city. Both translations kept the name.",
    "sample": "We reused these eight clips in two thousand and forty eight simulated schedules. These are timing tests, not thousands of different speakers.",
    "count": "With the same wait, checking the queue cut stale playback from four hundred and sixty seven to ninety six.",
    "cost": "That gave us three hundred and fifty six more final matches. Fifteen times, the queue played nothing at all.",
    "strict": "With the stricter wording check, the queue still reduced stale playback. But now it added a hundred and fourteen silent outcomes.",
    "lost": "What if every replacement gets lost? The queue prevents three hundred and eighty stale playbacks, but adds no final matches. Each one becomes silence.",
    "water": "One last listening test, outside the scores. Listen for two words for water, first on its own, then inside a longer phrase.",
    "limit": "The first translation said water in text, but the audio checker heard Walter. That disagreement needs a listener. Queue awareness can't resolve it.",
    "credits": "Check what the message means, and check whether it's still current. Those are different jobs."
}
voice.LINES = LINES

if __name__=="__main__":
    voice.main()
