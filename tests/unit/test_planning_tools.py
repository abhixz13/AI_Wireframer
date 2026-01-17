"""Unit tests for Planning Agent tools.

Test coverage target: >80%
Run with: pytest tests/unit/test_planning_tools.py -v --cov=agents/planning/tools
"""

import sys
from pathlib import Path

# Add project root to path to allow direct import of tools
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Import directly from tools.py to avoid agent initialization
import importlib.util
spec = importlib.util.spec_from_file_location(
    "tools",
    Path(__file__).parent.parent.parent / "agents" / "planning" / "tools.py"
)
tools = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tools)

detect_required_contexts = tools.detect_required_contexts
extract_page_keywords = tools.extract_page_keywords
infer_navigation_type = tools.infer_navigation_type
suggest_atomic_components = tools.suggest_atomic_components
suggest_layout_types = tools.suggest_layout_types


class TestExtractPageKeywords:
    """Tests for extract_page_keywords function."""

    def test_extract_multiple_keywords(self):
        """Should extract multiple page keywords."""
        description = "Build an app with dashboard and settings pages"
        result = extract_page_keywords(description)
        assert "dashboard" in result
        assert "settings" in result

    def test_extract_no_keywords(self):
        """Should return empty list when no keywords found."""
        description = "Build a simple counter"
        result = extract_page_keywords(description)
        assert len(result) == 0

    def test_case_insensitive(self):
        """Should be case insensitive."""
        description = "DASHBOARD and PROFILE"
        result = extract_page_keywords(description)
        assert "dashboard" in result
        assert "profile" in result


class TestInferNavigationType:
    """Tests for infer_navigation_type function."""

    def test_none_for_single_page(self):
        """Should return 'none' for 0-1 pages."""
        assert infer_navigation_type(0) == "none"
        assert infer_navigation_type(1) == "none"

    def test_top_nav_for_few_pages(self):
        """Should return 'top-nav' for 2-3 pages."""
        assert infer_navigation_type(2) == "top-nav"
        assert infer_navigation_type(3) == "top-nav"

    def test_sidebar_for_medium_pages(self):
        """Should return 'sidebar' for 4-8 pages."""
        assert infer_navigation_type(4) == "sidebar"
        assert infer_navigation_type(5) == "sidebar"
        assert infer_navigation_type(8) == "sidebar"

    def test_mega_menu_for_many_pages(self):
        """Should return 'mega-menu' for 9+ pages."""
        assert infer_navigation_type(9) == "mega-menu"
        assert infer_navigation_type(15) == "mega-menu"


class TestDetectRequiredContexts:
    """Tests for detect_required_contexts function."""

    def test_detect_auth_context(self):
        """Should detect AuthContext from auth keywords."""
        description = "user login and authentication"
        contexts = detect_required_contexts(description)
        assert "AuthContext" in contexts

    def test_detect_multiple_contexts(self):
        """Should detect multiple contexts."""
        description = "user login and shopping cart with notifications"
        contexts = detect_required_contexts(description)
        assert "AuthContext" in contexts
        assert "CartContext" in contexts
        assert "NotificationContext" in contexts

    def test_detect_theme_context(self):
        """Should detect ThemeContext from theme keywords."""
        description = "dark mode and light mode toggle"
        contexts = detect_required_contexts(description)
        assert "ThemeContext" in contexts

    def test_no_contexts_needed(self):
        """Should return empty list when no contexts needed."""
        description = "simple static page"
        contexts = detect_required_contexts(description)
        assert len(contexts) == 0


class TestSuggestAtomicComponents:
    """Tests for suggest_atomic_components function."""

    def test_always_includes_base_atoms(self):
        """Should always include Button, Input, Label."""
        result = suggest_atomic_components("simple page")
        assert "Button" in result["atoms"]
        assert "Input" in result["atoms"]
        assert "Label" in result["atoms"]

    def test_detect_search_molecule(self):
        """Should detect SearchBar molecule."""
        result = suggest_atomic_components("search form with button")
        assert "SearchBar" in result["molecules"]

    def test_detect_form_molecules(self):
        """Should detect FormField and FormError for forms."""
        result = suggest_atomic_components("contact form")
        assert "FormField" in result["molecules"]
        assert "FormError" in result["molecules"]

    def test_detect_header_organism(self):
        """Should detect Header organism."""
        result = suggest_atomic_components("page with header")
        assert "Header" in result["organisms"]

    def test_detect_table_organism(self):
        """Should detect DataTable organism."""
        result = suggest_atomic_components("user list table")
        assert "DataTable" in result["organisms"]

    def test_no_duplicate_components(self):
        """Should not have duplicates in component lists."""
        result = suggest_atomic_components("form form form")
        assert len(result["molecules"]) == len(set(result["molecules"]))


class TestSuggestLayoutTypes:
    """Tests for suggest_layout_types function."""

    def test_auth_layout_for_login(self):
        """Should suggest AuthLayout for login routes."""
        routes = ["/login", "/signup"]
        result = suggest_layout_types(routes)
        assert result["/login"] == "AuthLayout"
        assert result["/signup"] == "AuthLayout"

    def test_admin_layout_for_admin(self):
        """Should suggest AdminLayout for admin routes."""
        routes = ["/admin/users", "/admin/settings"]
        result = suggest_layout_types(routes)
        assert result["/admin/users"] == "AdminLayout"
        assert result["/admin/settings"] == "AdminLayout"

    def test_main_layout_default(self):
        """Should suggest MainLayout as default."""
        routes = ["/dashboard", "/profile"]
        result = suggest_layout_types(routes)
        assert result["/dashboard"] == "MainLayout"
        assert result["/profile"] == "MainLayout"

    def test_mixed_layouts(self):
        """Should handle mixed route types."""
        routes = ["/login", "/dashboard", "/admin/users"]
        result = suggest_layout_types(routes)
        assert result["/login"] == "AuthLayout"
        assert result["/dashboard"] == "MainLayout"
        assert result["/admin/users"] == "AdminLayout"
