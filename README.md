# Assured speech translation

## Can the queue deliver a correction?

[![Play the narrated semantic-verifier experiment with Bengali speech and a timed correction](videos/semantic-preview.png)](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-semantic.mp4)

**[Watch or download the video](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-semantic.mp4)** · 2:50 · 1080p · 6.2 MB · [Captions](videos/bangla-semantic.srt) · [Experiment and limitations](semantic/README.md) · [Listen to all 12 sentences](semantic/sentences.md) · [GPU results](semantic/matched/results.json)

**Queue awareness improved final intent matches in one of four settings.** With Bangla script and the spelling key, 190 stale plays became matches and 9 became silence. All 190 gains came from the same forecast and raincoat pair. The other settings only traded stale plays for silence.

| Speech recognizer text | Timer matches | Queue matches | Change |
|---|---:|---:|---:|
| Bangla | 950 | 950 | 0 |
| Hypothetical Perso-Arabic spelling | 462 | 462 | 0 |
| Bangla + spelling key | 525 | 715 | +190 |
| Hypothetical spelling + key | 462 | 462 | 0 |

Each row replays 6,144 matched timing schedules on **12 recordings**, not 6,144 speakers. “Match” uses the existing intent labels for the direct translation and its audio readback, not listener approval. The raincoat correction scored **0.748**. Raising the threshold from **0.70 to 0.90** erased the gain. Unassisted Bangla still had the most total matches in this run.

At **0:09** compare two weather paraphrases. At **0:50** see the verifier catch an invented ingredient, then miss a change in meaning at **1:04**. At **1:39** listen to the two decisions. GPU: RTX 5070 Ti Laptop. CPU render and encode: **36.1 s**, excluding inference, narration and validation.

## Cook or run? Bengali with a multilingual verifier

[![Watch the narrated Qwen3 experiment: the same cooking instruction in two spellings](videos/multi-preview.png)](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-multiscript.mp4)

**[Play or download the film](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-multiscript.mp4)** · 2:47 · 1080p · 6.0 MB · [Captions](videos/bangla-multiscript.srt) · [Experiment](multiscript/README.md) · [Listen and compare all 12 sentences](multiscript/sentences.md)

At **0:05**, hear a cooking instruction from Bangladesh. Given the published transcript in two spellings, Qwen3 kept **15–20 minutes** but changed **cook** to **run** in one. At **0:53**, hear a weather request from West Bengal. At **1:54**, watch a correction arrive before playback.

**What did the queue buy?** With the same 72-entry spelling key, just **one of twelve** recordings passed the three-way language check in each spelling. The queue prevented **109** stale plays, all at the cost of silence. It delivered **no additional final matches**.

| Recognized Bengali, with spelling key | Stale | Final intent match | No playback | Revised after playback |
|---|---:|---:|---:|---:|
| Fixed timer | 136 | 462 | 5,425 | 121 |
| Queue-aware, same wait | 27 | 462 | 5,534 | 121 |

