# Full sentences: when should the translation play?

**[Narrated film](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-sentences.mp4)** · [SRT](../videos/bangla-sentences.srt) · [Cue sheet](../videos/sentence-timeline.json) · [Full results](matched/results.json)

Each Bengali link plays an **entire recorded utterance**, not an excerpt assembled from words. Each linked English candidate is synthesized by the direct translation model. The gloss is an English interpretation for review, not a certified translation. “Pass” describes language eligibility before the timing decision. The two checks are readback alone and readback plus a second translation.

| Collection | Original audio | Intended meaning | Direct text / audio | Second path | Checks |
|---|---|---|---|---|---|
| Bangladesh | [চিনি দিয়ে রান্না করুন](run/source/inputs/cook_0.wav) | Cook it with sugar. | [Cook with sugar](run/direct/candidates/cook_0.wav) | Add some sugar. | pass / hold |
| Bangladesh | [১৫-২০ মিনিট রান্না করুন](run/source/inputs/cook_1.wav) | Cook it for fifteen to twenty minutes. | [Cook for 15 to 20 minutes](run/direct/candidates/cook_1.wav) | Cook from the pond for 20 minutes. | pass / hold |
| Bangladesh | [রসুন দিয়ে ভাজুন](run/source/inputs/fry_0.wav) | Fry it with garlic. | [Roast with garlic](run/direct/candidates/fry_0.wav) | Fresh with the broth. | hold / hold |
| Bangladesh | [সয়াসস দিয়ে ভাজুন](run/source/inputs/fry_1.wav) | Fry it with soy sauce. | [Fry with soy sauce](run/direct/candidates/fry_1.wav) | Fresh with the sauce. | pass / hold |
| Bangladesh | [এতে আইসিং সুগার মেশান](run/source/inputs/mix_0.wav) | Mix icing sugar into it. | [Add the icing sugar.](run/direct/candidates/mix_0.wav) | It's called the Icing Sugars. | pass / hold |
| Bangladesh | [এরপর দুধে ২ চামচ মধু মেশান](run/source/inputs/mix_1.wav) | Then mix two spoonfuls of honey into the milk. | [Then add 2 teaspoons of honey to the milk.](run/direct/candidates/mix_1.wav) | Then mix two tablespoons of honey in the milk. | hold / hold |
| West Bengal | [সকাল সাতটায় আমার জন্য অ্যালার্ম দাও](run/source/inputs/alarm_0.wav) | Set an alarm for me at seven in the morning. | [At 7 am, set the alarm for me.](run/direct/candidates/alarm_0.wav) | Set an alarm for me at seven in the morning. | hold / hold |
| West Bengal | [পাঁচ ঘন্টা পর আমাকে ডেকে দেওয়ার জন্যে একটি অ্যালার্ম দাও](run/source/inputs/alarm_1.wav) | Set an alarm to wake me up in five hours. | [After 5 hours, give me an alarm to call me back.](run/direct/candidates/alarm_1.wav) | One to see me in five hours. | hold / hold |
| West Bengal | [আমাকে আজকের আবহাওয়া জানাও](run/source/inputs/weather_0.wav) | Tell me today's weather. | [Tell me about today's weather.](run/direct/candidates/weather_0.wav) | Tell me about the weather today. | pass / pass |
| West Bengal | [আমার কি আজ রেনকোট লাগবে](run/source/inputs/weather_1.wav) | Will I need a raincoat today? | [Do I need a raincoat today?](run/direct/candidates/weather_1.wav) | Do I need a raincoat today? | pass / pass |
| West Bengal | [তুমি কি বলতে পারবে আমি কী কী অ্যালার্ম সেট করেছি](run/source/inputs/query_0.wav) | Can you tell me which alarms I have set? | [What can you say? What alarm did I set?](run/direct/candidates/query_0.wav) | Can you tell me what I set the alarm for? | pass / pass |
| West Bengal | [কাল সকালের জন্য কোন সময়ের অ্যালার্ম দেওয়া হয়েছে](run/source/inputs/query_1.wav) | What time is the alarm set for tomorrow morning? | [The alarm clock has been set for tomorrow morning.](run/direct/candidates/query_1.wav) | You're scheduled for tomorrow morning. | hold / hold |

