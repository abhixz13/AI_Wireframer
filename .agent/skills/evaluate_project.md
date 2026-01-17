---
description: Run the developer evaluation tool to audit the health of a generated project.
---

1. [Optional] Ask the user which project folder to evaluate (default to latest in `./output`).
2. Run the evaluator script:
   `python3 devtools/evaluator.py <project_path>`
3. Read the resulting `DEV_EVAL_REPORT.json`.
4. Present a summary of the 3 dimensions:
   - Engineering Health (Build/Types)
   - Business Alignment (Maintainability/Structure)
   - System Health (Empty files/Anomalies)
5. If the score is below 80, recommend specific manual interventions.