Each spelling produced the same counts on 6,144 simulated schedules, **not** 6,144 speakers. Without the key, the original rule admitted 2/12 in Bangla and 0/12 in the hypothetical Perso-Arabic spelling. [Allowing one plausible paraphrase](multiscript/README.md#what-the-checker-missed) changed the latter to 1/12. This measures one checker, not the quality of a writing system.

GPU translation and queue replay: RTX 5070 Ti Laptop. CPU render and encode: **33.7 s** excluding inference, speech synthesis and validation. [Raw translations](multiscript/run/outputs.json) · [CUDA results](multiscript/matched/results.json) · [Earlier NLLB test](script_probe/README.md)

## Raincoat or rainbow?

[![Play the narrated comparison: Bengali script and a hypothetical Perso-Arabic spelling shown in Nastaliq](videos/script-preview.png)](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-script.mp4)

**[Watch or download the MP4](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-script.mp4)** · 3:00 · 1080p · 6.6 MB · [Captions](videos/bangla-script.srt) · [All 12 comparisons](script_probe/README.md) · [GPU results](script_probe/matched/results.json)

At **0:06**, listen to a speaker from West Bengal ask about a raincoat. The same speech recognizer output, rewritten in a hypothetical Perso-Arabic spelling, led the second translator to ask about a **rainbow**. At **0:47**, hear the cooking instruction from Bangladesh. At **1:45**, follow the timer and the queue through a late correction.

**What changed?** Only the text input to the second translator. The same 12 full recordings, direct English speech outputs and simulated timing schedules were reused. The translator remained configured for Bengali script. Nastaliq is the display style, not what the model reads.

| Verifier text path | Stale plays | Final intent matches | No playback |
|---|---:|---:|---:|
| Bangla script | 418 → 75 | 963 → 1,153 | 4,398 → 4,551 |
| Raw alternate spelling | 0 → 0 | 0 → 0 | 6,144 → 6,144 |
| Converted back to Bangla | 418 → 75 | 963 → 1,153 | 4,398 → 4,551 |
| Remove marks before conversion | 136 → 27 | 462 → 462 | 5,425 → 5,534 |

Each cell shows **timer → queue-aware** over 6,144 matched schedules. Messages revised after playback are [reported separately](script_probe/README.md#results). Raw input failed closed: zero stale plays meant **zero service**. A reversible dictionary restored baseline behavior, not better translation. This stress test of one configuration is not a comparison of communities or writing systems.

[Methods and limitations](script_probe/README.md#design) · [Original voices and credits](sentences/README.md#credits) · [Previous full-sentence film](#can-the-translation-wait)

## Can the translation wait?

[![Play the narrated experiment with full Bengali sentences from Bangladesh and West Bengal](videos/sentences-preview.png)](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-sentences.mp4)

**[Watch the full-sentence film](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-sentences.mp4)** · 3:07 · 1080p · 7.1 MB · [Captions](videos/bangla-sentences.srt) · [Listen to all 12 recordings](sentences/README.md) · [GPU results](sentences/matched/results.json)

At **0:06**, a speaker says two spoonfuls of honey. One translation specifies teaspoons, the other tablespoons. At **1:03**, follow a new request through two playback queues. At **2:02**, a question about an alarm turns into a statement.

The experiment uses **12 full human recordings**, six from [OpenSLR 53](https://www.openslr.org/53/) (Bangladesh) and six from [IndicVoices-R](https://huggingface.co/datasets/SPRINGLab/IndicVoices-R_Bengali) (West Bengal). The English narration is synthetic. The sentences and tasks differ by collection, so these results do not rank regional speech.

| Language check | Playback rule | Already stale | Final intent matched | No playback | Revised later |
|---|---|---:|---:|---:|---:|
| English audio readback | Fixed wait | 959 | 2,423 | 1,883 | 879 |
| English audio readback | Queue-aware | 188 | 2,802 | 2,275 | 879 |
| Also require second translation | Fixed wait | 418 | 963 | 4,398 | 365 |
| Also require second translation | Queue-aware | 75 | 1,153 | 4,551 | 365 |

**The queue helped with late corrections, not mistranslations.** Each row reuses the same 6,144 simulated schedules and 1.2 s wait. With both translation paths required, the queue prevented 343 stale plays: 190 more final matches, all from the weather pair, and 153 more silent outcomes. The stricter queue played nothing in 74.1% of schedules. Matches check selected details, not full fidelity.

[Methods, limitations and credits](sentences/README.md#what-was-tested) · [Reproduce the experiment](sentences/README.md#reproduction) · [Previous short-phrase film](#which-date-should-play)

## Which date should play?

[![Watch the film: speakers from Bangladesh and West Bengal say January 26](videos/human-preview.png)](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-human.mp4)

**[Watch or download the narrated MP4](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-human.mp4)** · 2:48 · 1080p · 6 MB · [Captions](videos/bangla-human.srt) · [Listening guide and sources](human/README.md) · [GPU results](human/matched/results.json)

At **0:03**, hear two people say January 26 in Bengali. At **0:50**, the fixed timer plays the old date while the queue-aware player waits for February 14. At **1:21**, see why checking only a city name can miss a translator's added claim. At **2:26**, listen for পানি and জল in two different contexts.

**What changed?** On 2,048 matched simulated schedules, both policies waited 1.2 seconds per eligible version. Checking the queue for a correction reduced already-stale playback from **467 to 96**. There were **356 more final date or city matches** and **15 more silent outcomes**. When all replacement audio was lost, none of the avoided stale playbacks became final matches.

| Routine schedules, date or city check | Already stale | Revised later | Final value matched | No playback |
|---|---:|---:|---:|---:|
| Timer only | 467 | 560 | 1,021 | 0 |
| Queue-aware | 96 | 560 | 1,377 | 15 |

The Bengali audio comes from [OpenSLR 53](https://www.openslr.org/53/) (Bangladesh) and [IndicVoices-R](https://huggingface.co/datasets/SPRINGLab/IndicVoices-R_Bengali) (West Bengal, restored recordings). The English narrator is synthetic. The timing test reuses **eight excerpts**, not 2,048 speakers. It measures playback decisions, not regional translation quality. The two water excerpts are listening examples only.

[Hear the individual recordings and inspect the stricter check](human/README.md) · [Verify the rerun](human/README.md#reproduction) · [Credits and licenses](human/README.md#recording-credits)

## Earlier synthetic study: Which number should play?

[![Play the narrated film: the timer plays 15 liters, the queue waits for 50](videos/preview.png)](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-queue.mp4)

**[Watch or download the MP4](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-queue.mp4)** · 2:41 · 1080p · 5.7 MB · [Captions](videos/bangla-queue.srt) · [Film notes](videos/README.md)

At **0:26**, hear পানি and জল in two versions of the same sentence. At **1:25**, follow a correction from 15 to 50 liters and hear which number each policy plays. At **1:51**, see when waiting helps and when it leaves listeners with no message.

The two scripts use Bangladesh- and West Bengal-associated wording, read by **one synthetic voice**. They are not recordings of regional accents. A mistake can begin in the synthesized input, before translation.

### The synthetic experiment

**Can an announcement system avoid playing an obsolete message after a correction?** This offline experiment sends paired Bangla messages through two wording agents and a third agent that decides whether to play, wait for a correction, or abstain.

**Result:** in the main synthetic scenario, checking pending revisions reduced stale playback from **1,140 to 151** out of **6,144** matched schedules. It also left **469 more schedules silent**. All 520 additional final-message matches came from just two topics: liters of water and bottles of water. No gain was measured in the other four topics.

This is a test of queue behavior on a tiny synthetic vocabulary. It is not a comparison of people in Bangladesh and India, a field test, a security assessment, or proof of safe translation.

[Read the protocol](regional/README.md) · [Inspect every translation](regional/matched/cases.csv) · [Check the counts](regional/matched/summary.json) · [Replay examples](regional/matched/examples.json) · [Earlier bidirectional pilot](REPORT.md)

### Hear the synthetic inputs

The first two rows differ only in the Bengali word used for water. The English below is the model's intermediate text; the [case table](regional/matched/cases.csv) also includes machine readback from synthesized English audio. These are not human transcripts.

| Synthetic input | English candidate | What to notice |
|---|---|---|
| A: [সকালে পানি আসবে।](regional/run/source/inputs/delivery_0_A.wav) | [The water will come in the morning.](regional/run/direct/candidates/delivery_0_A.wav) | Both the item and time appear. |
| B: [সকালে জল আসবে।](regional/run/source/inputs/delivery_0_B.wav) | [In the morning, when the girl arrives...](regional/run/direct/candidates/delivery_0_B.wav) | Time survives but the item changes. |
| A and B: [পঞ্চাশটি কম্বল আছে।](regional/run/source/inputs/blankets_1_A.wav) | [There are 50 umbrellas.](regional/run/direct/candidates/blankets_1_A.wav) | Both agents made the same error. The intended item was blankets. |

A uses a Bangladesh-associated word, B a West Bengal-associated word. The same synthetic voice reads both. The contrast follows [prior work on Bengali vocabulary, Table 4](https://aclanthology.org/2023.c3nlp-1.8/). The words overlap across communities and cannot identify who is speaking. The scripts need local review.

### What changed when the queue was visible?

Each row uses the same 6,144 routine timing schedules, the same recordings, and the same narrow semantic checks. One playback opportunity per schedule. A pending correction can invalidate an older recording before the replacement audio arrives.

| Policy | Already stale when played | Corrected after playback | Final version with expected slots | No playback |
|---|---:|---:|---:|---:|
| First eligible pair | 877 | 435 | 1,427 | 3,405 |
| Queue-aware, no extra wait | 150 | 435 | 1,960 | 3,599 |
| Fixed 1.2 s wait | 1,140 | 172 | 1,380 | 3,452 |
| Queue-aware, same 1.2 s wait | 151 | 172 | 1,900 | 3,921 |

In this scenario the revision notice mattered more than adding a timer. A longer wait alone can allow a correction to arrive while the player still plans to play the old clip. When every corrected payload was lost, adding awareness to the fixed wait reduced stale playback by 1,004 but did not add a single final match. **Silence is not a successful translation.**

### Does speech change the result?

On the ten paired wording tests (excluding two identical controls), the clean text model preserved the checked concepts on 10/10 for each agent. Speech translation plus readback preserved them on 8/10 for A and 6/10 for B. The verifier required *both* agents to agree, so only 5/10 distinct wording pairs passed. The two identical controls both failed. This is not an estimate of dialect performance. The speech and text systems use different models and the original speech is synthetic.

### Verify the synthetic study locally

Python 3.12 is sufficient to check the retained evidence. No GPU or downloads are required for these two commands. Use a new output directory on subsequent runs.

```shell
python -X utf8 -m unittest -v test_pilot regional.test_replay
python -X utf8 -m regional.replay --device cpu --out verification
```

[GPU instructions and limitations](regional/README.md) · [Setup and earlier speech pilot](PILOT.md) · [Listening rubric](LISTENING.md) · [Original runtime assurance study](https://github.com/rbajaj5/delay-aware-runtime-assurance-lab/tree/main/course_study)

Recorded on a GeForce RTX 5070 Ti Laptop GPU. The timing replay used CUDA tensors checked against a separate scalar implementation for all 122,880 decisions. The six topics and 24 clips are reused, not 122,880 independent language samples. Synthetic outputs are for noncommercial research; see the [model cards and usage notes](regional/README.md#models-and-scope). No live broadcast or actuation.
