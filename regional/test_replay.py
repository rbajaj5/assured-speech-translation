"""Offline regression tests, including paired RNG, decision ties, loss and shared error."""
import csv
import hashlib
import io
import json
import unittest
from pathlib import Path

from analyze import read
from regional.replay import evaluate, load_evidence, scalar, tape, verify, NEVER

ROOT = Path(__file__).resolve().parent


class Replay(unittest.TestCase):
    def test_reproduces_published_counts(self):
        summary,cases,examples = evaluate(ROOT/"run","cpu")
        saved = ROOT/"matched"
        self.assertEqual(json.loads(json.dumps(summary)),read(saved/"summary.json"))
        self.assertEqual(json.loads(json.dumps(examples)),read(saved/"examples.json"))
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=list(cases[0]))
        writer.writeheader()
        writer.writerows(cases)
        self.assertEqual(buf.getvalue().splitlines(),
                         (saved/"cases.csv").read_text(encoding="utf-8-sig").splitlines())
        for scene, groups in summary["by_profile"].items():
            for key, row in groups["all"].items():
                self.assertEqual(row["played"]+row["no_play"],row["n"])
                self.assertEqual(sum(values[key]["stale"] for topic,values in groups.items()
                                     if topic!="all"),row["stale"])

    def test_profile_pairing(self):
        items,_ = load_evidence(ROOT/"run")
        for k,v in items.items():
            for i in range(30):
                original = tape(k,v,i,"routine")
                for s,changed in [("lost_payload",{1}),("lost_notice",{2}),
                                  ("short_window",{4}),("unchanged",{1,2,3})]:
                    alt = tape(k,v,i,s)
                    self.assertTrue(all(x==y or j in changed for j,(x,y)
                                        in enumerate(zip(original,alt,strict=True))))

    def test_stale_and_lost(self):
        row=(4000,6000,3000,2500,9000,1,1,1,1)
        self.assertEqual(scalar(row,0,False),(1,4000))
        self.assertEqual(scalar(row,0,True),(4,6000))
        self.assertEqual(scalar((4000,NEVER,*row[2:]),0,True),(0,-1))
        self.assertEqual(scalar((4000,NEVER,NEVER,*row[3:]),0,True),(1,4000))
        self.assertEqual(scalar((4000,6000,4000,*row[3:]),0,True),(4,6000))
        self.assertEqual(scalar((4000,4000,NEVER,*row[3:]),0,False),(4,4000))
        self.assertEqual(scalar((4000,6000,5000,4500,*row[4:]),0,True),(2,4000))

    def test_checker_has_no_gold(self):
        msg = dict(target="15 bottles of water", heard="fifteen water bottles",eos=True)
        self.assertTrue(verify([msg,msg]))
        self.assertFalse(verify([msg,dict(msg,heard="50 bottles of water")]))
        self.assertFalse(verify([msg,dict(msg,eos=False)]))
        # Equally accepted if a hidden script actually called for 50. No semantic guarantee.
        self.assertEqual(scalar((50,NEVER,NEVER,NEVER,60,1,0,0,0),0,True),(3,50))

    def test_code_and_audio(self):
        env=read(ROOT/"run/source/environment.json")
        for name,digest in env["script_hashes"].items():
            self.assertEqual(hashlib.sha256((ROOT.parent/name).read_bytes()).hexdigest(),digest)
        original=read(ROOT/"run/direct/environment.json")
        self.assertEqual(original["script_sha256"],env["script_hashes"]["direct.py"])
        _,cases = load_evidence(ROOT/"run")
        self.assertEqual(len(cases),24)
        for a,b in zip(cases[::2],cases[1::2],strict=True):
            self.assertEqual(a["script"]==b["script"],a["topic"]=="blankets")
            self.assertEqual(a["reference"],b["reference"])


if __name__=="__main__":
    unittest.main()
