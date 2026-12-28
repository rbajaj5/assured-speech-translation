# Which date should play?

**[Watch or download the film](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-human.mp4)** · [SRT](../videos/bangla-human.srt) · [Cue sheet](../videos/human-timeline.json) · [Inputs and source offsets](recordings/source/results.json) · [All outcomes](matched/results.json)

The Bengali is recorded speech. The calendar correction is fictional. The speakers did not make these announcements together. The earlier [synthetic study](../regional/README.md) controlled the voice and varied wording. The two corpora do not contain matching recordings of those complete prompts. Here we instead match the **meaning of short excerpts**. This is a new timing experiment, not a direct before/after comparison of voice technologies.

## Listening guide

| Film | Bangladesh (A) | West Bengal (B) | Use |
|---|---|---|---|
| 0:03 | [২৬ জানুয়ারি](recordings/source/inputs/date_0_A.wav) | [ছাব্বিশে জানুয়ারি](recordings/source/inputs/date_0_B.wav) | January 26 |
| 0:23 | [১৪ ফেব্রুয়ারি](recordings/source/inputs/date_1_A.wav) | [চোদ্দই ফেব্রুয়ারি](recordings/source/inputs/date_1_B.wav) | February 14 |
| 1:17 | [লন্ডন](recordings/source/inputs/city_0_A.wav) | [লন্ডন](recordings/source/inputs/city_0_B.wav) | London |
| 1:34 | [দুবাই](recordings/source/inputs/city_1_A.wav) | [দুবাই](recordings/source/inputs/city_1_B.wav) | Dubai |
| 2:26 | [পানি](recordings/source/inputs/water_0_A.wav) | [কিছুক্ষণ জল ফোটার পর](recordings/source/inputs/water_0_B.wav) | “Water” vs. “After the water boils for a while.” Not a matched pair. |

The dates appear in numeric form on screen. The same West Bengal list recording supplies both dates; a second list supplies both cities. Ten excerpts come from eight underlying files, **not** ten verified distinct people. Clips were chosen for clear boundaries and shared content, not sampled at random. Number-only excerpts were dropped before inference because adjacent words bled into the cuts.

**At 0:50** the half-speed simulation clock follows routine date draw 34 (zero-based), chosen to show a notice arriving inside the initial wait. A correction is issued at 1.391 s; the old translation is ready at 1.635 s; notice arrives at 1.809 s. The timer plays at 2.835 s. New audio is ready at 4.153 s, so the queue-aware player starts at 5.353 s. The difference is 2.518 s in this draw. The film plays the corresponding **original Bengali** at normal speed to illustrate each selected version. The actual English candidates are [January 26](recordings/direct/candidates/date_0_A.wav) and [February 14](recordings/direct/candidates/date_1_A.wav).

## What the three agents do

A and B run the same pretrained SeamlessM4T v2 Large speech translator on different source recordings. C compares the two intermediate English texts and two Whisper medium readbacks of the translated audio. These are software roles, not independent voters. Both generators must terminate. All four strings must resolve to one matching value. If eligible, A's translated candidate is used as a fixed tie-break. Reference values are for scoring, not release.

* **Date or city check:** find a single known value anywhere in each string and reject a small list of negations. All four pairs passed. [London B](recordings/direct/candidates/city_0_B.wav) became “London is the capital of England.” That added assertion was absent from the source. A name match is not full semantic fidelity.
* **Stricter check:** require an exact normalized value, allowing the ordinal suffix on dates and “the city of” before a name. Three pairs passed. London was held. Both checks were designed with these outputs in view; neither is a validated language metric.
* **Unscored diagnostic:** [water A](recordings/direct/candidates/water_0_A.wav) has intermediate text “Water” and readback “Walter.” The disagreement does not locate the error. Both water recordings passed through the models but neither enters the timing experiment.

See the [model texts and latencies](recordings/direct/raw.json), [English audio](recordings/direct/candidates), [machine readbacks](recordings/direct/observer.json) and [release rules](replay.py). Human bilingual review remains necessary. Recording equipment, prompts, speaker variation and restoration differ between collections. The geographic labels describe sources, not inferred speaker identities or regional performance.

## GPU comparison

The GeForce RTX 5070 Ti Laptop GPU ran translation, readback and the timing simulation. The [original event rules](../regional/replay.py) are shared with the synthetic study. Each of two topics uses 1,024 schedules, alternating the initial version. We reuse one measured warm translation plus readback time per clip, add independent uniform 0–2,400 ms delivery jitter and take the slower of A and B. Inference was measured sequentially, not on two concurrent devices. The replay simulates parallel arrival. It does not time live streaming or speech capture.

In the routine profile, a revision is drawn with probability 0.5 at 500–6,500 ms; a notice takes 50–900 ms. Notice and replacement have separate 5% loss draws. Each schedule allows one playback before a 9.5 s deadline. The timer ignores notices; the queue vetoes an older version if either the notice or the replacement has arrived by playback. Both wait 1.2 s from each eligible version's readiness. A notice alone cannot supply a message.

