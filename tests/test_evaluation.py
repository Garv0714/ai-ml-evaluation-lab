"""Run from the project root with python3 -m unittest discover -s tests -v."""
import unittest

from src.evaluate import aggregate, normalize, score, split, totals


class EvaluationTests(unittest.TestCase):
    def test_perfect(self):
        s = {"Git", "HTML"}
        self.assertEqual(score(s, s), (s, set(), set()))
        result = aggregate([(s, s)])
        self.assertEqual(result["rates"]["f1"], 1)
        self.assertEqual(result["counts"]["exact_matches"], 1)

    def test_missing(self):
        self.assertEqual(score({"Git"}, {"Git", "SQL"})[2], {"SQL"})

    def test_wrong(self):
        self.assertEqual(score({"SQL"}, {"Git"}), (set(), {"SQL"}, {"Git"}))

    def test_empty_predictions(self):
        rates = aggregate([(set(), {"SQL"})])["rates"]
        self.assertIsNone(rates["precision"])
        self.assertEqual(rates["recall"], 0)
        self.assertEqual(rates["f1"], 0)

    def test_empty_reference(self):
        r = aggregate([({"Python"}, set())])
        self.assertIsNone(r["rates"]["recall"])
        self.assertEqual(r["counts"]["false_positives"], 1)

    def test_both_empty(self):
        r = aggregate([(set(), set())])
        self.assertIsNone(r["rates"]["f1"])
        self.assertEqual(r["rates"]["exact_match_rate"], 1)

    def test_duplicate_normalization(self):
        p = normalize(" excel; Microsoft  Excel; EXCEL ", {"Microsoft Excel"},
                      {"excel": "Microsoft Excel"}, "")
        self.assertEqual(list(p), ["Microsoft Excel"])
        self.assertEqual(len(p["Microsoft Excel"]), 3)

    def test_outside_vocabulary(self):
        p = normalize("API; API; Leadership", {"REST APIs"}, {}, "REST APIs")
        self.assertEqual(score(p, {"REST APIs"}), (set(), {"API", "Leadership"}, {"REST APIs"}))

    def test_equivalent(self):
        self.assertIn("PostgreSQL", normalize("Postgres", {"PostgreSQL"},
                                             {"postgres": "PostgreSQL"}, ""))

    def test_ambiguous_shorthand(self):
        args = ("Node", {"Node.js"}, {"node": "Node.js"})
        self.assertIn("Node.js", normalize(*args, "Use Node.js"))
        self.assertIn("Node", normalize(*args, "a graph node"))

    def test_malformed_list(self):
        self.assertEqual(split("  "), [])
        with self.assertRaises(ValueError):
            split("SQL;;Git")

    def test_micro_weighting(self):
        r = aggregate([({"A"}, {"A"}), ({"B", "C", "D"}, {"B"})])
        self.assertEqual(r["fractions"]["precision"], (2, 4))
        self.assertEqual(r["rates"]["precision"], 0.5)

    def test_inconsistent_totals(self):
        with self.assertRaises(ValueError):
            totals(1, 2, 0, 1, 1)


if __name__ == "__main__":
    unittest.main()
