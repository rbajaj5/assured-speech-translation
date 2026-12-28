# Can the queue deliver a correction?

[Watch the narrated film](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-semantic.mp4) · [Captions](../videos/bangla-semantic.srt) · [Cue sheet](../videos/semantic-timeline.json) · [Sentence audit](sentences.md) · [CUDA results](matched/results.json)

**Yes, in one setting on this sample.** With Bangla script and a spelling key, the queue delivered 715 final intent matches versus 525 with a fixed timer, a gain of 3.09 percentage points over 6,144 paired schedules. The entire increase came from **one pair** of recordings. Rejecting one borderline translation erased it. Neither alternate spelling condition gained any matches. This is not evidence that a spelling system, region or policy is generally better.

## What changed

We replaced the [previous keyword gate](../multiscript/README.md) with an English semantic consistency check. The intended comparison is timer versus queue **within** a fixed verifier, script, prompt, timing model and speech sample.

- **Same speech.** Six Bangladesh and six West Bengal recordings, arranged as six fictional two-version requests. Topics differ across collections. These are not naturally recorded corrections or matched regional speech. We verified the cached input and output WAVs, direct English candidates, readbacks and recognition evidence from the [speech study](../sentences/README.md). We did not synthesize new Bengali voices or rerun unchanged speech models.
- **Fresh inference.** We ran [Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) on the RTX 5070 Ti Laptop GPU. The checker translated the same Bengali text in its own script and a [hypothetical Perso-Arabic spelling](../script_probe/spelling.py), with and without an identical 72-entry spelling key. It contains no English answers but covers these exact inputs. Nastaliq is only the display style. All 104 generations and EOS flags matched the previous run: 12 × 4 conditions × 2 text sources, plus 8 separate script checks. [Outputs](run/outputs.json) · [Environment](run/environment.json).
- **Gate.** For each candidate, compare direct English text, its English audio readback, and Qwen's English output using [DeBERTa NLI](https://huggingface.co/cross-encoder/nli-deberta-v3-base). Test each pair both ways. Require the minimum of all six entailment scores to be at least 0.70, both generations complete and nonempty text. Also require agreement on recognized number sequences, units, negation and time expressions. [Rules](guard.py) · [Scores and vetoes](nli/scores.json) · [Environment](nli/environment.json). No gold labels, topic IDs, script identifiers or scheduling data enter this decision. The thresholds were set before scoring these pairs, not independently calibrated. The verifier compares English outputs, not English against Bengali. Shared errors can pass.
- **Outcome.** Only the **direct** speech candidate can play. We retained the original independent-of-the-gate [intent scoring rule](../sentences/replay.py): direct text and readback must both match the review label for the final version. This is deliberately the same imperfect proxy across studies, not a native-speaker verdict. The semantic gate does not grade itself. A match is counted per schedule, including silent schedules in the denominator.
- **Queue.** Both policies wait 1.2 s from readiness. The queue vetoes an old version if a replacement notice or a replacement has arrived by playback. A notice alone cannot make the replacement ready. No retrospective knowledge of issue time enters that decision. Stale means a revision was already issued when the original played. A later revision is a separate outcome, as is a current message missing the expected intent.

## Primary results

Recognizer text at **0.70**, original branch latencies held fixed. Each cell compares **fixed timer → queue-aware** over the same 6,144 schedules. Current intent misses were zero in these four rows, not proof that all English was correct.

| Input | Eligible / 12 | Stale | Final match | No playback | Revised later |
|---|---:|---:|---:|---:|---:|
| Bangla | 2 | 306 → 53 | 950 → 950 | 4,659 → 4,912 | 229 |
| Alternate | 1 | 136 → 27 | 462 → 462 | 5,425 → 5,534 | 121 |
| Bangla + key | 2 | 246 → 47 | 525 → 715 | 5,120 → 5,129 | 253 |
| Alternate + key | 1 | 136 → 27 | 462 → 462 | 5,425 → 5,534 | 121 |

