"""Audit the pinned GPU evidence without a network, model weights or GPU."""
import unittest
import json
from analyze import read
from sentences.prepare import digest
from sentences.replay import eligible, intent
from .protocol import ARMS, ROOT, HINT, KEY
from .replay import checked, evaluate
from regional.replay import OUTCOMES
from .protocol import schedule


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence=checked(ROOT/"run")
        cls.results=read(ROOT/"matched/results.json")

    def test_inputs(self):
        prompts={}
        for k,src,arm,text,msg in schedule():
            if src=="control":
                self.assertNotIn(HINT,msg)
                continue
            head,sep,value=msg.rpartition("Sentence: ")
            self.assertTrue(sep)
            self.assertEqual(text,value)
            self.assertIn(HINT,head)
            self.assertEqual(KEY in head,arm.endswith("_key"))
            prompts.setdefault((k,src),{})[arm]=(head,text)
        self.assertEqual(len(prompts),24)
        for p in prompts.values():
            self.assertEqual(set(p),set(ARMS))
            for suffix in ("","_key"):
                self.assertEqual(p["raw"+suffix][0],p["bangla"+suffix][0])
                self.assertNotEqual(p["raw"+suffix][1],p["bangla"+suffix][1])
            for arm in ("raw","bangla"):
                self.assertEqual(p[arm][1],p[arm+"_key"][1])

    def test_decisions(self):
        prior=read(ROOT.parent/"sentences/matched/results.json")["cases"]
        for mode,arms in self.results.items():
            for arm,run in arms.items():
                for row,original in zip(run["cases"],prior,strict=True):
                    self.assertEqual(row["id"],original["id"])
                    if mode!="measured":
                        self.assertEqual(row["path_ms"],original["path_ms"])
                    mt=self.evidence[row["id"],"transcript" if mode=="transcript" else "asr",arm]
                    self.assertEqual(intent(mt["output"]),row["mt_intent"])
                    if row["eligible"]:
                        self.assertTrue(eligible([*original["signals"][:2],row["mt_intent"]],mt["eos"]))
                for profile in run["summary"]["by_profile"].values():
                    for name,r in profile["all"].items():
                        self.assertEqual(r["n"],6144)
                        self.assertEqual(sum(r[o] for o in OUTCOMES),6144)
                        for o in OUTCOMES:
                            self.assertEqual(sum(table[name][o] for t,table in profile.items() if t!="all"),r[o])
                    self.assertEqual(profile["all"]["fixed"]["later_revised"],profile["all"]["queue_wait"]["later_revised"])
                    self.assertLessEqual(profile["all"]["queue_wait"]["stale"],profile["all"]["fixed"]["stale"])

    def test_scalar_replication(self):
        meta=read(ROOT/"matched/environment.json")
        self.assertEqual(meta["device"],"cuda")
        for name,h in meta["hashes"].items():
            self.assertEqual(digest(ROOT.parent/name),h,name)
        replay=evaluate(ROOT/"run","cpu")
        self.assertEqual(json.loads(json.dumps(replay)),self.results)
