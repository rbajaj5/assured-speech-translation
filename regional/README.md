# Three agents, one playback decision

**Question.** Does knowing that a correction is pending prevent an old message from playing, beyond the effect of waiting equally long? This is an exploratory civilian simulation, not a registered trial. No native listener rated the audio. The verifier was written after inspecting model outputs; its semantic checks are in-sample.

## Three roles

1. **A** renders a structured message with পানি (পানির in the genitive), a Bangladesh-oriented wording choice.
2. **B** renders the same message with জল (জলের), a West Bengal-oriented choice. Scripts share voice, per-pair synthesis seed and meaning. Neither is a model trained on a region. The [C3NLP paper, Table 4](https://aclanthology.org/2023.c3nlp-1.8/) motivates a lexical probe, not speaker identification.
3. **C** checks the two English model texts and the two English speech readbacks. All four must give identical sets of recognized anchors, no recognized negation, one value and an object (water or blanket). Both generators must terminate. If eligible, A's audio is selected by a fixed tie-break. The queue policy can veto an outdated revision. These are software roles using pretrained speech components, not three independently trained LLMs.

Five lexical topics (volume, distribution day, temperature, bottles, delivery time) and a sixth identical control (blankets) each have two revisions. Input templates, expected values, timing records and SHA-256 hashes are in [run/source](run/source); generated audio, token IDs and English observer outputs are in [run/direct](run/direct). [See all 24 rows](matched/cases.csv). For every phrase NLLB also translates the clean script. This is a descriptive control, not a causal estimate of speech degradation. Control items use identical input bytes by design, not independent speakers.

**Evaluation only:** exact equality of a small set of objects, units and values against the authored template. The evaluation code verifies these slots against the English reference. It does not assess full meaning, intent, fluency or pronunciation. C has no access to expected labels. Shared errors outside the vocabulary can slip through: both speakers could say “15 bottles of water” when 50 were intended. Both actually rendered “50 blankets” as “50 umbrellas”; the object whitelist blocked that particular pair. Agreement and correctness are not interchangeable. Different neural voices or spontaneous speech could change every count.

## Replay rules

Matched synthetic timing from [replay.py](replay.py), seed 281226, 1,024 draws per topic per profile. Odd/even index alternates the initial version. Each draw contains at most one correction, to the opposite version. A logical pair becomes available at the slower agent's measured speech-generation plus machine-readback time, with independent discrete uniform 0–2,400 ms extra delays per agent. Measurements are single warmed offline calls on one laptop. Parallel workers are *modeled*, not timed concurrently. Input synthesis, playback duration and human review time are not counted. A deadline constrains **playback start**, not completion.

In the routine profile a correction is issued with probability 0.5 at a uniform integer time from 500 to 6,500 ms. Its notice takes 50–900 ms; independent losses are 5% for notice and 5% for corrected audio. The corrected pair's clock starts at issue. Deadline: 9,500 ms. These are invented stress conditions, not estimates for any country. The four other profiles each change one setting: no corrections, all notices lost, all corrected payloads lost, or a 4,500 ms deadline. Matched pseudorandom draws are consumed even when unused. No real communications were intercepted or broadcast.

Every policy applies the same language checks. First-ready and fixed-wait choose the first eligible candidate after zero or 1,200 ms of additional wait. Queue-aware variants add a revision check at that instant. A received notice **or** a newer payload invalidates an old clip even if the newer version fails review. A tie goes to the new version. No notices from the future are visible. A missed deadline or no eligible message means silence. A message played before the issue time is counted separately from one already stale at playback. The evaluator, not C, sees actual issue time. A final match is the latest issued version with expected text and readback slots in both arms, by deadline. A fifth outcome, current version with wrong slots, was zero here; the tests include a constructed miss. The deadline is a simulation parameter, not a recommended warning protocol.

## Failure and availability tradeoff

All rows compare equal 1.2-second waits. Each cell is **blind → aware**, out of 6,144 paired draws.

| Profile | Stale at play | Final match | No play | Later revised |
|---|---:|---:|---:|---:|
| No change | 0 → 0 | 2,560 → 2,560 | 3,584 → 3,584 | 0 → 0 |
| Routine | 1,140 → 151 | 1,380 → 1,900 | 3,452 → 3,921 | 172 → 172 |
| All notices lost | 1,140 → 990 | 1,380 → 1,486 | 3,452 → 3,496 | 172 → 172 |
| All corrected payloads lost | 1,163 → 159 | 1,225 → 1,225 | 3,584 → 4,588 | 172 → 172 |
| Short deadline | 34 → 7 | 36 → 36 | 6,052 → 6,079 | 22 → 22 |

[Full results by topic and policy](matched/summary.json) · [Selected traces](matched/examples.json). In the routine fixed comparison median time **among played clips** was 5,845 vs 6,085 ms. This is conditional on different subsets, not an individual waiting penalty. All additional final matches came from volume (+261) and bottles (+259), the only two topics eligible in both versions. There is no estimated benefit for either population. With no correction the controller still withheld 3,584 trials because the language gate rejected 7/12 pairs.

**Trace:** routine, volume, draw 0. The message changes from 15 to 50 liters at 1,912 ms. The notice arrives at 2,742 ms. The old pair is ready at 4,043 ms. Fixed wait would play it at 5,243 ms. The replacement is ready at 5,257 ms; queue-aware plus wait plays it at 6,457 ms. Compare the [old](run/direct/candidates/volume_0_A.wav) and [new](run/direct/candidates/volume_1_A.wav) recordings.

Trace arrays are [old ready, new ready, notice, true issue, deadline, old eligible, new eligible, old slots correct, new slots correct], times in ms. 10,000,000 is a missing-event sentinel; −1 means no playback. Outcomes are [category, play time]. Raw timings and units are stored in [source](run/source/results.json), [generator](run/direct/raw.json), and [observer](run/direct/observer.json). Per-clip measurements were replayed rather than repeatedly benchmarking a power-variable GPU.

## Reproduction

Run from the repository root using Python 3.12 without optimization. [Install the environment and local model caches](../PILOT.md) first for CUDA inference. Keep the GPU free and run steps sequentially. Use new folders; the scripts reject overwriting evidence.

```shell
python -X utf8 -m regional.agents prepare --out repro_region
python -X utf8 -m regional.agents translate --out repro_region
python -X utf8 -m regional.agents observe --out repro_region
python -X utf8 -m regional.replay --device cuda --run repro_region --out repro_scores
```

To verify the published timing comparison without resynthesizing, run `python -X utf8 -m regional.replay --device cuda --out verification`. Replace cuda with cpu for a standard-library replay. The published records used `regional/run` and `regional/matched`. Fresh model timings will change the simulated counts. CUDA outcomes and playback times are compared against a separate CPU event loop before saving results. Tests also compare against the original records. Keep `.gitattributes` for byte hashes. No paid services, human recordings or training.

## Models and scope

[Meta MMS Bengali](https://huggingface.co/facebook/mms-tts-ben) supplied one synthetic voice; [SeamlessM4T v2 large](https://huggingface.co/facebook/seamless-m4t-v2-large) translated to English speech with intermediate text; [Whisper medium](https://github.com/openai/whisper) transcribed the output independently of that decoder; [NLLB-200 distilled 600M](https://huggingface.co/facebook/nllb-200-distilled-600M) provided text control. Meta cards specify [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/); consult the source terms for reuse. No weights are redistributed. Hardware and revisions: [input](run/source/environment.json), [translator](run/direct/environment.json), [observer](run/direct/observer.json).

The [earlier civilian examples](../civilian_drill/audio) include 16 bilingual clips and machine readbacks. They were not used to inflate the regional sample. The [earlier pilot](../REPORT.md) concerns a different verifier. This study does not establish which channel is used more in any organization. Next: independent bilingual listeners in both communities, natural voices, held-out vocabulary, realistic arrival traces, and a verified escalation option when silence would be costly.
