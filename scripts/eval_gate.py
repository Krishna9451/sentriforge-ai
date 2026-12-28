import json
import sys
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

BASELINE_PATH = ROOT / "scripts/eval_baseline.json"
EVALUATION_PATH = ROOT / "runtime/evaluation.json"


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


def run_gate():

    baseline = load_json(BASELINE_PATH)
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

    if regression_detected:
        print("\nEvaluation regression detected!")
        return 1

    print("\nAll evaluation checks passed!")
    return 0


if __name__ == "__main__":

    try:
        sys.exit(run_gate())

    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Evaluation gate error: {error}")
        sys.exit(1)