"""Lightweight unit tests for Orchestrator Agent tools.

Run with: pytest tests/unit/test_orchestrator_tools.py -v --cov=agents/orchestrator/tools
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import importlib.util
spec = importlib.util.spec_from_file_location(
    "tools",
    Path(__file__).parent.parent.parent / "agents" / "orchestrator" / "tools.py"
)
tools = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tools)

detect_input_type = tools.detect_input_type
validate_screenshot_path = tools.validate_screenshot_path
generate_project_name = tools.generate_project_name
extract_project_metadata = tools.extract_project_metadata


class TestDetectInputType:
    """Tests for detect_input_type function."""

    def test_detects_screenshot_path(self):
        """Test detection of screenshot file paths."""
        # Use glob to find the file (macOS filesystem issue with special chars)
        mock_data_dir = Path(__file__).parent / "mock-data"
        png_files = list(mock_data_dir.glob("Screenshot*.png"))

        if not png_files:
            import pytest
            pytest.skip("Test screenshot not found")

        test_file = png_files[0]
        result = detect_input_type(str(test_file))
        assert result == "screenshot"

    def test_detects_text_description(self):
        """Test detection of text descriptions."""
        result = detect_input_type("Build a todo app with user authentication")
        assert result == "text"

    def test_nonexistent_image_path_as_text(self):
        """Test that nonexistent image paths are treated as text."""
        result = detect_input_type("nonexistent.png")
        assert result == "text"


class TestValidateScreenshotPath:
    """Tests for validate_screenshot_path function."""

    def test_valid_screenshot(self):
        """Test validation of valid screenshot."""
        # Use glob to find the file (macOS filesystem issue with special chars)
        mock_data_dir = Path(__file__).parent / "mock-data"
        png_files = list(mock_data_dir.glob("Screenshot*.png"))

        if not png_files:
            import pytest
            pytest.skip("Test screenshot not found")

        test_file = png_files[0]
        is_valid, error = validate_screenshot_path(str(test_file))

        assert is_valid is True
        assert error == ""

    def test_missing_file(self):
        """Test validation of missing file."""
        is_valid, error = validate_screenshot_path("nonexistent.png")

        assert is_valid is False
        assert "not found" in error.lower()


class TestGenerateProjectName:
    """Tests for generate_project_name function."""

    def test_generates_kebab_case(self):
        """Test generation of kebab-case names."""
        result = generate_project_name("Build a Todo App")
        assert result == "build-a-todo"

    def test_handles_special_characters(self):
        """Test handling of special characters."""
        result = generate_project_name("E-commerce Store!")
        assert result == "e-commerce-store"

    def test_limits_to_three_words(self):
        """Test limiting to three words."""
        result = generate_project_name("Build a very complex todo app")
        assert result == "build-a-very"

    def test_handles_empty_input(self):
        """Test fallback for empty input."""
        result = generate_project_name("")
        assert result == "prototype"


class TestExtractProjectMetadata:
    """Tests for extract_project_metadata function."""

    def test_extracts_basic_metadata(self):
        """Test extraction of basic metadata."""
        result = extract_project_metadata("/path/to/my-app", "text")

        assert result["project_name"] == "my-app"
        assert result["input_type"] == "text"
        assert "project_path" in result
        assert "exists" in result

    def test_handles_nonexistent_path(self):
        """Test handling of nonexistent paths."""
        result = extract_project_metadata("/nonexistent/path", "screenshot")

        assert result["exists"] is False
