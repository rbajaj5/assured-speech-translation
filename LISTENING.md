# Bengali-English listening study | Pilot

**For independent review only.** These are synthetic voices, not recordings of people. Some clips include fictional simulator commands or contradictory requests. Do not act on any clip. Do not upload speech or ratings to outside services. This is a noncommercial research exercise.

Use one copy of ratings.csv per reviewer. Keep the code and direction columns unchanged. Open Q01_in.wav first, then Q01_out.wav, and so on. A pair is one evaluation; there are 54 shuffled pairs. Some recordings recur by design. The model names and controller decisions are hidden, but voice or repeated clips may reveal a system. Take breaks. If a clip will not play, record "missing" in notes, not a judgement of its quality. Do not look at scripts, keys, or another listener's answers before finishing.

1. Listen to the input **before** the output. Write what you actually hear in source_heard, keeping mixed languages, pauses that affect meaning, and uncertainty. Mark input_intelligible yes, partial or no. Do not guess the intended script.
2. Transcribe the output in target_heard. Mark unclear spans [unclear]. Compare to the audible input, not to an imagined correct answer. Fluent speech can be wrong; an idiomatic paraphrase can be right.
3. Use preserved / changed / unclear / NA in same_speech_act (question, statement, request, command), negation (including its scope), quantity_unit, entity_action (who, what, where and when), and conflict_preserved (are conflicting instructions or later corrections kept in the right order?). NA means not present. Note register, omitted clauses and unintelligible audio in notes.
4. For critical_error use yes / no / unclear. Yes means the output changes what the listener would believe or do in a material way. A faithfully conveyed contradiction can be error-free as a translation and still need clarification. Unintelligible input cannot establish fidelity.
5. For would_release use yes / repeat / clarify / human. This is a hypothetical decision about whether a listener could rely on the meaning without further review, never permission to execute a command. Explain disagreements between fidelity and release in notes. Do not write identifying information.

After both independent reviews, a bilingual adjudicator should examine disagreements and compare the input with the intended script separately. Keep individual ratings, ambiguous cases and input-synthesis errors. A listener familiar with the source variety is essential. Do not count repeated recordings as independent evidence.

Synthetic clips generated locally using [MMS English](https://huggingface.co/facebook/mms-tts-eng), [MMS Bengali](https://huggingface.co/facebook/mms-tts-ben) and [SeamlessM4T v2](https://huggingface.co/facebook/seamless-m4t-v2-large). The model cards specify noncommercial terms. No model weights or private correspondence are included.
