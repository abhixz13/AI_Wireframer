
import subprocess
import os
import json
import time
from typing import Dict, Any, List
from pathlib import Path

class OfflineSystemEvaluator:
    """
    Developer Tool for Antigravity System Evaluation.
    
    Acts as a 'Human-in-the-Loop' assistant to audit generated projects.
    It calculates metrics for:
    1. Engineering Health (Builds, Types, Complexity)
    2. System Performance (Speed, File sizes)
    3. Structural Alignment (Compliance with Antigravity output standards)
    
    This tool runs strictly offline (no LLM calls) to provide a baseline
    'Vitals Check' before any expensive qualitative evaluation happens.
    """

    def __init__(self, project_path: str):
        self.project_path = Path(project_path).resolve()
        self.report: Dict[str, Any] = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "project_path": str(self.project_path),
            "dimensions": {
                "engineering": {},
                "business_alignment": {}, # Proxies for code quality/maintainability
                "system_health": {}
            },
            "final_score": 0
        }

    def _run_command(self, command: List[str], cwd: Path) -> Dict[str, Any]:
        """Runs a shell command and captures output."""
        try:
            start_time = time.time()
            result = subprocess.run(
                command,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=120  # 2 minute timeout
            )
            duration = time.time() - start_time
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout[:1000], # Truncate for report
                "stderr": result.stderr[:1000],
                "duration": round(duration, 2)
            }
        except Exception as e:
            return {"success": False, "error": str(e), "duration": 0}

    def evaluate_engineering(self):
        """Build validity and Type Safety."""
        print("  ⚙️  Auditing Engineering Standards...")
        
        # 1. Type Safety
        tsc_result = self._run_command(["npx", "tsc", "--noEmit"], self.project_path)
        type_score = 100 if tsc_result["success"] else 0
        
        # 2. Build Validity
        build_result = self._run_command(["npm", "run", "build"], self.project_path)
        build_score = 100 if build_result["success"] else 0
        
        self.report["dimensions"]["engineering"] = {
            "type_safety_score": type_score,
            "build_success_score": build_score,
            "tsc_output": tsc_result["stdout"] if tsc_result["success"] else tsc_result["stderr"],
            "build_error": build_result["stderr"] if not build_result["success"] else None
        }
        return (type_score + build_score) / 2

    def evaluate_business_alignment(self):
        """
        Proxies for Business Value:
        - Maintainability (Complexity)
        - Project Structure (Does it look like a real app?)
        """
        print("  💼 Checking Business Alignment (Maintainability)...")
        src_path = self.project_path / "src"
        if not src_path.exists():
            return 0
        
        components = list(src_path.rglob("*.tsx"))
        lines_of_code = 0
        large_files = []
        
        for comp in components:
            try:
                lines = comp.read_text().splitlines()
                count = len(lines)
                lines_of_code += count
                if count > 250: # Business Rule: Files > 250 lines are "Tech Debt"
                    large_files.append(f"{comp.name} ({count} lines)")
            except:
                pass
                
        # Structure Check
        required_files = ["package.json", "tsconfig.json", "README.md"]
        missing_files = [f for f in required_files if not (self.project_path / f).exists()]
        structure_score = 100 if not missing_files else 50
        
        # Tech Debt Penalty
        debt_penalty = len(large_files) * 15
        maintainability_score = max(0, 100 - debt_penalty)

        self.report["dimensions"]["business_alignment"] = {
            "structure_score": structure_score,
            "maintainability_score": maintainability_score,
            "tech_debt_files": large_files,
            "total_loc": lines_of_code
        }
        return (structure_score + maintainability_score) / 2

    def evaluate_system_health(self):
        """
        System Output Health:
        - Did we generate the right amount of code?
        - Are there suspicious empty files?
        """
        print("  🏥 Assessing System Output Health...")
        empty_files = []
        for p in self.project_path.rglob("*"):
            if p.is_file() and p.stat().st_size == 0 and p.name != ".gitkeep":
                empty_files.append(p.name)
        
        health_score = 100 - (len(empty_files) * 20)
        self.report["dimensions"]["system_health"] = {
            "empty_file_count": len(empty_files),
            "empty_files": empty_files,
            "score": max(0, health_score)
        }
        return max(0, health_score)

    def run(self):
        print(f"\n📊 ANTIGRAVITY DEVELOPER EVALUATION TOOL")
        print(f"Target: {self.project_path.name}")
        print("="*50)
        
        # Pre-req: Install
        if not (self.project_path / "node_modules").exists():
            print("  📦 Installing dependencies for accurate check...")
            self._run_command(["npm", "install"], self.project_path)

        eng_score = self.evaluate_engineering()
        biz_score = self.evaluate_business_alignment()
        sys_score = self.evaluate_system_health()
        
        final_score = round((eng_score + biz_score + sys_score) / 3, 2)
        self.report["final_score"] = final_score
        
        print("\n" + "="*50)
        print(f"🏁 FINAL SCORE: {final_score}/100")
        print(f"  • Engineering Verified: {eng_score}")
        print(f"  • Business Alignment:   {biz_score}")
        print(f"  • System Health:        {sys_score}")
        print("="*50)
        
        return self.report

if __name__ == "__main__":
    import sys
    # Default to current dir or first arg
    path = sys.argv[1] if len(sys.argv) > 1 else "."
    evaluator = OfflineSystemEvaluator(path)
    report = evaluator.run()
    
    # Save Report
    with open("DEV_EVAL_REPORT.json", "w") as f:
        json.dump(report, f, indent=2)
    print(f"\n📝 Detailed JSON report saved to DEV_EVAL_REPORT.json")
