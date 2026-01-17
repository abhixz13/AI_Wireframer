---
description: Run a security audit on a generated project to check for secrets, insecure patterns, and dependency vulnerabilities.
---

1. Identify the target project directory.
   - Default: Look for the most recently modified folder in `./output/`.

2. Run the Offline Security Scanner.
   - Execute: `python3 devtools/security_audit.py <project_path>`

3. Review the findings in `SECURITY_SCAN_REPORT.json`.
   - If Critical/High vulnerabilities are found, block deployment recommendations.
   - For secrets, advise immediate rotation and moving to environment variables.

4. Qualitative Review (AI Step).
   - Read the source code of any files flagged for "insecure_patterns".
   - Suggest secure alternatives (e.g., using `DOMPurify` instead of `dangerouslySetInnerHTML`).

5. Final Readiness Check.
   - Is `.gitignore` present and covering `.env`?
   - Are there any hardcoded localhost URLs that will break in Vercel?
