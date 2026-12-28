import json
import unittest

from analyze import read
from regional.replay import OUTCOMES, scalar, tape
from sentences.prepare import ROOT, digest
from sentences.replay import evaluate, eligible, intent


class TestSentences(unittest.TestCase):
    def test_checks(self):
        self.assertIsNone(intent("Don't cook with sugar."))
        self.assertIsNone(intent("Cook with sugar and fry with garlic."))
        self.assertIsNone(intent("Then add 2 teaspoons of honey to the milk."))
        self.assertIsNone(intent("The alarm clock has been set for tomorrow morning."))
        self.assertEqual(intent("What time is the alarm set for tomorrow morning?"),"when")
        self.assertFalse(eligible(["when","when",None],True))
        self.assertFalse(eligible(["when","when"],False))
        self.assertFalse(eligible(["coat","forecast"],True))

    def test_retained(self):
        results=evaluate(ROOT/"run","cpu")
        self.assertEqual(json.loads(json.dumps(results)),read(ROOT/"matched/results.json"))
        for gate in ("readback","crosscheck"):
            for parts in results[gate]["summary"]["by_profile"].values():
                for policy,scores in parts["all"].items():
                    self.assertEqual(sum(scores[k] for k in OUTCOMES),6144)
                    for k in OUTCOMES:
                        self.assertEqual(scores[k],sum(v[policy][k] for t,v in parts.items() if t!="all"))
        for k,v in read(ROOT/"matched/environment.json")["hashes"].items():
            self.assertEqual(digest(ROOT.parent/k),v)

    def test_movie(self):
        rows={r["id"]:r for r in read(ROOT/"matched/results.json")["cases"]}
        self.assertEqual(len(rows),12)
        for k in ("mix_1","query_1","cook_1"):
            self.assertFalse(rows[k]["passes"]["crosscheck"])
        v={i:(rows[k]["passes"]["crosscheck"],rows[k]["delivered_slots_ok"],*rows[k]["path_ms"])
           for i,k in enumerate(("weather_0","weather_1"))}
        sample=tape("weather",v,8,"routine")
        self.assertEqual(scalar(sample,1200,False),(1,3251))
        self.assertEqual(scalar(sample,1200,True),(4,6506))
