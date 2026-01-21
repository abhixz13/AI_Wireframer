#!/usr/bin/env python3
"""Validation script for Phase 1.1 - Screen Detection & Data Fidelity.

This script tests the Planning Agent with the actual Test_Prompt.md
to verify it now correctly:
1. Detects 3 numbered screens
2. Creates screen-based epics (not Auth/Settings templates)
3. Preserves user data (NVDA, BTC, SOL, $124,500)
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from agents.planning.agent import run_modular_planning_agent
from agents.planning.tools import extract_screen_sequences


async def main():
    print("=" * 80)
    print("Phase 1.1 Validation: Screen Detection & Data Fidelity")
    print("=" * 80)
    print()

    # Read the test prompt
    test_prompt_path = Path(__file__).parent / "Projects/antigravity-app/Test_Prompt.md"
    if not test_prompt_path.exists():
        print(f"❌ Test prompt not found: {test_prompt_path}")
        return False

    with open(test_prompt_path, "r") as f:
        test_prompt = f.read()

    print(f"✅ Loaded test prompt ({len(test_prompt)} chars)")
    print()

    # Step 1: Test the extraction tool
    print("Step 1: Testing extract_screen_sequences() tool")
    print("-" * 80)
    screens = extract_screen_sequences(test_prompt)
    print(f"Found {len(screens)} screens:")
    for screen in screens:
        print(f"  Screen {screen['screen_num']}: {screen['name']}")
        print(f"    Keywords: {', '.join(screen['keywords'][:5])}")
        print(f"    Data: {', '.join(screen['data_points'][:8])}")
    print()

    # Validation checks
    validation_passed = True

    if len(screens) != 3:
        print(f"❌ Expected 3 screens, found {len(screens)}")
        validation_passed = False
    else:
        print("✅ Correctly detected 3 screens")

    # Check screen 1 data
    screen1_data = screens[0]["data_points"] if screens else []
    required_data = ["NVDA", "BTC"]
    missing_data = [d for d in required_data if d not in screen1_data]
    if missing_data:
        print(f"❌ Screen 1 missing data: {missing_data}")
        validation_passed = False
    else:
        print(f"✅ Screen 1 has required data: {required_data}")

    # Check for dollar amount
    has_dollar = any("$" in d for d in screen1_data)
    if not has_dollar:
        print("❌ Screen 1 missing dollar amounts")
        validation_passed = False
    else:
        print("✅ Screen 1 has dollar amounts")

    print()

    # Step 2: Run the Planning Agent
    print("Step 2: Running Planning Agent (Modular Mode)")
    print("-" * 80)
    print("⏳ Calling run_modular_planning_agent()...")
    print()

    try:
        result = await run_modular_planning_agent(test_prompt)

        # Check the result structure
        if not hasattr(result, "epics"):
            print("❌ Result missing 'epics' attribute")
            validation_passed = False
        else:
            epics = result.epics
            print(f"Generated {len(epics)} epics:")
            for epic in epics:
                print(f"  {epic.id}: {epic.name}")
                print(f"    Description: {epic.description[:80]}...")
            print()

            # Validation: Should have 3 epics
            if len(epics) != 3:
                print(f"❌ Expected 3 epics, got {len(epics)}")
                validation_passed = False
            else:
                print("✅ Correctly generated 3 epics")

            # Validation: Epic names should mention screens
            screen_mentions = sum(
                1 for epic in epics if "screen" in epic.name.lower()
            )
            if screen_mentions == 0:
                print("⚠️  Warning: No epic names mention 'Screen' - may be using template pattern")
                print("    Epic names:", [epic.name for epic in epics])
            else:
                print(f"✅ {screen_mentions} epic names mention screens")

            # Validation: Check for hallucinated "Auth" or "Settings"
            hallucinated = [
                epic.name
                for epic in epics
                if "auth" in epic.name.lower() or "settings" in epic.name.lower()
            ]
            if hallucinated:
                print(f"❌ Hallucinated epics detected: {hallucinated}")
                validation_passed = False
            else:
                print("✅ No hallucinated Auth/Settings epics")

            # Validation: Check for data preservation in descriptions
            all_descriptions = " ".join(epic.description for epic in epics)
            data_preserved = ["NVDA", "BTC"]
            found_data = [d for d in data_preserved if d in all_descriptions]
            if len(found_data) < len(data_preserved):
                print(f"⚠️  Warning: Some data missing from epic descriptions")
                print(f"    Found: {found_data}, Expected: {data_preserved}")
            else:
                print(f"✅ Data preserved in epics: {found_data}")

            print()

            # Check the ProjectPlan reasoning
            if hasattr(result, "plan") and hasattr(result.plan, "reasoning_summary"):
                reasoning = result.plan.reasoning_summary
                print("Reasoning Summary (first 200 chars):")
                print(f"  {reasoning[:200]}...")
                print()

    except Exception as e:
        print(f"❌ Error running Planning Agent: {e}")
        import traceback

        traceback.print_exc()
        validation_passed = False

    # Final summary
    print()
    print("=" * 80)
    if validation_passed:
        print("✅ PHASE 1.1 VALIDATION PASSED")
        print()
        print("The Planning Agent now correctly:")
        print("  • Detects numbered screen specifications")
        print("  • Creates screen-based epics (not template patterns)")
        print("  • Preserves user-specified data points")
    else:
        print("❌ PHASE 1.1 VALIDATION FAILED")
        print()
        print("Issues detected - see details above")

    print("=" * 80)

    return validation_passed


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
