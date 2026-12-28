import json
import sys
from pathlib import Path


baseline_path = Path("scripts/eval_baseline.json")
evaluation_path = Path("runtime/evaluation.json")


baseline = json.loads(baseline_path.read_text())
evaluation = json.loads(evaluation_path.read_text())


backend = evaluation["retrieval_backend"]

thresholds = baseline[backend]
current_scores = evaluation["metrics"]


regression_detected = False


for metric, minimum_score in thresholds.items():

    current_score = current_scores[metric]

    if current_score < minimum_score:

        print(
            f"FAIL: {metric} | "
            f"Current: {current_score:.2%} | "
            f"Minimum: {minimum_score:.2%}"
        )

        regression_detected = True

    else:

        print(
            f"PASS: {metric} | "
            f"Current: {current_score:.2%} | "
            f"Minimum: {minimum_score:.2%}"
        )


if regression_detected:
    print("\nEvaluation regression detected!")
    sys.exit(1)

else:
    print("\nAll evaluation checks passed!")
    sys.exit(0)