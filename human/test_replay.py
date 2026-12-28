import hashlib
import json
import unittest

from analyze import read
from human.replay import ROOT, evaluate, agree, parse
from regional.replay import OUTCOMES


class RecordingTest(unittest.TestCase):
    def test_agreement_without_reference(self):
        pair = [dict(target="January 26",heard="January 26th.",eos=True)]*2
        self.assertTrue(agree(pair,True))
        self.assertFalse(agree(pair[:1],False))
        for update in [dict(eos=False),dict(heard="February 14"),dict(heard="Not January 26")]:
            self.assertFalse(agree([pair[0],dict(pair[1],**update)],False))
        self.assertIsNone(parse("London and Dubai",False))
        self.assertIsNone(parse("London is the capital of England.",True))
        self.assertEqual(parse("London is the capital of England.",False),"london")
        self.assertEqual(parse("The city of London",True),"london")

    def test_reproduce_and_account_for_every_tape(self):
        data = evaluate(ROOT/"recordings","cpu")
        self.assertEqual(json.loads(json.dumps(data)),read(ROOT/"matched/results.json"))
        for gate in ["slot","strict"]:
            for scene in data[gate]["summary"]["by_profile"].values():
                for policy,counts in scene["all"].items():
                    self.assertEqual(sum(counts[k] for k in OUTCOMES),2048)
                    for k in OUTCOMES:
                        self.assertEqual(counts[k],scene["city"][policy][k]+scene["date"][policy][k])
        self.assertEqual(sum(c.get("slot_pass",False) for c in data["cases"]),8)
        self.assertEqual(sum(c.get("strict_pass",False) for c in data["cases"]),6)
        for c in data["cases"]:
            if c["id"].startswith("water"):
                self.assertNotIn("slot_pass",c)

    def test_scripts_and_sources(self):
        for k,v in read(ROOT/"matched/environment.json")["scripts"].items():
            self.assertEqual(hashlib.sha256((ROOT.parent/k).read_bytes()).hexdigest(),v)
        files=read(ROOT/"recordings/source/audio_sha256.json")
        self.assertEqual(len(set(files.values())),10)
        rows=read(ROOT/"recordings/source/results.json")
        self.assertEqual(len(set(r["source_wav_sha256"] for r in rows)),8)
