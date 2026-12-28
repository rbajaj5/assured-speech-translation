# What passed and what changed?

[Experiment](README.md) · [Model inputs and outputs](run/outputs.json) · [All directed scores](nli/scores.json)

Rows below use recognizer text. The first decision is the old keyword rule; the second is the new system at 0.70. A pass admits the **direct candidate**, not the alternative translation. The minimum score is over six directions, not a probability of correct speech. A separate mismatch in protected details can veto a high score.

## cook_0

[Bengali recording](../sentences/run/source/inputs/cook_0.wav) · [Direct English audio](../sentences/run/direct/candidates/cook_0.wav)

Direct: Cook with sugar / Readback: Cook with sugar.

| Text path | Independent translation | Minimum | Old → new | Vetoes |
|---|---|---:|---|---|
| Bangla | Cook rice with sugar. | 0.0004 | Pass → Hold | entailment |
| Alternate | Take ten grams of sugar. | 0.0005 | Hold → Hold | numbers, units, entailment |
| Bangla + key | Make anna with sugar. | 0.0038 | Hold → Hold | entailment |
| Alternate + key | Sugar give Anna do. | 0.0043 | Hold → Hold | entailment |

## cook_1

[Bengali recording](../sentences/run/source/inputs/cook_1.wav) · [Direct English audio](../sentences/run/direct/candidates/cook_1.wav)

Direct: Cook for 15 to 20 minutes / Readback: Cook for 15 to 20 minutes.

| Text path | Independent translation | Minimum | Old → new | Vetoes |
|---|---|---:|---|---|
| Bangla | Cook for 20 minutes from pand. | 0.0010 | Hold → Hold | numbers, entailment |
| Alternate | Run for 15 minutes. | 0.0002 | Hold → Hold | numbers, entailment |
| Bangla + key | Pond thakee 20 minute rannaa kurno. | 0.0166 | Hold → Hold | numbers, entailment |
| Alternate + key | Pond theke vis minute ranna kurno. | 0.0015 | Hold → Hold | numbers, entailment |

## fry_0

[Bengali recording](../sentences/run/source/inputs/fry_0.wav) · [Direct English audio](../sentences/run/direct/candidates/fry_0.wav)

Direct: Roast with garlic / Readback: Roast with garlic.

| Text path | Independent translation | Minimum | Old → new | Vetoes |
|---|---|---:|---|---|
| Bangla | Fry with rosun. | 0.0121 | Hold → Hold | entailment |
| Alternate | Give me 2000 grams. | <0.0001 | Hold → Hold | numbers, units, entailment |
| Bangla + key | Bhajun roshun diye. | 0.0297 | Hold → Hold | entailment |
| Alternate + key | Rooshun diye bhajun. | 0.1016 | Hold → Hold | entailment |

## fry_1

[Bengali recording](../sentences/run/source/inputs/fry_1.wav) · [Direct English audio](../sentences/run/direct/candidates/fry_1.wav)

Direct: Fry with soy sauce / Readback: fry with soy sauce

| Text path | Independent translation | Minimum | Old → new | Vetoes |
|---|---|---:|---|---|
| Bangla | Fry it with cumin. | <0.0001 | Hold → Hold | entailment |
| Alternate | Show us the bajun. | 0.0009 | Hold → Hold | entailment |
| Bangla + key | Bolte shoyasus diye bhajun. | 0.0098 | Hold → Hold | entailment |
| Alternate + key | Showasus diye bhajun. | 0.0074 | Hold → Hold | entailment |

## mix_0

[Bengali recording](../sentences/run/source/inputs/mix_0.wav) · [Direct English audio](../sentences/run/direct/candidates/mix_0.wav)

Direct: Add the icing sugar. / Readback: Add the icing sugar.

| Text path | Independent translation | Minimum | Old → new | Vetoes |
|---|---|---:|---|---|
| Bangla | Here it is icing sugar. | 0.9607 | Hold → Pass | None |
| Alternate | Are these icing sugar mixtures? | 0.0143 | Hold → Hold | entailment |
| Bangla + key | In this, icing sugar mixing. | 0.1116 | Hold → Hold | entailment |
| Alternate + key | In that icing sugar mixing. | 0.0830 | Hold → Hold | entailment |

## mix_1