| Profile / check | Stale at play | Changed after play | Final value match | No playback |
|---|---:|---:|---:|---:|
| Routine, value | 467 → 96 | 560 → 560 | 1,021 → 1,377 | 0 → 15 |
| Routine, stricter | 365 → 76 | 407 → 407 | 985 → 1,160 | 291 → 405 |
| All replacements lost, value | 482 → 102 | 560 → 560 | 1,006 → 1,006 | 0 → 380 |
| All notices lost, value | 467 → 352 | 560 → 560 | 1,021 → 1,136 | 0 → 0 |
| 4.5 s deadline, value | 467 → 96 | 560 → 560 | 1,021 → 1,092 | 0 → 300 |

Each cell reads **timer → queue-aware** on the same 2,048 schedules. No current-version value mismatches occurred under these narrow checks. A later revision does not retroactively make a playback stale at its start. The routine median start among played items was 3.571 vs 3.692 s; the populations differ. Losing all notices still leaves a cue if the new payload itself arrives. Silence is not a correct translation.

The [full record](matched/results.json) includes no-revision controls, both zero-wait policies, per-topic results, timing hashes and example traces. Seed 281226. Each of 2 checks × 5 profiles × 2 topics × 1,024 schedules × 4 policies produced an outcome and start time checked against a separate scalar loop: **81,920 policy decisions**, not independent language trials. The [run environment](matched/environment.json) and [model revision](recordings/direct/environment.json) identify the run.

## Reproduction

From the repository root, verify saved results with Python 3.12, no downloads. The last command additionally needs NumPy, FFmpeg and ffprobe.

```shell
python -X utf8 -m human.replay
python -X utf8 -m unittest test_pilot regional.test_replay human.test_replay
python -X utf8 videos/check.py --human
```

For fresh GPU measurements, follow [model setup](../PILOT.md) and [direct model instructions](../regional/README.md#reproduction). Use an idle NVIDIA GPU and new output folders. No Bengali voice model or text translation control is used here.

```shell
python -X utf8 -m human.replay --device cuda
python -X utf8 -m direct --baseline human/recordings/source --out repro_human/direct
python -X utf8 -m regional.agents observe --out repro_human
python -X utf8 -c "import shutil; shutil.copytree('human/recordings/source','repro_human/source')"
python -X utf8 -m human.replay --device cuda --run repro_human --out repro_human/scores
```

Fresh latencies change counts. The film is tied to the retained run. For rebuilding on Windows, use the [video dependencies and Kokoro assets](../videos/README.md#production), then run:

```shell
python -X utf8 -m human.narrate
python -X utf8 -m human.film --preview
python -X utf8 -m human.film
python -X utf8 videos/check.py --human
```

The 1920 × 1080 H.264/AAC film runs 2:48 at 24 fps. CPU rendering and encoding took 26.29 s excluding speech inference, narration synthesis and verification. All 4,034 frames decoded; the 12 Bengali playback segments (10 distinct excerpts) each correlated at least 0.984 with the source waveform after AAC encoding. That is an audio integrity check, not a human listening assessment.

## Recording credits

* Bangladesh: [OpenSLR SLR53](https://www.openslr.org/53/), copyright 2016, 2017, 2018 Google, Inc. Oddur Kjartansson, Supheakmungkol Sarin, Knot Pipatsrisawat, Martin Jansche and Linne Ha, [SLTU 2018](https://www.isca-archive.org/sltu_2018/kjartansson18_sltu.html). [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Each utterance ID indexes the archive named for its first hexadecimal digit.
* West Bengal: AI4Bharat, Ashwin Sankar et al., [IndicVoices-R](https://github.com/AI4Bharat/IndicVoices-R), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), via [SPRINGLab Bengali mirror](https://huggingface.co/datasets/SPRINGLab/IndicVoices-R_Bengali/tree/0540449f8721bea30e02d43fc8af02703d942023). These are **restored human recordings**. The train rows 1390, 2408 and 360 (zero-based) have state label West Bengal. No accents were predicted.
* The [manifest](recordings/source/results.json) gives each recording ID, cut interval and original decoded PCM WAV digest. Resample to mono 16 kHz signed 16-bit PCM with FFmpeg, name the files bd&lt;utterance&gt;.wav and wb&lt;row&gt;.wav, then run `python -m human.prepare ORIGINALS repro_cuts`. [Preparation](prepare.py) trims one continuous interval, fades 5 ms at each end, normalizes peak and pads 180 ms of silence at each end. The film adjusts gain and sample rate, never word order, pitch or speaking speed.
* Film, captions, poster and edited Bengali excerpts: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), with the source credits above. English commentary: [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), af_heart. The film contains no translated model audio. For the separate English candidates and model use, see [model cards and terms](../regional/README.md#models-and-scope). No endorsement by the speakers or dataset providers is implied.
