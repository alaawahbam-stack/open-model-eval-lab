import unittest
from paired_benchmark import generate, paired_report

class PairedTests(unittest.TestCase):
    def setUp(self):
        self.cases = list(generate(300))
        self.preds = [{"id": c["id"], "status": c["expected_status"],
                       "facts": c["expected_facts"].copy(),
                       "citations": ["E1"] if c["expected_facts"] else []}
                      for c in self.cases]
    def test_size_balance(self):
        self.assertEqual(len(self.cases), 600)
        self.assertEqual(len({c["id"] for c in self.cases}), 600)
        self.assertEqual(sum(c["expected_status"] == "insufficient" for c in self.cases), 300)
    def test_reproducible(self):
        self.assertEqual(self.cases, list(generate(300)))
    def test_reference_fixture(self):
        self.assertEqual(paired_report(self.cases, self.preds)["paired"]["both_correct"], 300)
    def test_missing_arabic(self):
        r = paired_report(self.cases, [p for p in self.preds if p["id"].endswith("-en")])
        self.assertEqual(r["paired"]["english_only"], 300)
        self.assertEqual(r["paired"]["arabic_minus_english_exact"], -1)
    def test_complete_abstention(self):
        r = paired_report(self.cases, [])
        self.assertEqual(r["paired"]["neither"], 300)
    def test_invalid_pair(self):
        with self.assertRaises(ValueError):
            paired_report(self.cases[:-1], [])
    def test_mismatch(self):
        self.cases[0]["expected_facts"] = {"folders": -1}
        with self.assertRaises(ValueError):
            paired_report(self.cases, [])
    def test_range(self):
        for n in (0, 10001):
            with self.assertRaises(ValueError):
                list(generate(n))
    def test_bool_not_integer(self):
        cases = list(generate(1))
        cases[0]["expected_facts"] = cases[1]["expected_facts"] = {"folders": 1}
        p = [{"id":c["id"],"status":"answered","facts":{"folders":True},"citations":["E1"]} for c in cases]
        self.assertEqual(paired_report(cases,p)["paired"]["neither"],1)
