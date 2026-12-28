"""English-only consistency gate. No source, topic, locale, labels or timing information."""
import re
from itertools import combinations

PRIMARY=.70
THRESHOLDS=(.50,PRIMARY,.90)
NUMBERS=dict(zip("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split(),map(str,range(21))))
UNITS={
    **{u+s:u for u in ("hour","second","minute","day","spoon","teaspoon","tablespoon","cup","liter","gram","kilogram") for s in ("","s")},
    "mins":"minute","min":"minute","spoonful":"spoon","spoonfuls":"spoon",
    "litres":"liter","litre":"liter","tsp":"teaspoon","tbsp":"tablespoon","kg":"kilogram",
}
NEG={"no","not","never","without","none","neither","nothing","cannot","cancel","stop"}
TIME={"today","tomorrow","yesterday","morning","evening","afternoon","tonight","am","pm","noon","midnight"}


def signature(s):
    t=re.sub(r"\b([ap])\.\s*m\.?",r"\1m",s.lower().replace("’","'"))
    words=re.findall(r"[a-z]+(?:'[a-z]+)?|\d+(?:\.\d+)?",t.replace("'s",""))
    return {
        "numbers":[NUMBERS.get(w,w) for w in words if w in NUMBERS or w[0].isdigit()],
        "units":[UNITS[w] for w in words if w in UNITS],
        "negation":any(w in NEG or w.endswith("n't") for w in words),
        "time":sorted(set(words)&TIME)
    }


def pairs(texts):
    return [(texts[i],texts[j]) for a,b in combinations(range(len(texts)),2)
            for i,j in ((a,b),(b,a))]


def decision(texts, scores, complete=True, threshold=PRIMARY):
    if len(texts)<2 or len(scores)!=len(texts)*(len(texts)-1):
        raise ValueError("Every pair needs both directions")
    reasons=[]
    if not complete or not all(t.strip() for t in texts):
        reasons.append("incomplete")
    slots=list(map(signature,texts))
    for feature in slots[0]:
        if any(s[feature]!=slots[0][feature] for s in slots[1:]):
            reasons.append(feature)
    if not all(threshold<=p<=1 for p in scores):
        reasons.append("entailment")
    return not reasons,reasons


# Hand-built diagnostics, not independent or used as training data.
CONTROLS=[
    ("forecast",True,"Tell me about today's weather.","What about today's weather?"),
    ("coat",True,"Do I need a raincoat today?","Will I need a raincoat today?"),
    ("duration",True,"Cook for 15 to 20 minutes.","Cook it for fifteen to twenty minutes."),
    ("word order",True,"Add the sugar to the bowl.","Put the sugar into the bowl."),
    ("meeting",True,"The meeting starts at noon.","The meeting begins at noon."),
    ("permute",True,"The red bag is on the desk.","On the desk is a red bag."),
    ("rephrase",True,"We need a bigger box.","We require a larger box."),
    ("request",True,"Please shut the window.","Close the window, please."),
    ("clock",True,"Set an alarm for 7 a.m.","Set the alarm for seven AM."),
    ("negative",True,"Don't open the gate.","Do not open the gate."),
    ("extra ingredient",False,"Cook with sugar.","Cook rice with sugar."),
    ("action",False,"Cook for 15 to 20 minutes.","Run for 15 to 20 minutes."),
    ("unit",False,"Add two spoons of honey.","Add two teaspoons of honey."),
    ("quantity",False,"Bring fifteen liters.","Bring fifty liters."),
    ("range",False,"Cook for 15 to 20 minutes.","Cook for 20 minutes."),
    ("negation",False,"Open the gate.","Do not open the gate."),
    ("day",False,"What is today's forecast?","What is tomorrow's forecast?"),
    ("request or fact",False,"Is the meeting canceled?","The meeting is canceled."),
    ("direction",False,"Lee will send the note to Sam.","Sam will send the note to Lee."),
    ("ingredient",False,"Fry with garlic.","Fry with onions."),
    ("unrelated",False,"Will I need a raincoat today?","What are today's weather statistics?"),
    ("measurement scope",False,"Mix two spoons of honey into milk.","Mix two spoons of milk into honey."),
    ("operation",False,"Set an alarm for tomorrow.","Which alarm did I set for tomorrow?"),
    ("omission",False,"Please bring a blue bag.","Please bring a bag.")
]
