import pytest
from pathlib import Path
from core.models import ProjectPlan, RouteSpec, ComponentHierarchy, ThemeTokens
from tools.drafting import generate_preview_html

@pytest.fixture
def sample_plan():
    return ProjectPlan(
        reasoning_summary="A modern SaaS dashboard for monitoring cloud resources.",
        project_name="CloudMonitor",
        routes=[
            RouteSpec(path="/", component="LandingPage", layout="PublicLayout"),
            RouteSpec(path="/dashboard", component="DashboardPage", layout="AppLayout", requires_auth=True),
        ],
        components=ComponentHierarchy(
            layouts=["AppLayout", "PublicLayout"],
            pages=[{"name": "DashboardPage", "imports": []}],
            organisms=["Navigation", "ResourceGrid"],
            molecules=["StatCard", "UserMenu"],
            atoms=["Button", "Badge"]
        ),
        theme=ThemeTokens(
            primary_color="#3b82f6",
            secondary_color="#64748b",
            border_radius="rounded-xl"
        )
    )

def test_generate_preview_html(sample_plan, tmp_path):
    # Setup
    output_dir = tmp_path / "previews"
    
    # Execute
    preview_path = generate_preview_html(sample_plan, output_dir)
    
    # Assert
    assert preview_path.exists()
    assert preview_path.name == "preview.html"
    
    with open(preview_path, "r") as f:
        content = f.read()
        assert "<title>CloudMonitor - Vision Preview</title>" in content
        assert "CloudMonitor" in content
        assert "A modern SaaS dashboard" in content
        assert "LandingPage" in content
        assert "DashboardPage" in content
        assert "ResourceGrid" in content
        assert "StatCard" in content
        assert "Button" in content
        assert "#3b82f6" in content
        assert "rounded-xl" in content

def test_generate_preview_empty_components(tmp_path):
    plan = ProjectPlan(
        reasoning_summary="Test plan",
        project_name="TestProject",
        routes=[],
        components=ComponentHierarchy(layouts=[], pages=[], organisms=[], molecules=[], atoms=[]),
        theme=ThemeTokens()
    )
    
    preview_path = generate_preview_html(plan, tmp_path)
    assert preview_path.exists()
    
    with open(preview_path, "r") as f:
        content = f.read()
        assert "None defined" in content