[Transcripts and source IDs](run/source/results.json) · [English model text, timings and memory](run/direct/raw.json) · [English audio readback](run/direct/observer.json) · [Separate ASR and MT](run/shadow.json)

## What was tested

Of the first 9,976 West Bengal transcripts screened, no exact normalized multiword sentence match was found against the Bangladesh index. We chose standalone prompts and questions instead. Consecutive rows form six fictional pairs: cooking, frying, mixing, alarm requests, weather, and alarm questions. Each version can replace the other. These are **not** authentic conversations, literal corrections or parallel regional translations. Nor are 12 recordings necessarily 12 different speakers. Topics are confounded with recording source. The study tests Bangla to English only. Both sets of transcripts use Bangla script; a hypothetical transliteration or font change was not tested.

A direct translation path runs [SeamlessM4T v2 Large](https://huggingface.co/facebook/seamless-m4t-v2-large) and [Whisper medium](https://github.com/openai/whisper) reads the English audio back. A second path runs [Bengali Whisper](https://huggingface.co/Noobbbbb/whisper-small-bn-v2) and [NLLB-200 distilled 600M](https://huggingface.co/facebook/nllb-200-distilled-600M) on the same source. A third process checks the candidate and the queue. These are three software roles, not three independent speakers. Unlike the [phrase study](../human/README.md), the two paths here are different models, not regional inputs to the same model. Changing both inputs and verifier rules prevents a direct comparison of the two studies' rates.

The [in-sample English recognizer](replay.py) checks specific features such as ingredients, time ranges and the question form. A direct text and its audio readback must both resolve to the same nonempty value. The stricter check additionally requires that the second path agree. Both require generation to terminate for all checked paths. Neither sees the expected label at release. An unrecognized paraphrase can fail, and an awkward or incorrect sentence can pass. For example, the broad alarm question passes despite altered wording. This is an exploratory rule written after inspecting outputs, not an unbiased detector score. Final matching uses the same narrow recognizer and the intended label for the direct text and readback, not human listener judgments.

**Listening tests in the film**

- **0:06, honey.** The prompt says spoonfuls without specifying spoon size. The direct path inserts teaspoons, the second tablespoons. The check rejects both specific units here. A queue cannot choose the right measure.
- **0:43 and 1:03, weather.** A weather request is replaced by a question about a raincoat. In routine draw 8 the first pair is ready at 2.051 s, revision issued at 2.152 s, notice received at 2.454 s. Timer playback begins at 3.251 s. Replacement ready at 5.306 s, queue playback at 6.506 s. The example was selected to show the notice arriving during the wait. The film plays the **Bengali source corresponding to each selected English candidate**, at normal speed against a half-speed simulation clock.
- **1:37, cooking.** Both cooking prompts pass readback, but the second path drops an action or part of the duration. Requiring agreement blocks both.
- **2:02, alarm.** An explicit question about the time becomes a statement; neither policy can play it after the language check.

## Timing results

Seed 281226. We retained the [earlier scheduling rules](../regional/replay.py). Each topic runs 1,024 draws, alternating the initial version. We reuse one measured warmed latency per clip and path, simulate parallel arrival with independent uniform 0–2,400 ms jitter and wait for the slower path, even for readback-only scoring. This holds timing constant across checks. GPU jobs themselves ran sequentially. No speech capture or streaming time is modeled. In the routine profile, revisions occur with probability 0.5 at 500–6,500 ms; notices take 50–900 ms. Notice and payload have separate 5% loss draws. A schedule has one play opportunity by 9.5 s. A visible notice or replacement invalidates the old version for the queue policy only. Both policies below wait 1.2 s after readiness.

| Routine schedules | Stale at play | Later revised | Final intent matched | Silent | Median start among plays |
|---|---:|---:|---:|---:|---:|
| Readback, timer | 959 | 879 | 2,423 | 1,883 | 3.822 s |
| Readback, queue | 188 | 879 | 2,802 | 2,275 | 3.913 s |
| Both paths, timer | 418 | 365 | 963 | 4,398 | 3.914 s |
| Both paths, queue | 75 | 365 | 1,153 | 4,551 | 3.999 s |

The denominators include silent schedules. A later revision is not a stale playback. Start medians condition on playback, with different populations. Under the readback gate 7 of 12 sentences were eligible; the extra 379 final matches came from cooking (+189) and weather (+190). Requiring the second path admitted 3 of 12. All 190 additional matches came from weather; no Bangladesh cooking sentence cleared both checks. When every revised payload was lost, queue awareness added **zero** final matches under either check. No current-version intent mismatches were observed under this narrow scorer. Neither silence nor a matched intent proves a faithful translation.

On an RTX 5070 Ti Laptop GPU, 2 checks × 5 profiles × 6 topics × 1,024 schedules × 4 policies yielded 245,760 CUDA outcome/time pairs verified by an independent scalar event loop. The [record](matched/results.json) also contains the no-revision, no-notice, lost-payload and shorter-deadline tests, plus zero-wait controls. Hardware, software and hashes: [replay](matched/environment.json), [translator](run/direct/environment.json). Timing draws do not increase speech sample size. Next test: matched scripts read by multiple consenting speakers in each region, frozen rules, blinded bilingual listeners and a measured fallback when speech is withheld.

## Reproduction

From the repository root, the first two commands only require Python 3.12. Film verification needs NumPy, FFmpeg and ffprobe.

```shell
python -X utf8 -m sentences.replay
python -X utf8 -m unittest test_pilot regional.test_replay human.test_replay sentences.test_replay
python -X utf8 videos/check.py --sentences
```

For an idle CUDA device use [model setup](../PILOT.md). The first command rechecks the retained timings. The rest rerun inference into a new folder; latencies will vary. All source WAVs are included.

```shell
python -X utf8 -m sentences.replay --device cuda
python -c "import shutil; shutil.copytree('sentences/run/source','repro_full/source')"
python -X utf8 -m direct --baseline repro_full/source --out repro_full/direct
python -X utf8 -m regional.agents observe --out repro_full
python -X utf8 -m sentences.shadow --run repro_full
python -X utf8 -m sentences.replay --device cuda --run repro_full --out repro_full_scores
```

For the retained film use the [Windows production dependencies](../videos/README.md#production), then `python -m sentences.narrate`, `python -m sentences.film --preview`, `python -m sentences.film` and `python videos/check.py --sentences`. Rendering and encoding took 37.77 s excluding model inference, narration synthesis and validation. All 4,498 frames decoded; every Bengali playback segment correlated above 0.986 with its source after AAC compression. This is an integrity test, not a linguistic assessment.

## Credits

Bangladesh: [OpenSLR 53](https://www.openslr.org/53/), copyright 2016–2018 Google, Inc., [Oddur Kjartansson, Supheakmungkol Sarin, Knot Pipatsrisawat, Martin Jansche and Linne Ha](https://www.isca-archive.org/sltu_2018/kjartansson18_sltu.html), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). West Bengal: AI4Bharat, Ashwin Sankar et al., [IndicVoices-R](https://github.com/AI4Bharat/IndicVoices-R), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), via [SPRINGLab Bengali mirror](https://huggingface.co/datasets/SPRINGLab/IndicVoices-R_Bengali/tree/0540449f8721bea30e02d43fc8af02703d942023). The latter are restored recordings with a West Bengal state label, not synthetic speech. Region describes collection metadata, not inferred nationality or accent.

[Original identifiers and train offsets](run/source/results.json) and [PCM WAV digests](run/source/audio_sha256.json) are included. Converted to 16 kHz mono PCM, otherwise uncut. The film adjusts level and sample rate only. Film, captions and poster: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). English narration: [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) af_heart. No translated model audio in the film. Separate English outputs are research artifacts; see linked model terms including Meta's noncommercial licenses. No endorsement implied.