The key distinction is **which versions passed together**. Unassisted Bangla passed icing sugar and the forecast in different pairs. Bangla with the key passed the forecast and its raincoat replacement. Both passed two recordings, but only the second could replace one eligible message with another. The two alternate arms passed just the forecast. Unassisted Bangla had the most matches overall, even though the queue added none there. In the [old keyed Bangla test](../multiscript/README.md#results) both policies delivered 462 matches. The relevant queue effect now is 715 minus **525**, not 715 minus 462.

**Replay 8, weather.** Original ready at 2.051 s, change issued at 2.152 s, notice at 2.454 s. The timer plays stale weather at 3.251 s. The queue withholds it, admits the correction at 5.306 s and plays it at 6.506 s. Waiting cost: **3.255 s**. The film identifies each choice with the corresponding original Bengali audio at normal speed on a half-speed simulation clock. [Actual direct forecast candidate](../sentences/run/direct/candidates/weather_0.wav) · [Direct raincoat candidate](../sentences/run/direct/candidates/weather_1.wav).

## Failure cases

In [24 constructed pairs](sentences.md#constructed-diagnostics), the combined rule accepted all 10 paraphrases and blocked all 14 changes. These hand-written, task-informed diagnostics are not a held-out evaluation. The model alone gave “two spoons” versus “two teaspoons” a minimum score of 0.997. The explicit unit check prevented acceptance.

- **Accepted paraphrase:** “What about today's weather?” no longer needs the verb “tell”. This is the first recording to pass without a key in the alternate spelling.
- **Caught addition:** “Cook rice with sugar” disagrees with “Cook with sugar”. The old rule passed it. The added rice came from the independent checker text, not the direct audio. Blocking playback here also loses a potentially useful direct translation.
- **False agreement:** “Here it is icing sugar” versus “Add the icing sugar” scored 0.961. The instruction became a statement. Even the stricter threshold misses this. The delivered direct candidate still receives its original passing intent score.
- **Borderline:** the direct translation and readback say “Do I need a raincoat today?” The keyed Bangla checker says “Will my renkot be needed today?” Minimum 0.7483. This is not strong evidence that the verifier resolved the unknown term. Every gain depends on admitting this comparison. Scores are not calibrated probabilities of fidelity.

## Sensitivity

Bangla + key, changing one condition at a time relative to the main run, except the combined measured-processing diagnostic. All gains are from the weather pair.

| Setting | Timer matches | Queue matches | Change |
|---|---:|---:|---:|
| Minimum 0.50 | 525 | 715 | +190 |
| Minimum 0.70 | 525 | 715 | +190 |
| Minimum 0.90 | 462 | 462 | 0 |
| Measured Qwen and verifier processing | 525 | 773 | +248 |
| Every notice lost | 525 | 580 | +55 |
| Every replacement payload lost | 517 | 517 | 0 |
| Deadline shortened to 4.5 s | 525 | 555 | +30 |

Timing matters. Measured processing uses frozen ASR latency plus this run's Qwen time on the second path. We add the rounded verifier time to **both** branches so their maximum includes the common post-join cost exactly once. The median synchronized verifier time was **24.3 ms** for 48 recognized-speech decisions. Peak allocated verifier memory: 770.4 MiB on CUDA. One timing per case is reused; these are not end-to-end production benchmarks. More delay can change how many updates arrive before playback. It does not show that slower inference is preferable.

**Published transcript diagnostic, not live speech.** Only the second path gets the corpus transcript. Unassisted Bangla matches rose 1,399 → 1,588 but **919 current slot misses** occurred under each policy. Bangla + key rose 1,443 → 1,633 with **456 misses** each. The two alternate conditions gained none. Counts of misses reflect the frozen scoring rule, which can itself reject paraphrases. Retain these misses when interpreting coverage.

**Design bounds.** [Timing engine](../regional/replay.py), seed 281226, six topics × 1,024 schedules, alternating starting versions. Routine revision probability 0.5; issue at 500–6,500 ms; notice delay 50–900 ms; independent notice and payload loss 5% each; jitter 0–2,400 ms per branch; deadline 9.5 s. Five input/timing/threshold settings × four conditions × five network profiles × four policies × 6,144 schedules = **2,457,600 CUDA decisions**. An independent scalar implementation checked each outcome and playback time. Paired transition counts in `changes` compare individual schedules, not just marginal totals. These draws do not create new speakers or supply independent evidence of language generalization.

Next: have bilingual listeners blind to the verifier and script judge each direct candidate and its corroborating text separately, including question versus statement, invented detail and uncertain loanword. Calibrate on different speakers and test on unseen, natural corrections where both versions can pass.

## Reproduce

From the repository root with assertions enabled, use the [previous environment](../multiscript/README.md#timing-and-reproducibility) including Python 3.12, PyTorch, Transformers and SentencePiece. CPU audit with saved evidence, no model download:

```shell
python -X utf8 -m semantic.replay
python -X utf8 -m unittest test_pilot regional.test_replay human.test_replay sentences.test_replay script_probe.test_replay multiscript.test_replay semantic.test_replay
python -X utf8 videos/check.py --semantic
```

Fresh CUDA run, no API keys, new output paths under the repo. The hash and output checks intentionally stop if the speech evidence or generated translations change. Fresh timings can differ. [Replay environment and hashes](matched/environment.json).

```shell
python -X utf8 -m multiscript.fetch
python -X utf8 -m semantic.fetch
python -X utf8 -m multiscript.translate --out repro_semantic/run
python -X utf8 -m semantic.infer --run repro_semantic/run --out repro_semantic/nli
python -X utf8 -m semantic.replay --run repro_semantic/run --nli repro_semantic/nli --out repro_semantic/matched
```

For the retained [film assets](../videos/README.md#production) and [Nastaliq font](../script_probe/README.md), use the same setup as the earlier film. Run `python -m semantic.report`, `python -m semantic.narrate`, `python -m semantic.film --preview` and `python -m semantic.film`. H.264/AAC, 1920×1080, 24 fps, 4,074 frames. CPU rendering and encoding 36.1 s, excluding inference, narration and validation. All six recorded segments correlate above 0.986 with their source WAVs after compression.

## Credits

Bangladesh: [OpenSLR 53](https://www.openslr.org/53/), copyright 2016–2018 Google, Inc., [Oddur Kjartansson, Supheakmungkol Sarin, Knot Pipatsrisawat, Martin Jansche and Linne Ha](https://www.isca-archive.org/sltu_2018/kjartansson18_sltu.html), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). West Bengal: AI4Bharat, Ashwin Sankar et al., [IndicVoices-R](https://github.com/AI4Bharat/IndicVoices-R), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), via [SPRINGLab Bengali mirror](https://huggingface.co/datasets/SPRINGLab/IndicVoices-R_Bengali/tree/0540449f8721bea30e02d43fc8af02703d942023). The latter are restored recordings with a West Bengal state label, not synthetic speech. Region describes collection metadata, not inferred nationality or accent.

[Original identifiers and train offsets](../sentences/run/source/results.json) and [PCM WAV digests](../sentences/run/source/audio_sha256.json) are included. Converted to 16 kHz mono PCM, otherwise uncut. The film adjusts level and sample rate only. Film, captions and poster: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). English narration: [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) af_heart. No translated model audio in the film. Separate English outputs are research artifacts; see linked model terms including Meta's noncommercial licenses. No endorsement implied.
