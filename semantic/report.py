"""Produce an inspectable per-sentence report from retained scores."""
from .replay import ROOT, ARMS, OLD, read

NAMES=["Bangla","Alternate","Bangla + key","Alternate + key"]


def report():
    rows=read(ROOT/"nli/scores.json")
    old=read(OLD/"matched/results.json")
    results=read(ROOT/"matched/results.json")
    text=["# What passed and what changed?","",
          "[Experiment](README.md) · [Model inputs and outputs](run/outputs.json) · [All directed scores](nli/scores.json)","",
          "Rows below use recognizer text. The first decision is the old keyword rule; the second is "
          "the new system at 0.70. A pass admits the **direct candidate**, not the alternative translation. "
          "The minimum score is over six directions, not a probability of correct speech. "
          "A separate mismatch in protected details can veto a high score.",""]
    def verdict(b):
        return "Pass" if b else "Hold"
    def score(r):
        p=min(r["entailment"])
        return f"{p:.4f}" if p>=.0001 else "<0.0001"
    for i,case in enumerate(results["experiments"]["asr"]["bangla"]["cases"]):
        k=case["id"]
        subset=[r for r in rows if r["source"]=="asr" and r["id"]==k]
        assert [r["arm"] for r in subset]==list(ARMS)
        a,b,_=subset[0]["texts"]
        text.extend([f"## {k}","",f"[Bengali recording](../sentences/run/source/inputs/{k}.wav) · "
                     f"[Direct English audio](../sentences/run/direct/candidates/{k}.wav)","",
                     f"Direct: {a} / Readback: {b}","",
                     "| Text path | Independent translation | Minimum | Old → new | Vetoes |","|---|---|---:|---|---|"])
        for arm,name,r in zip(ARMS,NAMES,subset,strict=True):
            prior=old["asr"][arm]["cases"][i]
            assert prior["id"]==k
            text.append(f'| {name} | {r["texts"][2]} | {score(r)} | {verdict(prior["eligible"])} → '
                        f'{verdict(r["accepted"])} | {", ".join(r["reasons"]) or "None"} |')
        text.append("")
    text.extend(["## Constructed diagnostics","","Not played in the timing simulation. Expected labels are design choices.",
              "","| Pair | Input | Variant | Minimum | Expected | Observed | Vetoes |","|---|---|---|---:|---|---|---|"])
    for row,c in zip([r for r in rows if r["source"]=="control"],results["controls"],strict=True):
        assert row["id"]==c["name"]
        a,b=row["texts"]
        text.append(f'| {row["id"]} | {a} | {b} | {score(row)} | {verdict(c["expected"])} | '
                    f'{verdict(row["accepted"])} | {", ".join(row["reasons"]) or "None"} |')
    return "\n".join(text)+"\n"


if __name__=="__main__":
    (ROOT/"sentences.md").write_text(report(),encoding="utf8")
