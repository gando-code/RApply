import unittest
from pathlib import Path

from rapply.experiments import evaluate_scenarios, run


class ResearchTest(unittest.TestCase):
    def test_scenarios(self):
        for name, passed in evaluate_scenarios().items():
            with self.subTest(name=name):
                self.assertTrue(passed)

    def test_registry(self):
        result = run(Path("docs/research/capability_registry.csv"))
        self.assertEqual(result["capability_count"], 69)
        self.assertEqual(len({x["id"] for x in result["capabilities"]}), 69)
        self.assertTrue(all(x["passed_proxy"] for x in result["capabilities"]))
        self.assertTrue(
            all(x["implementation_status"] == "partial_proxy_only" for x in result["capabilities"])
        )


if __name__ == "__main__":
    unittest.main()
