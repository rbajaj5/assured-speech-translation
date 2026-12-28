"""Test gate behavior, the saved artifacts, and CPU/GPU playback parity."""
import json
import unittest
from .guard import decision, pairs, signature
from .replay import ROOT, read, digest, evaluate, ARMS
from regional.replay import OUTCOMES


class SemanticTests(unittest.TestCase):
    def test_veto(self):
        base="Cook for fifteen minutes."
        for t in ("Cook for 50 minutes.","Cook for 15 hours.","Don't cook for 15 minutes.",
                  "Cook for 15 minutes tomorrow."):
            self.assertFalse(decision([base,t],[1,1])[0])
        self.assertTrue(decision([base,"Cook it for 15 minutes."],[.7,.99])[0])
        self.assertFalse(decision([base,base],[.99,.69])[0])
        self.assertFalse(decision([base,base],[1,1],False)[0])
        self.assertFalse(decision([base,base],[1,float("nan")])[0])
        self.assertFalse(decision(["",""],[1,1])[0])
        self.assertEqual(signature("Set at 7 a.m."),signature("Set at seven AM."))
        self.assertEqual(pairs("abc"),[("a","b"),("b","a"),("a","c"),("c","a"),("b","c"),("c","b")])
        with self.assertRaises(ValueError):
            decision(["a","b","c"],[1,1])

    def test_cache(self):
        for name,h in read(ROOT/"matched/environment.json")["hashes"].items():
            self.assertEqual(digest(ROOT.parent/name),h)
        data=read(ROOT/"matched/results.json")
        self.assertEqual(json.loads(json.dumps(evaluate(ROOT/"run",ROOT/"nli","cpu"))),data)
        self.assertEqual(len(data["controls"]),24)
        self.assertTrue(all(c["accepted"]==c["expected"] for c in data["controls"]))

    def test_totals_and_cases(self):
        results=read(ROOT/"matched/results.json")["experiments"]
        for arms in results.values():
            self.assertEqual(set(arms),set(ARMS))
            for r in arms.values():
                self.assertEqual(len(r["cases"]),12)
                for profile in r["summary"]["by_profile"].values():
                    for pol,stats in profile["all"].items():
                        self.assertEqual(sum(stats[o] for o in OUTCOMES),6144)
                        for o in OUTCOMES:
                            self.assertEqual(stats[o],sum(tab[pol][o] for k,tab in profile.items() if k!="all"))
        r=results["asr"]["bangla_key"]
        self.assertEqual(r["changes"],{"stale to final_slot_match":190,"stale to no_play":9})
        self.assertEqual(results["strict"]["bangla_key"]["changes"],{"stale to no_play":109})
        for arm in ARMS:
            eligible=lambda mode:{c["id"] for c in results[mode][arm]["cases"] if c["eligible"]}
            self.assertTrue(eligible("strict")<=eligible("asr")<=eligible("loose"))
            self.assertEqual(eligible("measured"),eligible("asr"))
            if arm!="bangla_key":
                self.assertNotIn("stale to final_slot_match",results["asr"][arm]["changes"])
