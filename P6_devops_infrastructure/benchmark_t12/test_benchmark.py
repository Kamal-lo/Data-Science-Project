import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import benchmark


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.cases = benchmark.load_cases(benchmark.ROOT)
        self.case = self.cases[0]
        self.raw = json.dumps(self.case.expected)

    def test_corpus_and_frozen_split(self):
        self.assertEqual([case.id for case in self.cases], [
            "DCE-2024-001", "DCE-2024-002", "DCE-2024-003", "DCE-2024-004",
        ])
        for case in self.cases:
            self.assertNotIn("valeur_normalisee", case.document)
            self.assertIn("RC_Reglement_Consultation.txt", case.document)
            self.assertEqual(len(case.source_hashes), 4)

    def test_score_types_null_and_equivalent_timezone(self):
        predicted = {**self.case.expected, "date_limite_remise_plis": "2024-10-24T09:30:00Z"}
        self.assertTrue(all(benchmark.score(json.dumps(predicted), self.case.expected).values()))
        predicted["caution_provisoire_mad"] = None
        self.assertFalse(benchmark.score(json.dumps(predicted), self.case.expected)["caution_provisoire_mad"])
        predicted["caution_provisoire_mad"] = True
        with self.assertRaises(ValueError):
            benchmark.score(json.dumps(predicted), self.case.expected)

    def test_malformed_outputs(self):
        for invalid in ("[]", "not JSON", "{}"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                benchmark.score(invalid, self.case.expected)

    def test_four_provider_payloads_and_usage(self):
        for provider, (model, endpoint, _) in benchmark.PROVIDERS.items():
            with self.subTest(provider=provider), patch.object(benchmark, "urlopen") as open_url:
                if provider == "anthropic":
                    payload = {"content": [{"type": "text", "text": self.raw}],
                               "usage": {"input_tokens": 100, "output_tokens": 20}}
                else:
                    payload = {"choices": [{"message": {"content": self.raw}}],
                               "usage": {"prompt_tokens": 100, "completion_tokens": 20}}
                payload["model"] = model
                response = open_url.return_value.__enter__.return_value
                response.read.return_value = json.dumps(payload).encode()
                row = benchmark.evaluate(provider, model, endpoint, "test-key", self.case, 5, (2, 10))
                self.assertEqual(row["status"], "scored")
                self.assertTrue(all(row["matches"].values()))
                self.assertAlmostEqual(row["estimated_cost_usd"], 0.0004)
                request = open_url.call_args.args[0]
                body = json.loads(request.data)
                self.assertIn("RC_Reglement_Consultation.txt", body["messages"][-1]["content"])
                self.assertNotIn("valeur_normalisee", body["messages"][-1]["content"])
                key = "X-api-key" if provider == "anthropic" else "Authorization"
                self.assertTrue(request.get_header(key).endswith("test-key"))

    def test_http_errors_are_reported_without_accuracy(self):
        with patch.object(benchmark, "urlopen", side_effect=HTTPError("url", 429, "", {}, None)):
            row = benchmark.evaluate("openai", "model", "https://example.invalid", "key", self.case, 1, None)
        result = benchmark.summarize([row])
        self.assertEqual(result["status_counts"], {"http_429": 1})
        self.assertIsNone(result["accuracy_on_valid_outputs"])

    def test_cli_inventory_and_live_report(self):
        with tempfile.TemporaryDirectory() as directory:
            inventory = Path(directory) / "inventory.json"
            with patch("sys.argv", ["benchmark.py", "--inventory", "--output", str(inventory)]):
                self.assertEqual(benchmark.main(), 0)
            self.assertEqual(len(benchmark.read_json(inventory)["cases"]), 4)
            report = Path(directory) / "run.json"
            with patch.dict(benchmark.os.environ, {}, clear=True), patch.object(
                benchmark, "infer", return_value=(self.raw, (100, 20), "simulated")
            ), patch("sys.argv", ["benchmark.py", "--output", str(report)]):
                self.assertEqual(benchmark.main(), 1)
            providers = benchmark.read_json(report)["providers"]
            self.assertEqual(providers["llama"]["summary"]["status_counts"], {"scored": 4})
            for provider in ("mistral", "openai", "anthropic"):
                self.assertEqual(providers[provider]["summary"]["status_counts"], {"missing_credentials": 4})
