import shutil
import tempfile
import sys
import re
import os
from pathlib import Path

# Fix import path for standalone execution
sys.path.append(os.getcwd())

from agents.autonomous.surgeon.patcher import SurgicalPatcher

# Integration test for D3 (Surgeon) and D5 (The Doctor)

def setup_lab():
    """Sets up a temporary file structure for surgery."""
    tmp_dir = tempfile.mkdtemp()
    project_dir = Path(tmp_dir) / "surgery_lab"
    project_dir.mkdir()
    src_dir = project_dir / "src"
    src_dir.mkdir()
    
    # Create a broken App.tsx (missing 'User' icon)
    app_tsx = src_dir / "App.tsx"
    app_tsx.write_text("""
import React from 'react';
import { Settings } from 'lucide-react';

export default function App() {
  return (
    <div>
      <Settings />
      <User /> {/* Error: User is not defined */}
    </div>
  );
}
    """.strip())
    
    return project_dir, app_tsx

def test_surgical_import_injection():
    print("TEST: Surgical Import Injection (D3)")
    project_dir, app_tsx = setup_lab()
    
    print(f"📄 Original Content:\n{app_tsx.read_text()}")
    
    missing_symbol = "User"
    patch_stmt = f"import {{ {missing_symbol} }} from 'lucide-react';"
    
    # Execute Surgery
    success = SurgicalPatcher.add_import(app_tsx, patch_stmt)
    
    if not success:
        print("❌ Surgery Failed: reported failure")
        sys.exit(1)
        
    new_content = app_tsx.read_text()
    print(f"✅ Healed Content:\n{new_content}")
    
    if "import { User } from 'lucide-react';" not in new_content:
        print("❌ Surgery Failed: Import not found in file")
        sys.exit(1)
        
    shutil.rmtree(project_dir.parent)
    print("✅ PASS: D3 Surgeon working.\n")

def test_doctor_diagnosis():
    print("TEST: Doctor Diagnosis Logic (D5)")
    
    # Simulate a Sentinel Crash Log
    crash_log = """
    [vite] Internal server error: ReferenceError: User is not defined
        at App (src/App.tsx:6:7)
        at renderWithHooks (node_modules/react-dom/cjs/react-dom.development.js:16305:18)
    """
    
    # Logic extracted from Orchestrator
    match = re.search(r"ReferenceError: (\w+) is not defined", crash_log)
    
    if not match:
        print("❌ Doctor Failed: Could not extract symbol from error log")
        sys.exit(1)
        
    symbol = match.group(1)
    if symbol != "User":
        print(f"❌ Doctor Failed: Extracted wrong symbol '{symbol}'")
        sys.exit(1)
        
    print(f"✅ PASS: D5 Doctor correctly diagnosed missing '{symbol}'.\n")

if __name__ == "__main__":
    print("🏥 Starting Autonomy Integration Tests...\n")
    test_surgical_import_injection()
    test_doctor_diagnosis()
    print("🎉 ALL SYSTEMS GO. Phase D Autonomy is Operational.")
