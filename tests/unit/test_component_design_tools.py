"""Lightweight unit tests for Component Design Agent tools.

Run with: pytest tests/unit/test_component_design_tools.py -v --cov=agents/component_design/tools
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import importlib.util
spec = importlib.util.spec_from_file_location(
    "tools",
    Path(__file__).parent.parent.parent / "agents" / "component_design" / "tools.py"
)
tools = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tools)

extract_atomic_components = tools.extract_atomic_components
suggest_layouts_from_structure = tools.suggest_layouts_from_structure
map_element_to_component_type = tools.map_element_to_component_type
generate_component_props = tools.generate_component_props
infer_page_components = tools.infer_page_components
build_component_hierarchy = tools.build_component_hierarchy


class TestExtractAtomicComponents:
    """Tests for extract_atomic_components function."""

    def test_categorizes_atoms(self):
        """Test that atoms are correctly identified."""
        elements = [
            {"type": "button"},
            {"type": "input"},
        ]
        result = extract_atomic_components(elements)

        assert "button" in result["atoms"]
        assert "input" in result["atoms"]

    def test_categorizes_organisms(self):
        """Test that organisms are correctly identified."""
        elements = [
            {"type": "header"},
            {"type": "sidebar"},
            {"type": "datatable"},
        ]
        result = extract_atomic_components(elements)

        assert "header" in result["organisms"]
        assert "sidebar" in result["organisms"]
        assert "datatable" in result["organisms"]

    def test_always_includes_base_atoms(self):
        """Test that base atoms are always included."""
        result = extract_atomic_components([])

        assert "Button" in result["atoms"]
        assert "Input" in result["atoms"]
        assert "Label" in result["atoms"]


class TestSuggestLayoutsFromStructure:
    """Tests for suggest_layouts_from_structure function."""

    def test_always_includes_main_layout(self):
        """Test that MainLayout is always suggested."""
        result = suggest_layouts_from_structure({})

        assert "MainLayout" in result

    def test_suggests_auth_layout(self):
        """Test that AuthLayout is suggested for login pages."""
        layout = {"sections": [{"name": "login"}]}
        result = suggest_layouts_from_structure(layout)

        assert "AuthLayout" in result

    def test_suggests_admin_layout(self):
        """Test that AdminLayout is suggested for admin pages."""
        layout = {"sections": [{"name": "admin"}]}
        result = suggest_layouts_from_structure(layout)

        assert "AdminLayout" in result


class TestMapElementToComponentType:
    """Tests for map_element_to_component_type function."""

    def test_maps_button(self):
        """Test mapping button element."""
        result = map_element_to_component_type({"type": "button"})
        assert result == "Button"

    def test_maps_table_to_datatable(self):
        """Test mapping table to DataTable."""
        result = map_element_to_component_type({"type": "table"})
        assert result == "DataTable"

    def test_handles_unknown_types(self):
        """Test handling of unknown element types."""
        result = map_element_to_component_type({"type": "CustomWidget"})
        assert result == "CustomWidget"


class TestGenerateComponentProps:
    """Tests for generate_component_props function."""

    def test_generates_button_props(self):
        """Test prop generation for buttons."""
        result = generate_component_props("Button", "atom")

        assert "onClick" in result
        assert "disabled" in result
        assert "className" in result

    def test_generates_input_props(self):
        """Test prop generation for inputs."""
        result = generate_component_props("SearchBar", "molecule")

        assert "value" in result
        assert "onChange" in result
        assert "placeholder" in result

    def test_includes_common_props(self):
        """Test that className is always included."""
        result = generate_component_props("Card", "organism")

        assert "className" in result


class TestInferPageComponents:
    """Tests for infer_page_components function."""

    def test_creates_home_page(self):
        """Test that HomePage is always created."""
        result = infer_page_components([], [])

        assert any(page["name"] == "HomePage" for page in result)

    def test_creates_dashboard_for_tables(self):
        """Test that DashboardPage is created for data tables."""
        result = infer_page_components([], ["DataTable"])

        assert any(page["name"] == "DashboardPage" for page in result)


class TestBuildComponentHierarchy:
    """Tests for build_component_hierarchy function."""

    def test_builds_complete_hierarchy(self):
        """Test building complete component hierarchy."""
        layout = {"sections": []}
        elements = [{"type": "header"}, {"type": "button"}]
        styling = {}

        result = build_component_hierarchy(layout, elements, styling)

        assert "layouts" in result
        assert "pages" in result
        assert "organisms" in result
        assert "molecules" in result
        assert "atoms" in result

    def test_includes_layouts(self):
        """Test that layouts are included."""
        result = build_component_hierarchy({}, [], {})

        assert "MainLayout" in result["layouts"]
