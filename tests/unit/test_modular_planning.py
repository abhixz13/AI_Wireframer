import pytest
from agents.planning.agent import run_modular_planning_agent
from core.models import ModularProjectPlan

@pytest.mark.asyncio
async def test_modular_planning_mocked():
    """Test the modular planning data structure with mocked output."""
    from unittest.mock import patch, MagicMock
    from core.models import ProjectPlan, ModularEpic, EpicStatus, RouteSpec, ComponentHierarchy
    
    expected_result = ModularProjectPlan(
        plan=ProjectPlan(
            reasoning_summary="Test reasoning",
            project_name="TestApp",
            routes=[RouteSpec(path="/", component="HomePage")],
            components=ComponentHierarchy(pages=[{"name": "HomePage", "imports": []}])
        ),
        epics=[
            ModularEpic(
                id="EPIC_01",
                name="Phase 1",
                description="Initial setup",
                status=EpicStatus.PENDING,
                files=["src/App.tsx"]
            )
        ]
    )
    
    # Mock the agent run using patch
    with patch("agents.planning.agent.modular_planning_agent.run") as mock_run:
        mock_run.return_value = MagicMock(output=expected_result)
        
        from agents.planning.agent import run_modular_planning_agent
        result = await run_modular_planning_agent("Build a test app")
        
        assert result.plan.project_name == "TestApp"
        assert len(result.epics) == 1
        assert result.epics[0].id == "EPIC_01"
