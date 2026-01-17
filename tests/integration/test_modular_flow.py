"""Integration Test: Proof of Concept for Plan C Modular Flow."""
import os
import json
import shutil
import unittest.mock
import typer
from pathlib import Path
from core.models import ProjectState, ModularEpic, EpicStatus
from core.state_manager import StateManager
from core.impact_mapper import ImpactMapper
from agents.orchestrator.privacy_bridge import PrivacyBridge

def run_stress_test():
    print("🧪 STARTING PLAN C MODULAR STRESS TEST\n")
    
    # 1. Setup Mock Project Directory
    test_dir = Path("output/stress_test_project")
    if test_dir.exists():
        shutil.rmtree(test_dir)
    test_dir.mkdir(parents=True)
    
    manager = StateManager(test_dir)
    state = manager.initialize("StressTestApp")
    
    # 2. Simulate Epic 1: The 'Core' (Direct Build)
    print("🚀 STEP 1: Building Epic 1 (Identity & Core)")
    epic1 = ModularEpic(
        id="EPIC_01",
        name="Core Layout",
        description="Main navigation and base styles",
        files=["src/App.tsx", "src/components/atoms/Button.tsx"],
        status=EpicStatus.PENDING
    )
    manager.add_epic(epic1)
    manager.activate_epic("EPIC_01")
    
    # Simulate file creation
    for f in epic1.files:
        path = test_dir / f
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("// Mock Core File")
    
    # FREEZE EPIC 1
    manager.freeze_epic("EPIC_01")
    print("✅ EPIC_01 Created and FROZEN.\n")
    
    # 3. Simulate Epic 2: The 'Feature' (Surgical Wiring)
    print("🚀 STEP 2: Building Epic 2 (New Feature with Wiring)")
    epic2 = ModularEpic(
        id="EPIC_02",
        name="User Dashboard",
        description="Main dashboard view",
        files=["src/pages/Dashboard.tsx"],
        status=EpicStatus.PENDING
    )
    manager.add_epic(epic2)
    manager.activate_epic("EPIC_02")
    
    # IMPACT ASSESSMENT
    mapper = ImpactMapper(manager.current_state)
    report = mapper.assess_epic_impact(epic2)
    
    print(f"📋 Impact Report for {epic2.name}:")
    print(f"   - Target: {report.active_target_files}")
    print(f"   - Frozen Impacts: {report.frozen_impacts}")
    print(f"   - Risk: {report.risk_score}")
    print(f"   - Reasoning: {report.reasoning}\n")
    
    # 4. Privacy Bridge Enforcement
    print("🛡️  Involving Privacy Bridge...")
    bridge = PrivacyBridge(manager)
    
    # We try to 'access' the feature files AND the frozen App.tsx
    target_files = epic2.files + ["src/App.tsx"]
    
    print(f"Attempting to write to: {target_files}")
    # Mocking typer.confirm to return True ('y')
    with unittest.mock.patch('typer.confirm', return_value=True):
        access_granted = bridge.verify_write_access(target_files)
        
    if access_granted:
        print("✅ Privacy Bridge: ACCESS GRANTED (after user consent).")
        print(f"   - EPIC_01 Status now: {manager.current_state.get_epic('EPIC_01').status}")
    else:
        print("🛑 Privacy Bridge: ACCESS DENIED.")

    # 5. Final State Check
    print("\n💾 Final Project State Check:")
    with open(test_dir / ".antigravity/state.json", "r") as f:
        saved_state = json.load(f)
        print(json.dumps(saved_state, indent=2))

    print("\n✨ STRESS TEST COMPLETE: The Tesla is holding the road.")

if __name__ == "__main__":
    run_stress_test()
