#!/usr/bin/env python3
"""Quick test script for refinement loop debugging."""

import asyncio
from pathlib import Path
from core.models import ProjectPlan
from agents.orchestrator.tools import refine_project_plan


async def test_refinement():
    """Test the refinement function with a simple example."""

    print("=" * 80)
    print("REFINEMENT LOOP DEBUG TEST")
    print("=" * 80)
    print()

    # Create a minimal test plan
    test_plan_json = {
        "project_name": "test-app",
        "reasoning_summary": "A simple test application",
        "routes": [
            {
                "path": "/",
                "component": "HomePage",
                "layout": "MainLayout",
                "requires_auth": False
            }
        ],
        "components": {
            "organisms": [],
            "molecules": [],
            "atoms": ["Button", "Input"],
            "layouts": ["MainLayout"]
        },
        "theme": {
            "primary_color": "#3B82F6",  # blue-600
            "secondary_color": "#6B7280",  # gray-600
            "background_color": "#FFFFFF",
            "text_color": "#111827",
            "font_family": "Inter, system-ui, sans-serif",
            "border_radius": "rounded-lg",
            "dark_mode": False,
            "spacing_unit": "4"
        },
        "required_contexts": [],
        "navigation_type": "none"
    }

    print("Step 1: Creating test ProjectPlan")
    print("-" * 80)
    original_plan = ProjectPlan(**test_plan_json)
    print(f"✅ Original plan created")
    print(f"   Project: {original_plan.project_name}")
    print(f"   Primary color: {original_plan.theme.primary_color}")
    print(f"   Routes: {[r.path for r in original_plan.routes]}")
    print()

    print("Step 2: Testing refinement with feedback: 'Change primary color to red'")
    print("-" * 80)

    try:
        refined_plan = await refine_project_plan(
            current_plan=original_plan,
            feedback="Change the primary color to red (#EF4444)"
        )

        print()
        print("Step 3: Comparing results")
        print("-" * 80)

        print(f"Original primary color: {original_plan.theme.primary_color}")
        print(f"Refined primary color:  {refined_plan.theme.primary_color}")
        print()

        if original_plan.theme.primary_color == refined_plan.theme.primary_color:
            print("❌ FAILED: Color did not change!")
            print()
            print("This means the refinement agent either:")
            print("1. Is not receiving the feedback correctly")
            print("2. Is not modifying the plan")
            print("3. The LLM is ignoring the instruction")
            return False
        else:
            print("✅ SUCCESS: Color changed successfully!")
            print()
            print(f"Change detected: {original_plan.theme.primary_color} → {refined_plan.theme.primary_color}")
            return True

    except Exception as e:
        print(f"\n❌ ERROR: Refinement failed with exception:")
        print(f"   {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print()
    success = asyncio.run(test_refinement())
    print()
    print("=" * 80)
    if success:
        print("✅ REFINEMENT TEST PASSED")
    else:
        print("❌ REFINEMENT TEST FAILED")
    print("=" * 80)
    print()

    exit(0 if success else 1)
