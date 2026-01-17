
import subprocess
import os
import json
import re
import time
from typing import Dict, Any, List
from pathlib import Path

class OfflineSecurityScanner:
    """
    Developer Tool for Antigravity Security Auditing.
    Scans for secrets, insecure coding patterns, and dependency vulnerabilities.
    """

    def __init__(self, project_path: str):
        self.project_path = Path(project_path).resolve()
        self.report: Dict[str, Any] = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "project_path": str(self.project_path),
            "vulnerabilities": {
                "secrets": [],
                "insecure_patterns": [],
                "dependencies": {}
            },
            "summary": {
                "critical": 0,
                "high": 0,
                "medium": 0,
                "low": 0
            }
        }

        # Commmon secret patterns (Regex)
        self.secret_patterns = {
            "Generic API Key": r"(?:key|api|token|secret|pass|passwd|password)[\"']?\s?[:=]\s?[\"']([A-Za-z0-9\-_]{16,})[\"']",
            "Anthropic Key": r"sk-ant-api03-[A-Za-z0-9\-_]{80,}",
            "Google AI Key": r"AIzaSy[A-Za-z0-9\-_]{33}",
            "Vercel Token": r"vc_token_[A-Za-z0-9]{24}",
            "GitHub Token": r"(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}"
        }

    def _run_command(self, command: List[str], cwd: Path) -> Dict[str, Any]:
        try:
            result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=60)
            return {"success": result.returncode == 0, "stdout": result.stdout, "stderr": result.stderr}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def scan_for_secrets(self):
        """Scans all files for hardcoded secrets."""
        print("  🔑 Scanning for hardcoded secrets...")
        for root, _, files in os.walk(self.project_path):
            if "node_modules" in root or ".git" in root:
                continue
            
            for file in files:
                file_path = Path(root) / file
                try:
                    content = file_path.read_text()
                    for label, pattern in self.secret_patterns.items():
                        matches = re.finditer(pattern, content, re.IGNORECASE)
                        for match in matches:
                            self.report["vulnerabilities"]["secrets"].append({
                                "file": str(file_path.relative_to(self.project_path)),
                                "type": label,
                                "line": content.count("\n", 0, match.start()) + 1,
                                "severity": "Critical"
                            })
                            self.report["summary"]["critical"] += 1
                except:
                    continue

    def scan_insecure_patterns(self):
        """Scans for dangerouslySetInnerHTML and other common React anti-patterns."""
        print("  🧩 Scanning for insecure React patterns...")
        patterns = {
            "dangerouslySetInnerHTML": (r"dangerouslySetInnerHTML", "High"),
            "eval() usage": (r"eval\(", "Critical"),
            "Insecure HTTP": (r"http://(?!localhost|127\.0\.0\.1)", "Medium"),
            "Missing Target Blank Relief": (r"target=[\"']_blank[\"'](?!\s+rel=[\"'](?:noopener|noreferrer)[\"'])", "Low")
        }

        for root, _, files in os.walk(self.project_path):
            if "node_modules" in root or ".git" in root:
                continue
            
            for file in files:
                if not file.endswith((".tsx", ".ts", ".js", ".jsx")):
                    continue
                
                file_path = Path(root) / file
                try:
                    content = file_path.read_text()
                    for label, (pattern, severity) in patterns.items():
                        if re.search(pattern, content):
                            self.report["vulnerabilities"]["insecure_patterns"].append({
                                "file": str(file_path.relative_to(self.project_path)),
                                "pattern": label,
                                "severity": severity
                            })
                            self.report["summary"][severity.lower()] += 1
                except:
                    continue

    def scan_dependencies(self):
        """Runs npm audit to check for vulnerable packages."""
        print("  📦 Auditing npm dependencies...")
        if not (self.project_path / "package.json").exists():
            return

        result = self._run_command(["npm", "audit", "--json"], self.project_path)
        try:
            audit_data = json.loads(result["stdout"])
            self.report["vulnerabilities"]["dependencies"] = audit_data.get("metadata", {}).get("vulnerabilities", {})
            # Map audit counts to summary
            vulns = audit_data.get("metadata", {}).get("vulnerabilities", {})
            self.report["summary"]["critical"] += vulns.get("critical", 0)
            self.report["summary"]["high"] += vulns.get("high", 0)
            self.report["summary"]["medium"] += vulns.get("moderate", 0)
            self.report["summary"]["low"] += vulns.get("low", 0)
        except:
            self.report["vulnerabilities"]["dependencies"] = {"error": "Could not parse npm audit output"}

    def run(self):
        print(f"\n🛡 ANTIGRAVITY SECURITY SCANNER")
        print(f"Target: {self.project_path.name}")
        print("="*50)
        
        self.scan_for_secrets()
        self.scan_insecure_patterns()
        self.scan_dependencies()
        
        print("\n" + "="*50)
        s = self.report["summary"]
        print(f"🏁 SCAN COMPLETE")
        print(f"  • Critical: {s['critical']}")
        print(f"  • High:     {s['high']}")
        print(f"  • Medium:   {s['medium']}")
        print(f"  • Low:      {s['low']}")
        print("="*50)
        
        return self.report

if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "."
    scanner = OfflineSecurityScanner(path)
    final_report = scanner.run()
    
    with open("SECURITY_SCAN_REPORT.json", "w") as f:
        json.dump(final_report, f, indent=2)
    print(f"\n📝 Security JSON report saved to SECURITY_SCAN_REPORT.json")
