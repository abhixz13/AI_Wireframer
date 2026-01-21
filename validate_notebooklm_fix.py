#!/usr/bin/env python3
"""Validation script for NotebookLM pattern detection fix.

This script validates that the Planning Agent can now correctly detect
component-based specifications (### 1. Component Name) in addition to
the original screen-based specifications (Screen 1:).
"""

from pathlib import Path
from agents.planning.tools import extract_screen_sequences


def main():
    print("=" * 80)
    print("NotebookLM Pattern Detection Fix - Validation Report")
    print("=" * 80)
    print()

    # Load the NotebookLM prompt
    prompt_path = Path("NotebookLM_Test_Prompt.md")
    if not prompt_path.exists():
        print(f"❌ ERROR: {prompt_path} not found")
        return False

    prompt_text = prompt_path.read_text()

    print("Step 1: Testing extract_screen_sequences() with NotebookLM prompt")
    print("-" * 80)

    components = extract_screen_sequences(prompt_text)

    print(f"Components detected: {len(components)}")
    print()

    if len(components) == 0:
        print("❌ FAILED: No components detected")
        return False

    # Display detected components
    for comp in components:
        print(f"Component {comp['screen_num']}: {comp['name']}")
        print(f"  Keywords: {', '.join(comp['keywords'][:8])}")
        print(f"  Data points: {len(comp['data_points'])} found")
        print()

    print("Step 2: Validation Checks")
    print("-" * 80)

    checks_passed = 0
    total_checks = 0

    # Check 1: Should detect 4 components
    total_checks += 1
    expected_components = 4
    if len(components) == expected_components:
        print(f"✅ Detected {expected_components} components (expected: 4)")
        checks_passed += 1
    else:
        print(f"❌ Detected {len(components)} components (expected: 4)")

    # Check 2: Component 1 should be "Left Sidebar"
    total_checks += 1
    if "Sidebar" in components[0]["name"] or "Source" in components[0]["name"]:
        print(f"✅ Component 1 name is correct: '{components[0]['name']}'")
        checks_passed += 1
    else:
        print(f"❌ Component 1 name incorrect: '{components[0]['name']}'")

    # Check 3: Should detect sidebar keyword
    total_checks += 1
    if "sidebar" in components[0]["keywords"]:
        print("✅ 'sidebar' keyword detected in Component 1")
        checks_passed += 1
    else:
        print(f"❌ 'sidebar' keyword missing (found: {components[0]['keywords']})")

    # Check 4: Component 2 should be "Header"
    total_checks += 1
    if "Header" in components[1]["name"]:
        print(f"✅ Component 2 name is correct: '{components[1]['name']}'")
        checks_passed += 1
    else:
        print(f"❌ Component 2 name incorrect: '{components[1]['name']}'")

    # Check 5: Component 3 should be "Chat" or "Main"
    total_checks += 1
    if "Chat" in components[2]["name"] or "Main" in components[2]["name"]:
        print(f"✅ Component 3 name is correct: '{components[2]['name']}'")
        checks_passed += 1
    else:
        print(f"❌ Component 3 name incorrect: '{components[2]['name']}'")

    # Check 6: Component 4 should be "Guide" or "Dashboard"
    total_checks += 1
    if "Guide" in components[3]["name"] or "Dashboard" in components[3]["name"]:
        print(f"✅ Component 4 name is correct: '{components[3]['name']}'")
        checks_passed += 1
    else:
        print(f"❌ Component 4 name incorrect: '{components[3]['name']}'")

    print()
    print("=" * 80)
    print(f"Validation Results: {checks_passed}/{total_checks} checks passed")
    print("=" * 80)
    print()

    if checks_passed == total_checks:
        print("✅ ALL CHECKS PASSED - Fix is validated and working correctly!")
        print()
        print("What this means:")
        print("- Planning Agent can now detect component-based specifications")
        print("- NotebookLM-style prompts (### 1. Component) are properly recognized")
        print("- The system will create correct epics for UI component layouts")
        print()
        return True
    else:
        print(f"⚠️  PARTIAL PASS - {checks_passed}/{total_checks} checks passed")
        print("Some validation checks failed. Review the output above.")
        print()
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
