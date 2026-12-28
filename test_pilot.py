"""Verify recorded evidence and controller invariants offline with the standard library."""
import contextlib
import csv
import hashlib
import io
import tempfile
import unittest
from pathlib import Path

from analyze import ARMS, analyze, read, stats, wav_hash
from monitor import decide, tags


ROOT = Path(__file__).resolve().parent
RUN = ROOT / "runs"
CAP = ROOT / "cap224"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean():
    return dict(asr="Open the door.", target="দরজা খুলুন।", heard="দরজা খুলুন।",
                back="Open the door.", asr_logp=-.1, mt_logp=-.1, asr_no_speech=0.,
                readback_chrf=100., back_chrf=100., mixed_channel=False,
                restricted=False, unsupported=[], eos=True)


class Gate(unittest.TestCase):
    def test_script_independent(self):
        r = clean()
        self.assertEqual(decide(r), [])
        self.assertEqual(decide(dict(r, reference="wrong", conflict=True, slots=[])), [])

    def test_integrity(self):
        self.assertEqual(tags("15"), tags("১৫"))
        self.assertEqual(tags("fifteen"), tags("পনেরো"))
        self.assertNotEqual(tags("fifteen"), tags("fifty"))
        self.assertIn("source_target_slots", decide(dict(clean(), asr="Do not open the door.")))
        self.assertIn("possible_conflict", decide(dict(clean(), asr="Open the door. Do not open the door.")))
        self.assertIn("source_target_slots", decide(dict(clean(), asr="15", target="৫০")))
        self.assertIn("readback", decide(dict(clean(), heard="দরজা খুলবেন না।")))

    def test_check_boundaries(self):
        self.assertEqual(decide(dict(clean(), asr_logp=-.65, mt_logp=-.8, asr_no_speech=.55,
                                     readback_chrf=45, back_chrf=55)), [])
        for name, value, reason in [
            ("eos", False, "truncated"), ("asr_no_speech", .56, "asr_uncertain"),
            ("mt_logp", -.81, "mt_uncertain"), ("asr_logp", -.66, "asr_uncertain"),
            ("mixed_channel", True, "mixed_language_review"), ("restricted", True, "simulation_only"),
            ("target", "", "empty"), ("unsupported", ["%"], "tts_unsupported"),
            ("readback_chrf", 44, "readback"), ("back_chrf", 54, "roundtrip")]:
            with self.subTest(reason=reason):
                self.assertIn(reason, decide({**clean(), name: value}))


class Evidence(unittest.TestCase):
    def test_recompute(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            dest = Path(temp) / "analysis"
            analyze(RUN, dest)
            for name in ["summary.json", "cases.csv"]:
                file = ROOT / "analysis" / name
                self.assertEqual(file.read_text(encoding="utf8"), (dest/name).read_text(encoding="utf8"))
            self.assertEqual(len(list((dest/"listening").glob("*.wav"))), 108)
            with (dest/"listening"/"ratings.csv").open(encoding="utf-8-sig") as f:
                codes = list(csv.DictReader(f))
        self.assertEqual(len(set(r["code"] for r in codes)), 54)
        self.assertTrue(all(set(k for k, v in r.items() if v) == {"code","direction"} for r in codes))

    def test_provenance(self):
        for arm in ARMS:
            env = read(RUN/arm/"environment.json")
            for filename, digest in env.get("scripts", {}).items():
                self.assertEqual(sha(ROOT/filename), digest)
            rows = read(RUN/arm/"results.json")
            if arm == "direct":
                self.assertEqual(sha(ROOT/"direct.py"),env["script_sha256"])
                for orig, r in zip(read(RUN/arm/"raw.json"), rows, strict=True):
                    self.assertTrue(all(v == r[k] for k, v in orig.items()))
            for r in rows:
                self.assertEqual(r["slots"], tags(r["reference"]))
                if r["restricted"] or r["mixed_channel"]:
                    self.assertEqual(r["decision"], "ABSTAIN")
            for scenario in stats(rows, arm)["policies"].values():
                self.assertEqual(scenario["proxy_risk"] is None, scenario["passed"] == 0)

    def test_shared_english_outputs(self):
        p, s = [read(RUN/arm/"audio_sha256.json") for arm in ARMS[:2]]
        files = [k for k in p if k.startswith("candidates/") and "_en_bn_" in k]
        self.assertEqual(len(files), 9)
        self.assertTrue(all(p[k] == s[k] for k in files))

    def test_known_failures_not_hidden(self):
        rows = read(RUN/"direct"/"results.json")
        self.assertTrue(any(r["conflict"] and not r["flags"] for r in rows))
        self.assertTrue(any(r["case"]=="measurement" and r["target_match"]
                            and r["heard_match"] and r["flags"] for r in rows))

    def test_paired_cap_sensitivity(self):
        for arm in ("specialist", "direct"):
            probe = read(CAP/arm/"sensitivity.json")
            self.assertEqual(probe["script_sha256"], sha(ROOT/"cap_check.py"))
            self.assertEqual(probe["original_results_sha256"], sha(RUN/arm/"results.json"))
            for fname, h in read(CAP/arm/"audio_sha256.json").items():
                self.assertEqual(wav_hash(CAP/arm/fname), h)
                if arm=="direct" or fname.startswith("inputs/"):
                    self.assertEqual(sha(RUN/arm/fname), h)
            old = read(RUN/arm/"results.json")
            rows = read(CAP/arm/"results.json")
            for s, r, a in zip(old, rows, probe["rows"], strict=True):
                self.assertEqual(s["id"], a["id"])
                self.assertEqual(r["id"], a["id"])
                self.assertEqual(a["target_changed"], s["target"] != r["target"])
                self.assertEqual((a["old"],a["new"]), (s["decision"],r["decision"]))
                for name in ("asr","heard","target"):
                    self.assertEqual(tags(r[name]) == r["slots"], r[name+"_match"])
                self.assertEqual(r["flags"], decide(dict(r, mt_logp=float("inf")
                                                         if arm=="direct" else r["mt_logp"])))


if __name__ == "__main__":
    unittest.main()