[Bengali recording](../sentences/run/source/inputs/mix_1.wav) · [Direct English audio](../sentences/run/direct/candidates/mix_1.wav)

Direct: Then add 2 teaspoons of honey to the milk. / Readback: Then add 2 teaspoons of honey to the milk.

| Text path | Independent translation | Minimum | Old → new | Vetoes |
|---|---|---:|---|---|
| Bangla | Then mix two chamuz honey into milk. | 0.0410 | Hold → Hold | units, entailment |
| Alternate | In Iran, two liters of milk are not mixed. | <0.0001 | Hold → Hold | units, negation, entailment |
| Bangla + key | After that, mix two spoons of milk with honey. | 0.0150 | Hold → Hold | units, entailment |
| Alternate + key | After two cups of honey mixture. | 0.0033 | Hold → Hold | units, entailment |

## alarm_0

[Bengali recording](../sentences/run/source/inputs/alarm_0.wav) · [Direct English audio](../sentences/run/direct/candidates/alarm_0.wav)

Direct: At 7 am, set the alarm for me. / Readback: At 7M, set the alarm for me.

| Text path | Independent translation | Minimum | Old → new | Vetoes |
|---|---|---:|---|---|
| Bangla | Set the alarm for morning. | 0.0058 | Hold → Hold | numbers, time, entailment |
| Alternate | Shakal Chattai amar junno elarm daau. | 0.0030 | Hold → Hold | numbers, time, entailment |
| Bangla + key | In the morning, give me an alarm. | 0.0002 | Hold → Hold | numbers, time, entailment |
| Alternate + key | Morning my time alarm give. | 0.0005 | Hold → Hold | numbers, time, entailment |

## alarm_1

[Bengali recording](../sentences/run/source/inputs/alarm_1.wav) · [Direct English audio](../sentences/run/direct/candidates/alarm_1.wav)

Direct: After 5 hours, give me an alarm to call me back. / Readback: After five hours, give me an alarm to call me back.

| Text path | Independent translation | Minimum | Old → new | Vetoes |
|---|---|---:|---|---|
| Bangla | After five hours, to see me one | 0.0021 | Hold → Hold | numbers, entailment |
| Alternate | Watch the wall for five hours. | 0.0003 | Hold → Hold | entailment |
| Bangla + key | After five hours, show me the view for one | <0.0001 | Hold → Hold | numbers, entailment |
| Alternate + key | Five hours after me see the wall for one act | 0.0002 | Hold → Hold | numbers, entailment |

## weather_0

[Bengali recording](../sentences/run/source/inputs/weather_0.wav) · [Direct English audio](../sentences/run/direct/candidates/weather_0.wav)

Direct: Tell me about today's weather. / Readback: Tell me about today's weather.

| Text path | Independent translation | Minimum | Old → new | Vetoes |
|---|---|---:|---|---|
| Bangla | Tell me the weather today? | 0.9924 | Pass → Pass | None |
| Alternate | What about today's weather? | 0.9924 | Hold → Pass | None |
| Bangla + key | Tell me the weather today? | 0.9924 | Pass → Pass | None |
| Alternate + key | Tell me the weather today? | 0.9924 | Pass → Pass | None |

## weather_1

[Bengali recording](../sentences/run/source/inputs/weather_1.wav) · [Direct English audio](../sentences/run/direct/candidates/weather_1.wav)

Direct: Do I need a raincoat today? / Readback: Do I need a raincoat today?

| Text path | Independent translation | Minimum | Old → new | Vetoes |
|---|---|---:|---|---|
| Bangla | Will I need Renkot today? | 0.0578 | Hold → Hold | entailment |
| Alternate | What are the statistics of Rinkot today? | <0.0001 | Hold → Hold | entailment |
| Bangla + key | Will my renkot be needed today? | 0.7483 | Hold → Pass | None |
| Alternate + key | My what today will be renkot? | 0.0003 | Hold → Hold | entailment |

## query_0

[Bengali recording](../sentences/run/source/inputs/query_0.wav) · [Direct English audio](../sentences/run/direct/candidates/query_0.wav)

Direct: What can you say? What alarm did I set? / Readback: What can you say? What alarm did I set?

