import pytest
import os
os.environ["OPENAI_API_KEY"] = "dummy"

from typer.testing import CliRunner
from main import app
from unittest.mock import patch, AsyncMock

runner = CliRunner()

@pytest.fixture(autouse=True)
def mock_env():
    with patch.dict(os.environ, {"OPENAI_API_KEY": "dummy"}):
        yield

def test_cli_new_text_skip_preview_mocked():
    """Test 'new' command with text input and skip_preview=True."""
    mock_output = {
        "project_path": "/tmp/test-project",
        "generated_files": ["src/App.tsx"],
        "dev_command": "npm run dev"
    }
    
    with patch("main.run_orchestrator", new_callable=AsyncMock) as mock_run:
        mock_run.return_value = mock_output
        
        result = runner.invoke(app, ["new", "Build a dashboard", "--skip-preview"])
        
        assert result.exit_code == 0
        assert "✅ Prototype successfully generated!" in result.stdout
        assert "Fast-path enabled" in result.stdout
        
        # Verify orchestrator was called with correct args
        mock_run.assert_called_once_with(
            input_value="Build a dashboard",
            context="",
            skip_preview=True
        )

def test_cli_new_screenshot_mocked():
    """Test 'new' command with screenshot input."""
    mock_output = {
        "project_path": "/tmp/test-project",
        "generated_files": ["src/App.tsx"],
        "dev_command": "npm run dev"
    }
    
    with patch("main.run_orchestrator", new_callable=AsyncMock) as mock_run:
        mock_run.return_value = mock_output
        
        result = runner.invoke(app, ["new", "screenshot.png", "--context", "Make it dark mode"])
        
        assert result.exit_code == 0
        assert "🎨 Preview-first mode enabled" in result.stdout
        
        mock_run.assert_called_once_with(
            input_value="screenshot.png",
            context="Make it dark mode",
            skip_preview=False
        )
