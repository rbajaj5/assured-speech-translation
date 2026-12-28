# Cook or run? Bengali with a multilingual verifier

[Watch the 2:47 narrated comparison](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-multiscript.mp4) · [Captions](../videos/bangla-multiscript.srt) · [Timeline](../videos/multi-timeline.json) · [Sentence audit](sentences.md) · [CUDA replay](matched/results.json)

**Question.** When the second translator can read Perso-Arabic text, does rewriting Bengali still change which messages pass? Does checking for pending revisions help listeners get the right message, or just block old ones?

**Finding.** Without a key, the existing three-way rule admitted two Bangla-script recordings and no alternate spellings. With a key the two spellings admitted exactly the same one recording. For that comparison the queue replaced 109 stale plays with 109 silences. No additional final requests were delivered. This is a small diagnostic of the verifier and queue, not a ranking of scripts, communities or language models.

## What changed

The [earlier comparison](../script_probe/README.md) used a translator configured for Bengali script even on the alternate spelling. Here the independent text checker uses [Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507). The [Qwen3 language list](https://qwenlm.github.io/blog/qwen3/) includes Bengali and Persian. That makes this a better script control, **not** evidence the model knows our invented orthography. No Bengali language tag tied it to a specific script. The previous checkpoint and the new one also differ in size, training and prompting. Compare arms **within** this run.

1. Reuse the same [12 full Bengali recordings](../sentences/README.md), 6 from Bangladesh and 6 from West Bengal. Verify WAV hashes and the previous replay. No new speech recognition, direct speech translation or readback. The sources have different topics, not parallel regional sentences. Six pairs of requests are fictional revisions, not actual dialogue.
2. Keep both spellings byte-for-byte identical to the earlier model inputs. Use the [same 72-entry mapping](../script_probe/spelling.py), including recognition errors. The alternative is Bengali, not Urdu. [Nastaliq](https://www.w3.org/International/articles/typography/fontstyles.en) is the film's display style. The network receives Unicode strings, never font images.
3. Cross spelling with **no key** versus **the same key**. Both get [the same instructions](protocol.py) identifying Bengali and permitting both scripts. The key lists Bengali words and alternate spellings, no English answers. It covers these particular strings, so this is not an unseen-word test. Calls are independent; order rotates. The primary input is the frozen speech recognizer text. Also run the corpus transcript as a diagnostic unavailable at runtime.
4. A separate control uses four constructed Persian and four Urdu prompts, with language named correctly. The unchanged intent matcher found **2/4 Persian** and **3/4 Urdu** matches. Both translated the cooking duration, neither preserved garlic. [Inspect all eight](sentences.md#separate-script-checks). They never enter the queue and do not establish language proficiency.
5. Only the **direct English audio** can be delivered. The [existing gate](../sentences/replay.py) requires the direct text, its audio readback and the independent English translation to share a recognized intent, with generation complete. The gate never sees the expected labels. Five recordings fail the first two checks regardless of spelling. The separate final-match score compares the direct text and readback to a review label. It is not a human judgment of the entire utterance.

## Results

The first two numeric columns count recordings out of twelve. The first compares Qwen's English alone with the intended label using the old word rules. The second checks agreement for playback. Further columns report **fixed timer → queue-aware**, with identical 1.2 s waits on 6,144 routine schedules per row. The same counts in two rows do not represent independent samples.

| Recognizer input | Qwen label | Eligible | Stale | Final match | No playback | Revised later |
|---|---:|---:|---:|---:|---:|---:|
| Bangla | 2 | 2 | 271 → 60 | 942 → 942 | 4,675 → 4,886 | 256 |
| Alternate | 0 | 0 | 0 → 0 | 0 → 0 | 6,144 → 6,144 | 0 |
| Bangla + key | 2 | 1 | 136 → 27 | 462 → 462 | 5,425 → 5,534 | 121 |
| Alternate + key | 1 | 1 | 136 → 27 | 462 → 462 | 5,425 → 5,534 | 121 |

With the key, only the forecast passed, not the raincoat update. No topic had both versions eligible in the primary comparison. A veto cannot produce a successful replacement under those conditions. In [weather draw 8](matched/results.json), the original is ready at 2.051 s. A revision is issued at 2.152 s and announced at 2.454 s. The timer plays the stale request at 3.251 s. The queue holds. The replacement fails the language check at 5.306 s, leaving silence at the 9.5 s deadline. The video plays source clips to identify the choices, not a simulation of the English waveform.

| Corpus transcript instead of recognizer | Qwen label | Eligible | Stale | Final match | No playback | Revised later |
|---|---:|---:|---:|---:|---:|---:|
| Bangla | 4 | 4 | 568 → 119 | 1,399 → 1,588 | 3,679 → 3,939 | 498 |
| Alternate | 0 | 0 | 0 → 0 | 0 → 0 | 6,144 → 6,144 | 0 |
| Bangla + key | 4 | 4 | 613 → 114 | 1,868 → 1,868 | 3,187 → 3,686 | 476 |
| Alternate + key | 2 | 2 | 271 → 60 | 942 → 942 | 4,675 → 4,886 | 256 |

Here both cooking versions pass in unassisted Bangla. The queue adds **189** final matches there. With a key the total eligible count stays at four but one cooking version drops out and icing sugar enters. No pair is complete, so the gain vanishes. **Which requests pass together matters, not only how many pass.** This is a transcript diagnostic, not the speech result.

## What the checker missed

- The same written cooking duration became “Cook for 15-20 minutes” versus “Run for 15-20 minutes”. Matching numbers alone misses the action. This is the **published transcript**, not the recognizer output.
- In recognized speech the checker accepted “Cook rice with sugar.” The recording and the direct English candidate do not mention rice. The corroborating text added it. Keyword agreement did not establish fidelity.
- The rule rejected “What about today's weather?” because it expects “tell”. In a [post-hoc CUDA sensitivity check](sensitivity.json) we allowed precisely this paraphrase for **every** recognized-text condition, changing no model or timing. Only unassisted alternate weather changed: 0 → 1 eligible, reproducing the keyed queue counts. This is not a validated improvement. The rule was chosen after seeing the example.

Next step: use independent bilingual reviewers blinded to condition, with explicit action, negation, quantity and unsupported-addition judgments. Fix the rule before testing on new speakers and unseen words. This test does not establish a relative advantage for any human writing system or identify where a speaker is from.

## Timing and reproducibility

The [original scheduler](../regional/replay.py) uses seed 281226, 1,024 draws for each of six pairs with alternating initial versions. Routine: 50% chance of revision at 500–6,500 ms, independent 5% notice and replacement loss, notice delay 50–900 ms, branch jitter 0–2,400 ms and 9.5 s deadline. The queue vetoes the old message if a notice or replacement has arrived by playback. A stale play occurs after issue of a revision, even if the notice is lost. A later revision occurs after playback, counted separately. No current-slot misses in the tables. With all notices lost, keyed stale plays are 136 → 105, not 136 → 27.

Primary tables hold original branch times fixed. The **measured** sensitivity substitutes cached ASR time plus one new synchronized Qwen latency per utterance on that branch, reusing random draws. No transliteration, network service or model loading time is added. These are simulated schedules, not live conversations.

| Recognized text | Median input tokens | Median Qwen ms | Measured stale | Measured final match | Measured no playback | Revised later |
|---|---:|---:|---:|---:|---:|---:|
| Bangla | 104.5 | 524 | 287 → 55 | 932 → 932 | 4,685 → 4,917 | 240 |
| Alternate | 96 | 535 | 0 → 0 | 0 → 0 | 6,144 → 6,144 | 0 |
| Bangla + key | 934.5 | 1,248 | 162 → 24 | 444 → 444 | 5,443 → 5,581 | 95 |
| Alternate + key | 926 | 1,093 | 162 → 24 | 444 → 444 | 5,443 → 5,581 | 95 |

[104 logged calls](run/outputs.json): 96 Bengali plus 8 controls after warm-up. Greedy decoding, 64 new tokens maximum, all ended, peak PyTorch allocated memory 8,267.7 MiB. [RTX 5070 Ti Laptop, BF16, CUDA 12.8, exact build and revision](run/environment.json). [Replay hashes](matched/environment.json). The 3 timing/input experiments × 4 conditions × 5 network profiles × 6 pairs × 1,024 draws × 4 playback policies yield **1,474,560 decisions in all**, plus 491,520 post-hoc. CUDA outcomes and playback times were checked individually against the scalar implementation. No training or paid API.

From repository root, Python 3.12, assertions enabled. Audit retained evidence without downloading model weights:

```shell
python -X utf8 -m unittest test_pilot regional.test_replay human.test_replay sentences.test_replay script_probe.test_replay multiscript.test_replay
python -X utf8 -m multiscript.sensitivity
python -X utf8 videos/check.py --multi
```

For a new run use an idle CUDA device, compatible PyTorch, Transformers, requests and the [existing setup](../PILOT.md). Paths below preserve the published evidence. The fetch verifies the pinned artifacts, about 8 GB. Single-run timings will differ. The sensitivity and film scripts intentionally use the retained evidence, not the fresh run.

```shell
python -X utf8 -m multiscript.fetch
python -X utf8 -m multiscript.translate --out repro_multi/run
python -X utf8 -m multiscript.replay --device cuda --run repro_multi/run --out repro_multi/matched
```

For the [film dependencies](../videos/README.md#production) and [Nastaliq font setup](../script_probe/README.md), use the same paths as the previous film. Run `python -m multiscript.table`, `python -m multiscript.narrate`, `python -m multiscript.film --preview`, then `python -m multiscript.film`. H.264/AAC, 1920×1080, 24 fps, 4,014 frames. CPU render and encode: 33.7 seconds excluding inference, speech synthesis and checks. Four audio cues from three full recordings; all four decoded correlations above 0.986 against the original WAVs. This checks the soundtrack, not meaning.


## Credits

See [recording sources, modifications and licenses](../sentences/README.md#credits) and [original IDs](../sentences/run/source/results.json). Bangladesh: [OpenSLR 53](https://www.openslr.org/53/), Google, Inc. (2016–2018), Kjartansson et al., CC BY-SA 4.0. West Bengal: [AI4Bharat IndicVoices-R](https://github.com/AI4Bharat/IndicVoices-R), Sankar et al., [SPRINGLab Bengali mirror](https://huggingface.co/datasets/SPRINGLab/IndicVoices-R_Bengali), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Full recordings resampled and leveled. Film, captions and poster: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). English commentary: Kokoro af_heart. No affiliation or endorsement implied.