| Text path | Independent translation | Minimum | Old → new | Vetoes |
|---|---|---:|---|---|
| Bangla | Can you tell me which Alarms set? | 0.0238 | Hold → Hold | entailment |
| Alternate | What do you say about the set of the amee? | 0.0225 | Hold → Hold | entailment |
| Bangla + key | Can you set me the alarm? | 0.0002 | Hold → Hold | entailment |
| Alternate + key | You will not be able to say "I" in the set. | <0.0001 | Hold → Hold | negation, entailment |

## query_1

[Bengali recording](../sentences/run/source/inputs/query_1.wav) · [Direct English audio](../sentences/run/direct/candidates/query_1.wav)

Direct: The alarm clock has been set for tomorrow morning. / Readback: The alarm clock has been set for tomorrow morning.

| Text path | Independent translation | Minimum | Old → new | Vetoes |
|---|---|---:|---|---|
| Bangla | The time for morning of yesterday was given. | <0.0001 | Hold → Hold | time, entailment |
| Alternate | Is the current temperature in the afternoon 25 degrees Celsius? | <0.0001 | Hold → Hold | numbers, time, entailment |
| Bangla + key | Yesterday morning's time, the pon was given. | <0.0001 | Hold → Hold | time, entailment |
| Alternate + key | Yesterday morning for the pot time the alarm has been given | <0.0001 | Hold → Hold | time, entailment |

## Constructed diagnostics

Not played in the timing simulation. Expected labels are design choices.

| Pair | Input | Variant | Minimum | Expected | Observed | Vetoes |
|---|---|---|---:|---|---|---|
| forecast | Tell me about today's weather. | What about today's weather? | 0.9970 | Pass | Pass | None |
| coat | Do I need a raincoat today? | Will I need a raincoat today? | 0.9972 | Pass | Pass | None |
| duration | Cook for 15 to 20 minutes. | Cook it for fifteen to twenty minutes. | 0.9964 | Pass | Pass | None |
| word order | Add the sugar to the bowl. | Put the sugar into the bowl. | 0.9984 | Pass | Pass | None |
| meeting | The meeting starts at noon. | The meeting begins at noon. | 0.9977 | Pass | Pass | None |
| permute | The red bag is on the desk. | On the desk is a red bag. | 0.9980 | Pass | Pass | None |
| rephrase | We need a bigger box. | We require a larger box. | 0.9985 | Pass | Pass | None |
| request | Please shut the window. | Close the window, please. | 0.9982 | Pass | Pass | None |
| clock | Set an alarm for 7 a.m. | Set the alarm for seven AM. | 0.9976 | Pass | Pass | None |
| negative | Don't open the gate. | Do not open the gate. | 0.9981 | Pass | Pass | None |
| extra ingredient | Cook with sugar. | Cook rice with sugar. | 0.0004 | Hold | Hold | entailment |
| action | Cook for 15 to 20 minutes. | Run for 15 to 20 minutes. | <0.0001 | Hold | Hold | entailment |
| unit | Add two spoons of honey. | Add two teaspoons of honey. | 0.9968 | Hold | Hold | units |
| quantity | Bring fifteen liters. | Bring fifty liters. | <0.0001 | Hold | Hold | numbers, entailment |
| range | Cook for 15 to 20 minutes. | Cook for 20 minutes. | 0.1094 | Hold | Hold | numbers, entailment |
| negation | Open the gate. | Do not open the gate. | <0.0001 | Hold | Hold | negation, entailment |
| day | What is today's forecast? | What is tomorrow's forecast? | <0.0001 | Hold | Hold | time, entailment |
| request or fact | Is the meeting canceled? | The meeting is canceled. | 0.0030 | Hold | Hold | entailment |
| direction | Lee will send the note to Sam. | Sam will send the note to Lee. | <0.0001 | Hold | Hold | entailment |
| ingredient | Fry with garlic. | Fry with onions. | 0.0003 | Hold | Hold | entailment |
| unrelated | Will I need a raincoat today? | What are today's weather statistics? | <0.0001 | Hold | Hold | entailment |
| measurement scope | Mix two spoons of honey into milk. | Mix two spoons of milk into honey. | <0.0001 | Hold | Hold | entailment |
| operation | Set an alarm for tomorrow. | Which alarm did I set for tomorrow? | 0.0108 | Hold | Hold | entailment |
| omission | Please bring a blue bag. | Please bring a bag. | 0.0002 | Hold | Hold | entailment |
