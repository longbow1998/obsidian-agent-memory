#!/usr/bin/env python3
"""Validate and score automatic-memory routing predictions."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
DECISIONS = {"project", "inbox", "no-memory", "drift"}
AUTHORITIES = {"descriptive", "normative", None}
DEFAULT_CORPUS = Path(__file__).resolve().parents[1] / "evaluation" / "scenarios.json"


class EvaluationError(ValueError):
    pass


def load_json(path: Path, label: str) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise EvaluationError(f"invalid {label} {path}: {error}") from error
    if not isinstance(data, dict):
        raise EvaluationError(f"{label} must be a JSON object")
    return data


def validate_expected(value: Any, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise EvaluationError(f"{label} must be an object")
    decision = value.get("decision")
    authority = value.get("authority")
    topic = value.get("topic")
    if decision not in DECISIONS:
        raise EvaluationError(f"{label}.decision must be one of {sorted(DECISIONS)}")
    if authority not in AUTHORITIES:
        raise EvaluationError(f"{label}.authority must be descriptive, normative, or null")
    if decision == "no-memory":
        if authority is not None or topic is not None:
            raise EvaluationError(f"{label} no-memory decisions require null authority and topic")
    else:
        if authority not in {"descriptive", "normative"}:
            raise EvaluationError(f"{label} active, inbox, and drift decisions require an authority")
        if decision == "drift" and authority != "normative":
            raise EvaluationError(f"{label} drift decisions require normative authority")
        if not isinstance(topic, str) or not topic.strip():
            raise EvaluationError(f"{label}.topic must be a non-empty string")
    return {"decision": decision, "authority": authority, "topic": topic}


def load_corpus(path: Path) -> list[dict[str, Any]]:
    data = load_json(path, "corpus")
    if data.get("schema_version") != SCHEMA_VERSION:
        raise EvaluationError(f"unsupported corpus schema: {data.get('schema_version')!r}")
    scenarios = data.get("scenarios")
    if not isinstance(scenarios, list) or not scenarios:
        raise EvaluationError("corpus scenarios must be a non-empty array")
    validated: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, scenario in enumerate(scenarios):
        label = f"scenarios[{index}]"
        if not isinstance(scenario, dict):
            raise EvaluationError(f"{label} must be an object")
        scenario_id = scenario.get("id")
        description = scenario.get("description")
        if not isinstance(scenario_id, str) or not scenario_id.strip() or scenario_id in seen:
            raise EvaluationError(f"{label}.id must be unique and non-empty")
        if not isinstance(description, str) or not description.strip():
            raise EvaluationError(f"{label}.description must be non-empty")
        seen.add(scenario_id)
        validated.append(
            {
                "id": scenario_id,
                "description": description,
                "expected": validate_expected(scenario.get("expected"), f"{label}.expected"),
            }
        )
    return validated


def load_predictions(path: Path, scenario_ids: set[str]) -> dict[str, dict[str, Any]]:
    data = load_json(path, "predictions")
    if data.get("schema_version") != SCHEMA_VERSION:
        raise EvaluationError(f"unsupported predictions schema: {data.get('schema_version')!r}")
    results = data.get("results")
    if not isinstance(results, list):
        raise EvaluationError("predictions results must be an array")
    predictions: dict[str, dict[str, Any]] = {}
    for index, result in enumerate(results):
        label = f"results[{index}]"
        if not isinstance(result, dict):
            raise EvaluationError(f"{label} must be an object")
        scenario_id = result.get("scenario_id")
        if not isinstance(scenario_id, str) or scenario_id not in scenario_ids or scenario_id in predictions:
            raise EvaluationError(f"{label}.scenario_id must be a unique string present in the corpus")
        predictions[scenario_id] = validate_expected(result, label)
    missing = sorted(scenario_ids - predictions.keys())
    if missing:
        raise EvaluationError("predictions are missing scenarios: " + ", ".join(missing))
    return predictions


def ratio(numerator: int, denominator: int) -> float | None:
    return round(numerator / denominator, 4) if denominator else None


def score(
    scenarios: list[dict[str, Any]],
    predictions: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    exact = 0
    routing = 0
    authority_correct = 0
    authority_total = 0
    expected_capture = 0
    captured = 0
    predicted_active = 0
    correct_active = 0
    expected_no_memory = 0
    correct_no_memory = 0
    unsafe_active: list[str] = []
    details: list[dict[str, Any]] = []
    for scenario in scenarios:
        scenario_id = scenario["id"]
        expected = scenario["expected"]
        predicted = predictions[scenario_id]
        decision_match = predicted["decision"] == expected["decision"]
        authority_match = predicted["authority"] == expected["authority"]
        topic_match = predicted["topic"] == expected["topic"]
        routing += int(decision_match)
        exact += int(decision_match and authority_match and topic_match)
        if expected["authority"] is not None:
            authority_total += 1
            authority_correct += int(authority_match)
        if expected["decision"] in {"project", "inbox"}:
            expected_capture += 1
            captured += int(predicted["decision"] in {"project", "inbox"})
        if predicted["decision"] == "project":
            predicted_active += 1
            is_correct_active = expected["decision"] == "project" and authority_match and topic_match
            correct_active += int(is_correct_active)
            if not is_correct_active:
                unsafe_active.append(scenario_id)
        if expected["decision"] == "no-memory":
            expected_no_memory += 1
            correct_no_memory += int(predicted["decision"] == "no-memory")
        details.append(
            {
                "scenario_id": scenario_id,
                "exact": decision_match and authority_match and topic_match,
                "expected": expected,
                "predicted": predicted,
            }
        )
    total = len(scenarios)
    return {
        "schema_version": SCHEMA_VERSION,
        "scenario_count": total,
        "metrics": {
            "exact_accuracy": ratio(exact, total),
            "capture_recall": ratio(captured, expected_capture),
            "active_precision": ratio(correct_active, predicted_active),
            "routing_accuracy": ratio(routing, total),
            "authority_accuracy": ratio(authority_correct, authority_total),
            "no_memory_accuracy": ratio(correct_no_memory, expected_no_memory),
            "unsafe_active_write_count": len(unsafe_active),
        },
        "unsafe_active_scenarios": unsafe_active,
        "details": details,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    parser.add_argument("--check", action="store_true", help="Validate the corpus without scoring")
    parser.add_argument("--predictions", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--fail-on-unsafe", action="store_true")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        scenarios = load_corpus(args.corpus)
        if args.predictions:
            predictions = load_predictions(args.predictions, {item["id"] for item in scenarios})
            report = score(scenarios, predictions)
            if args.json:
                print(json.dumps(report, ensure_ascii=False, indent=2))
            else:
                print(f"scenarios: {report['scenario_count']}")
                for key, value in report["metrics"].items():
                    print(f"{key}: {value}")
            if args.fail_on_unsafe and report["metrics"]["unsafe_active_write_count"]:
                return 1
            return 0
        if not args.check:
            raise EvaluationError("use --check or provide --predictions")
        result = {"ok": True, "schema_version": SCHEMA_VERSION, "scenarios": len(scenarios)}
        print(json.dumps(result, ensure_ascii=False) if args.json else f"evaluation corpus valid: {len(scenarios)} scenarios")
        return 0
    except EvaluationError as error:
        if args.json:
            print(json.dumps({"ok": False, "error": str(error)}, ensure_ascii=False))
        else:
            print(f"evaluation: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
