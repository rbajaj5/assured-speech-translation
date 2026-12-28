import json
import unittest
from analyze import read
from .replay import ROOT, PREVIOUS, evaluate, digest
from .spelling import BOOK, plain, decode, encode, variants


class ScriptProbe(unittest.TestCase):
    def test_mapping(self):
        for k,v in BOOK.items():
            self.assertEqual(encode(k),v)
            self.assertEqual(decode(v),k)
        self.assertEqual(variants("১৫-২০ মিনিট")["raw"],"۱۵-۲۰ مِنِٹ")
        self.assertEqual(plain(encode("কি")),plain(encode("কী")))
        self.assertIsNone(variants("আমার কি আজ রেনকোট লাগবে?")["unmarked"])
        self.assertIsNone(decode("unknown"))
        with self.assertRaises(KeyError):
            encode("unknown")

    def test_evidence(self):
        rows=read(ROOT/"run/translations.json")
        original={r["id"]:r for r in read(PREVIOUS/"run/shadow.json")["rows"]}
        for r in rows:
            a=r["arms"]
            for k in ("input","output","eos","tokens"):
                self.assertEqual(a["restored"][k],a["bangla"][k])
            if r["source"]=="asr":
                self.assertEqual(a["bangla"]["output"], original[r["id"]]["translation"])
        for k,h in read(ROOT/"matched/environment.json")["hashes"].items():
            self.assertEqual(digest(ROOT.parent/k),h)

    def test_matched(self):
        data=json.loads(json.dumps(evaluate(ROOT/"run","cpu")))
        self.assertEqual(data,read(ROOT/"matched/results.json"))
        prior=read(PREVIOUS/"matched/results.json")
        self.assertEqual(data["asr"]["bangla"]["summary"],prior["crosscheck"]["summary"])
        for stream in data.values():
            self.assertEqual(stream["bangla"],stream["restored"])
            for policy in stream["raw"]["summary"]["by_profile"]["routine"]["all"].values():
                self.assertEqual(policy["no_play"],6144)
            for arm in stream.values():
                for profile in arm["summary"]["by_profile"].values():
                    for row in profile["all"].values():
                        self.assertEqual(row["played"]+row["no_play"],6144)
