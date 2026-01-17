---
description: Run an offline evaluation of a generated project to check build health and code quality without using LLMs.
---

1. Identify the target project directory.
   - Default: Look for the most recently modified folder in `./output/`.
   - If no project is found, ask the user to specify one.

2. Run the Offline Evaluation Script.
   - Execute: `python3 devtools/evaluator.py <project_path>`

3. Display the results.
   - Read `DEV_EVAL_REPORT.json`
   - Summarize the "Final Grade" and the 3 dimensions (Engineering, Business, System).

4. (Optional) If the score is low (<80), suggest specific fixes.
