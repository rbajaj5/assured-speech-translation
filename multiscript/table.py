"""Regenerate the sentence-by-sentence audit. Run from the repo root."""
from .protocol import ARMS, ROOT
from .replay import checked
from analyze import read


def markdown():
    outputs=checked(ROOT/"run")
    evidence=read(ROOT/"matched/results.json")
    lines=["# Translation audit","",
           "The English target is a review gloss. **Bold** means the three-way gate accepted the candidate, "
           "not that a person certified its meaning. Each recording links to the unchanged Bengali audio. "
           "Compare the [exact prompts](protocol.py) and [raw generations](run/outputs.json).",""]
    originals=read(ROOT.parent/"sentences/run/source/results.json")
    for stream,header in (("asr","Recognized speech"),("transcript","Published transcript")):
        lines.extend(["## "+header,"",
                      "| Recording and review gloss | Bangla | Alternate | Bangla + key | Alternate + key |",
                      "|---|---|---|---|---|"])
        for i,r in enumerate(originals):
            k=r["id"]
            cells=[f'[{k}](../sentences/run/source/inputs/{k}.wav) · {r["gloss"]}']
            for arm in ARMS:
                mt=outputs[k,stream,arm]
                case=evidence[stream][arm]["cases"][i]
                assert case["id"]==k
                value=mt["output"].replace("|","&#124;").replace("\n","<br>")
                cells.append(f"**{value}**" if case["eligible"] else value)
            lines.append("| "+" | ".join(cells)+" |")
        lines.append("")
    lines+=["## Separate script checks","","These constructed items do not enter playback.",
            "","| Language | Input | English output |","|---|---|---|"]
    for (k,stream,lang),r in outputs.items():
        if stream=="control":
            lines.append(f'| {lang} | <bdi dir="rtl">{r["input"]}</bdi> | {r["output"]} |')
    return "\n".join(lines)+"\n"


if __name__=="__main__":
    (ROOT/"sentences.md").write_text(markdown(),encoding="utf8")
