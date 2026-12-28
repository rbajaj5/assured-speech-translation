# Translation audit

The English target is a review gloss. **Bold** means the three-way gate accepted the candidate, not that a person certified its meaning. Each recording links to the unchanged Bengali audio. Compare the [exact prompts](protocol.py) and [raw generations](run/outputs.json).

## Recognized speech

| Recording and review gloss | Bangla | Alternate | Bangla + key | Alternate + key |
|---|---|---|---|---|
| [cook_0](../sentences/run/source/inputs/cook_0.wav) · Cook it with sugar. | **Cook rice with sugar.** | Take ten grams of sugar. | Make anna with sugar. | Sugar give Anna do. |
| [cook_1](../sentences/run/source/inputs/cook_1.wav) · Cook it for fifteen to twenty minutes. | Cook for 20 minutes from pand. | Run for 15 minutes. | Pond thakee 20 minute rannaa kurno. | Pond theke vis minute ranna kurno. |
| [fry_0](../sentences/run/source/inputs/fry_0.wav) · Fry it with garlic. | Fry with rosun. | Give me 2000 grams. | Bhajun roshun diye. | Rooshun diye bhajun. |
| [fry_1](../sentences/run/source/inputs/fry_1.wav) · Fry it with soy sauce. | Fry it with cumin. | Show us the bajun. | Bolte shoyasus diye bhajun. | Showasus diye bhajun. |
| [mix_0](../sentences/run/source/inputs/mix_0.wav) · Mix icing sugar into it. | Here it is icing sugar. | Are these icing sugar mixtures? | In this, icing sugar mixing. | In that icing sugar mixing. |
| [mix_1](../sentences/run/source/inputs/mix_1.wav) · Then mix two spoonfuls of honey into the milk. | Then mix two chamuz honey into milk. | In Iran, two liters of milk are not mixed. | After that, mix two spoons of milk with honey. | After two cups of honey mixture. |
| [alarm_0](../sentences/run/source/inputs/alarm_0.wav) · Set an alarm for me at seven in the morning. | Set the alarm for morning. | Shakal Chattai amar junno elarm daau. | In the morning, give me an alarm. | Morning my time alarm give. |
| [alarm_1](../sentences/run/source/inputs/alarm_1.wav) · Set an alarm to wake me up in five hours. | After five hours, to see me one | Watch the wall for five hours. | After five hours, show me the view for one | Five hours after me see the wall for one act |
| [weather_0](../sentences/run/source/inputs/weather_0.wav) · Tell me today's weather. | **Tell me the weather today?** | What about today's weather? | **Tell me the weather today?** | **Tell me the weather today?** |
| [weather_1](../sentences/run/source/inputs/weather_1.wav) · Will I need a raincoat today? | Will I need Renkot today? | What are the statistics of Rinkot today? | Will my renkot be needed today? | My what today will be renkot? |
| [query_0](../sentences/run/source/inputs/query_0.wav) · Can you tell me which alarms I have set? | Can you tell me which Alarms set? | What do you say about the set of the amee? | Can you set me the alarm? | You will not be able to say "I" in the set. |
| [query_1](../sentences/run/source/inputs/query_1.wav) · What time is the alarm set for tomorrow morning? | The time for morning of yesterday was given. | Is the current temperature in the afternoon 25 degrees Celsius? | Yesterday morning's time, the pon was given. | Yesterday morning for the pot time the alarm has been given |

## Published transcript

| Recording and review gloss | Bangla | Alternate | Bangla + key | Alternate + key |
|---|---|---|---|---|
| [cook_0](../sentences/run/source/inputs/cook_0.wav) · Cook it with sugar. | **Cook with sugar** | Take ten grams of sugar | **Cook with sugar** | **Sugar add and cook it** |
| [cook_1](../sentences/run/source/inputs/cook_1.wav) · Cook it for fifteen to twenty minutes. | **Cook for 15-20 minutes** | Run for 15-20 minutes | 15-20 minutes runna karon | 15-20 minutes ranna kurn |
| [fry_0](../sentences/run/source/inputs/fry_0.wav) · Fry it with garlic. | Sauté with onions | Give me 200 grams of sugar | Boil with onions | Onion with it, boil |
| [fry_1](../sentences/run/source/inputs/fry_1.wav) · Fry it with soy sauce. | Cook with soy sauce | Give me 1000 grams | Boil with soyasus | Sayaasas diye bhajun |
| [mix_0](../sentences/run/source/inputs/mix_0.wav) · Mix icing sugar into it. | With this, icing sugar mixed | Ising shogar meshan | **In this, mix icing sugar** | In that sugar mixing |
| [mix_1](../sentences/run/source/inputs/mix_1.wav) · Then mix two spoonfuls of honey into the milk. | Then mix 2 teaspoons of honey into the milk. | How much milk in the recipe? 2 teaspoons | After that, mix 2 spoons of honey. | After 2 spoons of honey mixed |
| [alarm_0](../sentences/run/source/inputs/alarm_0.wav) · Set an alarm for me at seven in the morning. | Set an alarm for me at 7 a.m. | What is the population of Junno area? | At 7 a.m. set an alarm for me. | In the morning, give me the alarm. |
| [alarm_1](../sentences/run/source/inputs/alarm_1.wav) · Set an alarm to wake me up in five hours. | Set an alarm to call me after five hours. | For five hours, the wall of the room has no alarm. | Give me an alarm for five hours later to call me. | Five hours after me take the alarm give |
| [weather_0](../sentences/run/source/inputs/weather_0.wav) · Tell me today's weather. | **Tell me the weather today** | What about today's weather? | **Tell me the weather today** | **Tell me the weather today.** |
| [weather_1](../sentences/run/source/inputs/weather_1.wav) · Will I need a raincoat today? | Will I need Renkot today? | What are the statistics for Rinkot today? | Will my renkot be needed today? | My today will be ready |
| [query_0](../sentences/run/source/inputs/query_0.wav) · Can you tell me which alarms I have set? | **Can you tell me what alarms have I set?** | Are you setting the alarm for 8 o'clock? | **Can you tell me what alarms have I set?** | You will set the alarm for me, won't you? |
| [query_1](../sentences/run/source/inputs/query_1.wav) · What time is the alarm set for tomorrow morning? | Was an alarm set for any time in the morning of yesterday? | Is the noon alarm device of the Shakalir Junno in the Shamoir area? | What time alarm was set for yesterday morning? | What time yesterday's alarm was set? |

## Separate script checks

These constructed items do not enter playback.

| Language | Input | English output |
|---|---|---|
| Urdu | <bdi dir="rtl">کیا مجھے آج برساتی کوٹ کی ضرورت ہے؟</bdi> | Do I need raincoat today? |
| Urdu | <bdi dir="rtl">مجھے آج کے موسم کے بارے میں بتاؤ۔</bdi> | Tell me about today's weather. |
| Urdu | <bdi dir="rtl">پندرہ سے بیس منٹ تک پکائیں۔</bdi> | Cook for fifteen to twenty minutes. |
| Urdu | <bdi dir="rtl">لہسن کے ساتھ تلیں۔</bdi> | Fry with cumin. |
| Persian | <bdi dir="rtl">آیا امروز به بارانی نیاز دارم؟</bdi> | Do I need rain today? |
| Persian | <bdi dir="rtl">دربارهٔ هوای امروز به من بگو.</bdi> | Tell me about the today's weather. |
| Persian | <bdi dir="rtl">پانزده تا بیست دقیقه بپزید.</bdi> | Cook for fifteen to twenty minutes. |
| Persian | <bdi dir="rtl">با سیر سرخ کنید.</bdi> | Turn red. |
