import pytest
import os
os.environ["OPENAI_API_KEY"] = "dummy"

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from core.models import ProjectPlan, RouteSpec, ComponentHierarchy, ThemeTokens
from agents.orchestrator.tools import refine_project_plan

@pytest.fixture
def sample_plan():
    return ProjectPlan(
        reasoning_summary="Initial Plan",
        project_name="TestApp",
        routes=[RouteSpec(path="/", component="Home")],
        components=ComponentHierarchy(),
        theme=ThemeTokens(primary_color="blue-500", dark_mode=False)
    )

@pytest.mark.asyncio
async def test_refine_project_plan_mocked(sample_plan):
    """Test refinement logic with mocked LLM to avoid API costs during unit tests."""
    
    # Define the expected "refined" outcome
    refined_plan = sample_plan.model_copy()
    refined_plan.theme.dark_mode = True
    refined_plan.reasoning_summary = "Updated to dark mode"
    
    # Mock the agent.run method
    mock_result = MagicMock()
    mock_result.data = refined_plan
    
    with patch("agents.orchestrator.tools.refinement_agent.run", new_callable=AsyncMock) as mock_run:
        mock_run.return_value = mock_result
        
        # Act
        result = await refine_project_plan(sample_plan, "Make it dark mode")
        
        # Assert
        assert result.theme.dark_mode is True
        assert result.reasoning_summary == "Updated to dark mode"
        
        # Verify prompt construction
        call_args = mock_run.call_args[0][0]
        assert "Current Plan (JSON):" in call_args
        assert "Make it dark mode" in call_args
