#!/usr/bin/env python3
"""Test script to validate modular planning agent with NotebookLM prompt."""

import asyncio
from pathlib import Path
from agents.planning.agent import run_modular_planning_agent


async def test_modular_planning():
    """Test the modular planning agent with NotebookLM prompt."""

    print("=" * 80)
    print("MODULAR PLANNING AGENT DEBUG TEST")
    print("=" * 80)
    print()

    # Load the NotebookLM prompt
    prompt_path = Path("NotebookLM_Test_Prompt.md")
    if not prompt_path.exists():
        print(f"❌ ERROR: {prompt_path} not found")
        return False

    prompt_text = prompt_path.read_text()

    print("Step 1: Loading NotebookLM prompt")
    print("-" * 80)
    print(f"✅ Prompt loaded: {len(prompt_text)} characters")
    print()

    print("Step 2: Calling modular planning agent")
    print("-" * 80)
    print("⚠️  Watch for DEBUG messages from detect_screen_specifications tool!")
    print()

    try:
        result = await run_modular_planning_agent(
            user_description=prompt_text
        )

        print()
        print("Step 3: Analyzing result")
        print("-" * 80)

        print(f"✅ Result received")
        print(f"   Epics: {len(result.epics)}")

        # Show first 3 epics
        for i, epic in enumerate(result.epics[:3]):
            print(f"\nEpic {i+1}:")
            print(f"   ID: {epic.id}")
            print(f"   Name: {epic.name}")
            print(f"   Files: {len(epic.files)} files")

        # Check if component-based epics were created
        print()
        print("Step 4: Validation")
        print("-" * 80)

        if len(result.epics) >= 4:
            print(f"✅ Created {len(result.epics)} epics (expected: 4 for NotebookLM)")
        else:
            print(f"❌ Only created {len(result.epics)} epics (expected: 4)")

        # Check if epic names contain NotebookLM components
        epic_names = [e.name.lower() for e in result.epics]
        has_sidebar = any("sidebar" in name or "source" in name for name in epic_names)
        has_header = any("header" in name or "navigation" in name for name in epic_names)
        has_chat = any("chat" in name or "main" in name for name in epic_names)

        if has_sidebar:
            print("✅ Found Sidebar/Source epic")
        else:
            print("❌ No Sidebar/Source epic found")

        if has_header:
            print("✅ Found Header/Navigation epic")
        else:
            print("❌ No Header/Navigation epic found")

        if has_chat:
            print("✅ Found Chat/Main epic")
        else:
            print("❌ No Chat/Main epic found")

        print()
        success = len(result.epics) >= 4 and has_sidebar and has_header and has_chat

        if success:
            print("✅ MODULAR PLANNING TEST PASSED")
            print("The agent correctly detected component-based specifications!")
        else:
            print("❌ MODULAR PLANNING TEST FAILED")
            print("The agent did not create component-based epics.")

        return success

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print()
    success = asyncio.run(test_modular_planning())
    print()
    print("=" * 80)
    exit(0 if success else 1)
