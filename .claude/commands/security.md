---
description: Run a security audit on the generated project.
---

1. Run the local python security scanner:
   `python3 devtools/security_audit.py ./output`

2. Summarize the findings from `SECURITY_SCAN_REPORT.json`.
   - Focus on Critical/High risks.
   - List any files containing potential secrets.
   - Check if the project is ready for GitHub/Vercel.
