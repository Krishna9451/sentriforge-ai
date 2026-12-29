import os
import json
import sys
import math
from pathlib import Path
import argparse


ROOT = Path(__file__).resolve().parent.parent

BASELINE_PATH = ROOT / "scripts/eval_baseline.json"
EVALUATION_PATH = ROOT / "runtime/evaluation.json"
JUDGE_PATH = ROOT / "runtime/judge-evaluation.json"


def load_json(path):

    if not path.is_file():
        raise FileNotFoundError(f"Missing file: {path}")

    return json.loads(path.read_text())


def validate_score(score, metric):

    if type(score) not in (int, float):
        raise ValueError(f"Invalid data type: {metric}")

    if not math.isfinite(score):
        raise ValueError(f"Non-finite score: {metric}")

    if not 0 <= score <= 1:
        raise ValueError(f"Score out of range: {metric}")


def run_gate(judge=False):

    baseline = load_json(BASELINE_PATH)

    if judge:

        evaluation = load_json(JUDGE_PATH)

        backend = "judge"

        thresholds = baseline["judge"]

        current_scores = {
            "accuracy": evaluation["accuracy"]
        }

        required_metrics = {"accuracy"}

        cases = evaluation["cases"]

        if not isinstance(cases, list) or len(cases) != 4:
            raise ValueError("Expected four judge calibration cases")

        if any(type(case["passed"]) is not bool for case in cases):
            raise ValueError("Invalid judge case result")

        calculated_accuracy = sum(
            case["passed"] for case in cases
        ) / len(cases)

        if evaluation["accuracy"] != calculated_accuracy:
            raise ValueError("Inconsistent judge accuracy")

    else:

        evaluation = load_json(EVALUATION_PATH)

        backend = evaluation["retrieval_backend"]

        thresholds = baseline[backend]

        current_scores = evaluation["metrics"]

        required_metrics = {
            "guardrail_accuracy",
            "retrieval_hit_at_1",
            "retrieval_hit_at_3",
            "workflow_success"
        }

    if not isinstance(thresholds, dict):
        raise ValueError("Invalid baseline format")

    if not required_metrics.issubset(thresholds):
        raise ValueError("Incomplete baseline configuration")

    regression_detected = False
    summary = [
        "## SentriForge AI Evaluation Report",
        "",
    f"Evaluation Suite: {backend}",
    "",
    "| Metric | Baseline | Current | Status |",
    "|--------|----------|---------|--------|"
]

    for metric, minimum_score in thresholds.items():

        if metric not in current_scores:
            raise ValueError(f"Missing metric: {metric}")

        current_score = current_scores[metric]

        validate_score(current_score, metric)
        validate_score(minimum_score, metric)

        if current_score < minimum_score:
            status = "FAIL"
            regression_detected = True

        else:
            status = "PASS"

        print(
            f"{status}: {metric} | "
            f"Current: {current_score:.2%} | "
            f"Minimum: {minimum_score:.2%}"
        )

        icon = "✅" if status == "PASS" else "❌"

        summary.append(
            f"| {metric} | {minimum_score:.2%} | "
            f"{current_score:.2%} | {icon} {status} |"
        )

        overall = "❌ FAILED" if regression_detected else "✅ PASSED"

        overall = "❌ FAILED" if regression_detected else "✅ PASSED"

    summary.append("")
    summary.append(f"**Overall Result: {overall}**")

    summary_file = os.getenv("GITHUB_STEP_SUMMARY")

    if summary_file:
        with open(summary_file, "a", encoding="utf-8") as file:
            file.write("\n".join(summary) + "\n")

    if regression_detected:
        print("\nEvaluation regression detected!")
        return 1

    print("\nAll evaluation checks passed!")
    return 0


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--judge",
        action="store_true",
        help="Run live judge calibration regression gate"
    )

    args = parser.parse_args()

    try:

        sys.exit(run_gate(judge=args.judge))

    except (OSError, ValueError, KeyError, TypeError) as error:

        print(f"Evaluation gate error: {error}")

        sys.exit(1)