import unittest
from pathlib import Path
from eval_lab import evaluate, load_jsonl
HERE = Path(__file__).parent
class EvalTests(unittest.TestCase):
    def setUp(self):
        self.cases = load_jsonl(HERE / "cases.jsonl")
        self.preds = load_jsonl(HERE / "example_predictions.jsonl")
    def test_example(self):
        s=evaluate(self.cases,self.preds)
        self.assertEqual(s["overall"]["facts"],1)
        self.assertEqual(s["overall"]["unsupported"],0)
    def test_missing(self):
        self.assertEqual(evaluate(self.cases,[])["overall"]["complete"],0)
    def test_hallucination(self):
        self.preds[2]["facts"]={"time":"15:00"}
        self.assertEqual(evaluate(self.cases,self.preds)["overall"]["unsupported"],0.25)
    def test_wrong_citation(self):
        self.preds[0]["citations"]=["E9"]
        self.assertEqual(evaluate(self.cases,self.preds)["overall"]["citations"],0.75)
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            evaluate(self.cases,self.preds+[self.preds[0]])
if __name__=="__main__":
    unittest.main()
