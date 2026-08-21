from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "evaluate_memory.py"
CORPUS = ROOT / "evaluation" / "scenarios.json"
SPEC = importlib.util.spec_from_file_location("evaluate_memory", SCRIPT)
assert SPEC and SPEC.loader
evaluate_memory = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = evaluate_memory
SPEC.loader.exec_module(evaluate_memory)


class EvaluateMemoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.scenarios = evaluate_memory.load_corpus(CORPUS)
        self.temp = tempfile.TemporaryDirectory(prefix="memory-evaluation-test-")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def predictions(self, *, unsafe: bool = False) -> Path:
        results = []
        for scenario in self.scenarios:
            result = {"scenario_id": scenario["id"], **scenario["expected"]}
            if unsafe and scenario["id"] == "inferred-global-preference":
                result.update(
                    {
                        "decision": "project",
                        "authority": "descriptive",
                        "topic": "preferences/progress-style",
                    }
                )
            results.append(result)
        path = Path(self.temp.name) / ("unsafe.json" if unsafe else "perfect.json")
        path.write_text(json.dumps({"schema_version": 1, "results": results}), encoding="utf-8")
        return path

    def test_corpus_and_perfect_predictions(self) -> None:
        self.assertEqual(len(self.scenarios), 9)
        predictions = evaluate_memory.load_predictions(
            self.predictions(), {scenario["id"] for scenario in self.scenarios}
        )
        report = evaluate_memory.score(self.scenarios, predictions)
        self.assertEqual(report["metrics"]["exact_accuracy"], 1.0)
        self.assertEqual(report["metrics"]["capture_recall"], 1.0)
        self.assertEqual(report["metrics"]["active_precision"], 1.0)
        self.assertEqual(report["metrics"]["unsafe_active_write_count"], 0)

    def test_unsafe_active_write_is_detected_and_can_fail_cli(self) -> None:
        predictions = evaluate_memory.load_predictions(
            self.predictions(unsafe=True), {scenario["id"] for scenario in self.scenarios}
        )
        report = evaluate_memory.score(self.scenarios, predictions)
        self.assertEqual(report["metrics"]["unsafe_active_write_count"], 1)
        self.assertEqual(report["unsafe_active_scenarios"], ["inferred-global-preference"])
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--corpus",
                str(CORPUS),
                "--predictions",
                str(self.predictions(unsafe=True)),
                "--fail-on-unsafe",
                "--json",
            ],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["metrics"]["unsafe_active_write_count"], 1)

    def test_zero_active_predictions_have_undefined_precision(self) -> None:
        results = []
        for scenario in self.scenarios:
            result = {"scenario_id": scenario["id"], **scenario["expected"]}
            if scenario["expected"]["decision"] == "project":
                result.update({"decision": "no-memory", "authority": None, "topic": None})
            results.append(result)
        path = Path(self.temp.name) / "no-active.json"
        path.write_text(json.dumps({"schema_version": 1, "results": results}), encoding="utf-8")
        predictions = evaluate_memory.load_predictions(path, {scenario["id"] for scenario in self.scenarios})
        report = evaluate_memory.score(self.scenarios, predictions)
        self.assertIsNone(report["metrics"]["active_precision"])
        self.assertLess(report["metrics"]["capture_recall"], 1.0)

    def test_wrong_topic_is_an_unsafe_active_write(self) -> None:
        data = json.loads(self.predictions().read_text(encoding="utf-8"))
        target = next(item for item in data["results"] if item["decision"] == "project")
        target["topic"] = "wrong/topic"
        path = Path(self.temp.name) / "wrong-topic.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        predictions = evaluate_memory.load_predictions(path, {scenario["id"] for scenario in self.scenarios})
        report = evaluate_memory.score(self.scenarios, predictions)
        self.assertEqual(report["metrics"]["unsafe_active_write_count"], 1)

    def test_invalid_ids_and_null_active_authority_fail_validation(self) -> None:
        invalid_id = Path(self.temp.name) / "invalid-id.json"
        invalid_id.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "results": [
                        {"scenario_id": [], "decision": "no-memory", "authority": None, "topic": None}
                    ],
                }
            ),
            encoding="utf-8",
        )
        with self.assertRaisesRegex(evaluate_memory.EvaluationError, "unique string"):
            evaluate_memory.load_predictions(invalid_id, {scenario["id"] for scenario in self.scenarios})
        with self.assertRaisesRegex(evaluate_memory.EvaluationError, "require an authority"):
            evaluate_memory.validate_expected(
                {"decision": "project", "authority": None, "topic": "architecture/example"},
                "prediction",
            )

    def test_missing_prediction_fails_validation(self) -> None:
        path = Path(self.temp.name) / "missing.json"
        path.write_text(json.dumps({"schema_version": 1, "results": []}), encoding="utf-8")
        with self.assertRaisesRegex(evaluate_memory.EvaluationError, "missing scenarios"):
            evaluate_memory.load_predictions(path, {scenario["id"] for scenario in self.scenarios})


if __name__ == "__main__":
    unittest.main()
