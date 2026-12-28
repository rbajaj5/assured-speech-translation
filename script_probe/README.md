# Raincoat or rainbow?

[Watch the narrated film](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-script.mp4) · [Captions](../videos/bangla-script.srt) · [Audio cues](../videos/script-timeline.json) · [Full translations](run/translations.json) · [Schedule outcomes](matched/results.json)

A language checker can appear to eliminate stale output by blocking everything. Here the translator receives either normal Bangla or a hypothetical Perso-Arabic rendering of the **same words**. It is not trained or reconfigured for the rendering. Can the queue still help?

## Design

Six real Bangladesh recordings and six restored West Bengal recordings from the [sentence experiment](../sentences/README.md) are matched to themselves across four arms. They are not matched across regions. No voice or word was replaced. The script intervention is **after speech recognition**, not an audio property. This is Bengali to English only.

- **Bangla.** Normalize the saved Bengali recognizer text to Unicode NFC. Test a separate diagnostic using the corpus transcript in place of the recognizer text. That transcript would not normally be available live.
- **Raw.** Apply a [small word dictionary](spelling.py) covering just these strings, including recognition errors. The invented spellings approximate pronunciations and preserve specific written distinctions with marks. They are not a standard, a translation into Urdu or validated by native readers. [Nastaliq](https://www.w3.org/International/articles/typography/fontstyles.en) is a style of Arabic-script writing. The film uses it for display; the model gets Unicode text, never pixels. Browser fonts can differ.
- **Restored.** Use the exact inverse dictionary, then translate. This is an intentionally lossless control on a closed vocabulary. Every normalized model input matches its original exactly. It is not a learned transliterator or a test on unseen words.
- **Unmarked.** Strip Unicode combining marks from the alternate writing, then invert only if every word is unique. Never consult the label to break a tie. In this scheme কি and কী merge, as do অ্যালাম and এলাম. Three recognized sentences and two corpus transcripts were held before translation. These collisions reflect this mapping, not an inherent defect in any script.

[The GPU translator](translate.py) keeps the same NLLB-200 distilled 600M checkpoint, Bengali source tag `ben_Beng`, English target tag `eng_Latn`, greedy decoding and FP16 throughout. This makes raw input a deliberate **input mismatch**. An adapted model or different mapping could change results. There were 91 fresh text translations across 96 cells; 5 were ambiguous. Even though there were zero unknown tokens in the raw arm, all 12 recognized-text messages failed the full check. Token coverage alone did not establish meaning.

We checked the retained audio hashes and [replayed](replay.py) the previous direct speech candidate, its English audio readback, Bengali ASR and recorded path latencies. We did not regenerate the unchanged speech models. Only the verifier translation and queue simulation were rerun on the RTX 5070 Ti Laptop GPU. The first two English signals and the text translation must match the same recognized intent under the [unchanged rule](../sentences/replay.py). This narrow rule was developed with prior outputs in view. A match is not a human judgment of fidelity.

## Results

Each cell shows **timer → queue-aware** with the same 1.2 s wait. A pending notice or a newer version can block old audio. One possible playback per timing schedule. Each row reuses 6,144 routine schedules, including 1,024 per topic. “Later” means the change occurred after playback, not that a stale message was played. There were no current-version intent misses reported by this narrow scorer. The transcript rows are diagnostics, not a new speech benchmark.

| Verifier input | Eligible sentences | Stale | Later | Final intent match | No playback |
|---|---:|---:|---:|---:|---:|
| Recognized / Bangla | 3/12 | 418 → 75 | 365 → 365 | 963 → 1,153 | 4,398 → 4,551 |
| Recognized / raw | 0/12 | 0 → 0 | 0 → 0 | 0 → 0 | 6,144 → 6,144 |
| Recognized / restored | 3/12 | 418 → 75 | 365 → 365 | 963 → 1,153 | 4,398 → 4,551 |
| Recognized / unmarked | 1/12 | 136 → 27 | 121 → 121 | 462 → 462 | 5,425 → 5,534 |
| Transcript / Bangla | 5/12 | 678 → 139 | 630 → 630 | 1,462 → 1,841 | 3,374 → 3,534 |
| Transcript / raw | 0/12 | 0 → 0 | 0 → 0 | 0 → 0 | 6,144 → 6,144 |
| Transcript / restored | 5/12 | 678 → 139 | 630 → 630 | 1,462 → 1,841 | 3,374 → 3,534 |
| Transcript / unmarked | 3/12 | 396 → 91 | 386 → 386 | 961 → 1,150 | 4,401 → 4,517 |

**Interpretation.** With recognized text, the extra 190 final matches came entirely from the weather pair. Once the marks were removed, the raincoat question became ambiguous. The queue suppressed 109 stale plays but delivered no additional final matches. Raw input never got far enough for the queue to matter. Separately, the restored arm reproduced all 24 original English strings, including mistakes, as expected from its construction. It did not correct an ASR error.

The clip at 1:45 follows [weather draw 8](../sentences/README.md#what-was-tested) with restored text. The fixed timer starts at 3.251 s, the queue at 6.506 s. The half-speed clock is simulated; the original Bengali audio for each decision plays at natural speed. The film highlights three of the twelve recordings.

## Recognized text

The final column describes decoding after removal of marks, **not** language eligibility. English columns are raw machine outputs, including errors, not statements endorsed by the speakers. No translated English model audio is used in this film.

| Listen | Bangla | Hypothetical | English from Bangla | English from raw input | Without marks |
|---|---|---|---|---|---|
| [cook_0](../sentences/run/source/inputs/cook_0.wav) | চিনি দিয়ে আন্না করুন। | <bdi dir="rtl">چِنی دِیے آنّا کُرُن۔</bdi> | Add some sugar. | The Chinese day Anna Korun. | unique |
| [cook_1](../sentences/run/source/inputs/cook_1.wav) | পন্ড থেকে বিশ মিনিট রান্না করুন। | <bdi dir="rtl">پَنڈ تھیکے بِش مِنِٹ رانّا کُرُن۔</bdi> | Cook from the pond for 20 minutes. | The band was in the bush for a minute. | unique |
| [fry_0](../sentences/run/source/inputs/fry_0.wav) | রোশুন দিয়ে ভাজুন। | <bdi dir="rtl">روشُن دِیے بھاجُن۔</bdi> | Fresh with the broth. | The light is on. | unique |
| [fry_1](../sentences/run/source/inputs/fry_1.wav) | শোয়াসউস দিয়ে ভাজুন। | <bdi dir="rtl">شویاسؤس دِیے بھاجُن۔</bdi> | Fresh with the sauce. | I'm going to go to the bathroom. | unique |
| [mix_0](../sentences/run/source/inputs/mix_0.wav) | এতে আইসিংসুগারমেশান। | <bdi dir="rtl">ایتے آئسِنگشوگارمیشان۔</bdi> | It's called the Icing Sugars. | It's the ice cream. | unique |
| [mix_1](../sentences/run/source/inputs/mix_1.wav) | এরপর দুধে দুই চামুজ মধু মেশান। | <bdi dir="rtl">ایرپَر دُودھے دُوئی چامُج مَدھو میشان۔</bdi> | Then mix two tablespoons of honey in the milk. | And the milk of the poor shall be as the dew of the poor. | unique |
| [alarm_0](../sentences/run/source/inputs/alarm_0.wav) | সকাল ছাতটাই আমার জন্য অ্যালার্ম দাও। | <bdi dir="rtl">شَکال چھاتٹائی آمار جُنّو ایلارم داؤ۔</bdi> | Set an alarm for me at seven in the morning. | The first is the "Shakal Chhattai آمار جُنّو ایلارم داؤ". | unique |
| [alarm_1](../sentences/run/source/inputs/alarm_1.wav) | পাঁচ ঘন্টা পর আমাকে দেখে দেওয়ার জন্যে একট | <bdi dir="rtl">پانچ گھنٹا پَر آماکے دیکھے دیوار جُنّے ایکٹ</bdi> | One to see me in five hours. | Five hours a week, we're watching the Wall Street Act. | unique |
| [weather_0](../sentences/run/source/inputs/weather_0.wav) | আমাকে আজকের আবহাওয়া জানাও? | <bdi dir="rtl">آماکے آجکیر آبَہاوَا جاناؤ؟</bdi> | Tell me about the weather today. | Do you know what the water is like? | unique |
| [weather_1](../sentences/run/source/inputs/weather_1.wav) | আমার কি আজ রেনকোট লাগবে? | <bdi dir="rtl">آمار کِی آج رینکوٹ لاگبے؟</bdi> | Do I need a raincoat today? | Are you ready for the rainbow? | hold |
| [query_0](../sentences/run/source/inputs/query_0.wav) | তুমি কি বলতে পারবে আমি কি কি অ্যালাম সেট করে | <bdi dir="rtl">تُمِی کِی بولتے پاربے آمِی کِی کِی ایلام سیٹ کُرے</bdi> | Can you tell me what I set the alarm for? | You are talking about the party. | hold |
| [query_1](../sentences/run/source/inputs/query_1.wav) | কাল সকালের জন্য পোন সময়ের এলাম দেওয়া হয়েছ | <bdi dir="rtl">کال شَکالیر جُنّو پون شَمَوئیر ایلامْ دیوا ہویچھ</bdi> | You're scheduled for tomorrow morning. | Cal Shakalir Junnu Pon Sham'uier Elam Divya Hwych | hold |

## Corpus transcripts

| Listen | Bangla | Hypothetical | English from Bangla | English from raw input | Without marks |
|---|---|---|---|---|---|
| [cook_0](../sentences/run/source/inputs/cook_0.wav) | চিনি দিয়ে রান্না করুন | <bdi dir="rtl">چِنی دِیے رانّا کُرُن</bdi> | Cook with sugar | The Chinese are the only ones who have ever been to the country. | unique |
| [cook_1](../sentences/run/source/inputs/cook_1.wav) | ১৫-২০ মিনিট রান্না করুন | <bdi dir="rtl">۱۵-۲۰ مِنِٹ رانّا کُرُن</bdi> | Cook for 15 to 20 minutes | 15 - 20 Minutes Rana Kurun | unique |
| [fry_0](../sentences/run/source/inputs/fry_0.wav) | রসুন দিয়ে ভাজুন | <bdi dir="rtl">رَسُن دِیے بھاجُن</bdi> | Cook with garlic | The Lord's Prayer is a prayer for the faithful. | unique |
| [fry_1](../sentences/run/source/inputs/fry_1.wav) | সয়াসস দিয়ে ভাজুন | <bdi dir="rtl">سویاسس دِیے بھاجُن</bdi> | Cook with sauce | The Swayas are the gods of the underworld. | unique |
| [mix_0](../sentences/run/source/inputs/mix_0.wav) | এতে আইসিং সুগার মেশান | <bdi dir="rtl">ایتے آئسِنگ شوگار میشان</bdi> | It's got a sugar-free mixture. | It's an ice-cream sugar machine. | unique |
| [mix_1](../sentences/run/source/inputs/mix_1.wav) | এরপর দুধে ২ চামচ মধু মেশান | <bdi dir="rtl">ایرپَر دُودھے ۲ چامُچ مَدھو میشان</bdi> | Then two tablespoons of honey mixed in milk. | Airp'er milk 2 teaspoons of milk | unique |
| [alarm_0](../sentences/run/source/inputs/alarm_0.wav) | সকাল সাতটায় আমার জন্য অ্যালার্ম দাও | <bdi dir="rtl">شَکال شاتٹائے آمار جُنّو ایلارم داؤ</bdi> | Set an alarm for me at 7:00 a.m. | The word "salt" is used to describe the "salt" of a person. | unique |
| [alarm_1](../sentences/run/source/inputs/alarm_1.wav) | পাঁচ ঘন্টা পর আমাকে ডেকে দেওয়ার জন্যে একটি অ্যালার্ম দাও | <bdi dir="rtl">پانچ گھنٹا پَر آماکے ڈیکے دیوار جُنّے ایکٹِی ایلارم داؤ</bdi> | Give me an alarm to call me in five hours. | Five hours a day, we're going to have to put out the alarm. | unique |
| [weather_0](../sentences/run/source/inputs/weather_0.wav) | আমাকে আজকের আবহাওয়া জানাও | <bdi dir="rtl">آماکے آجکیر آبَہاوَا جاناؤ</bdi> | Tell me about the weather today. | "We have seen the great waters of the sea. | unique |
| [weather_1](../sentences/run/source/inputs/weather_1.wav) | আমার কি আজ রেনকোট লাগবে | <bdi dir="rtl">آمار کِی آج رینکوٹ لاگبے</bdi> | Do I need a raincoat today? | آمار کی کی آج رینکوٹ لاگبے | hold |
| [query_0](../sentences/run/source/inputs/query_0.wav) | তুমি কি বলতে পারবে আমি কী কী অ্যালার্ম সেট করেছি | <bdi dir="rtl">تُمِی کِی بولتے پاربے آمِی کی کی ایلارم سیٹ کُریچھِی</bdi> | Can you tell me what alarm I set? | You're talking to a paramedic. | hold |
| [query_1](../sentences/run/source/inputs/query_1.wav) | কাল সকালের জন্য কোন সময়ের অ্যালার্ম দেওয়া হয়েছে | <bdi dir="rtl">کال شَکالیر جُنّو کون شَمَوئیر ایلارم دیوا ہویچھے</bdi> | What time alarm was issued for tomorrow morning? | Cal Shakalir Junu Kun Shamuir Elarm Divya Hiveshe | unique |

## Reproduction

[Timing model](../sentences/README.md#timing-results) and [policy code](../regional/replay.py) are unchanged. Seed 281226. The analysis holds arrival times fixed even for early abstentions; [fresh text inference timings](run/translations.json) are diagnostics only. The results do not measure transliteration latency in production. On GPU, 2 text sources × 4 arms × 5 profiles × 6 topics × 1,024 draws × 4 policies = 983,040 decision/time pairs, each checked against a separate scalar implementation. These are not independent speakers. [Translation environment](run/environment.json) · [Replay environment and hashes](matched/environment.json).

From the repository root, Python 3.12 without optimization:

```shell
python -X utf8 -m script_probe.replay
python -X utf8 -m unittest test_pilot regional.test_replay human.test_replay sentences.test_replay script_probe.test_replay
python -X utf8 videos/check.py --script
```

The first two commands use saved evidence; the last uses NumPy, FFmpeg and ffprobe. For fresh GPU inference use the [model setup](../PILOT.md) and new output folders on an idle CUDA device:

```shell
python -X utf8 -m script_probe.translate --models models --out repro_script/run
python -X utf8 -m script_probe.replay --device cuda --run repro_script/run --out repro_script/matched
```

Film: use the [video dependencies](../videos/README.md#production) and [Noto Nastaliq Urdu](https://github.com/google/fonts/tree/main/ofl/notonastaliqurdu) variable font as `verification/film/NotoNastaliqUrdu.ttf` (SHA-256 `98a4787f34eb6fde57fb9a1121a8f216301196ab0da98ea110cad581be8abbcd`). Run `python -m script_probe.narrate`, then `python -m script_probe.film --preview` and `python -m script_probe.film`. CPU render and encode: 27.38 s, excluding speech synthesis, translation and verification. H.264/AAC, 1080p, 24 fps, 4,326 frames. Five recorded segments verified against WAVs; signal correlation above 0.986, not a language review.

## Credits

See [recording sources, modifications and licenses](../sentences/README.md#credits) and [original IDs](../sentences/run/source/results.json). Bangladesh: [OpenSLR 53](https://www.openslr.org/53/), Google, Inc. (2016–2018), Kjartansson et al., CC BY-SA 4.0. West Bengal: [AI4Bharat IndicVoices-R](https://github.com/AI4Bharat/IndicVoices-R), Sankar et al., [SPRINGLab Bengali mirror](https://huggingface.co/datasets/SPRINGLab/IndicVoices-R_Bengali), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Full recordings resampled and leveled. Film, captions and poster: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). English commentary: Kokoro af_heart. For separate model use see the [NLLB research model card](https://huggingface.co/facebook/nllb-200-distilled-600M). No affiliation or endorsement implied.
