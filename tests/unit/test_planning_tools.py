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
extract_screen_sequences = tools.extract_screen_sequences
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


class TestExtractScreenSequences:
    """Tests for extract_screen_sequences function."""

    def test_detect_three_screens(self):
        """Should detect three numbered screen specifications."""
        description = """
        Screen 1 Specifications: The Dashboard
        Main dashboard content here

        Screen 2 Specifications: Timeline View
        Timeline content here

        Screen 3 Specifications: Approval Modal
        Modal content here
        """
        result = extract_screen_sequences(description)
        assert len(result) == 3
        assert result[0]["screen_num"] == 1
        assert result[1]["screen_num"] == 2
        assert result[2]["screen_num"] == 3

    def test_extract_screen_names(self):
        """Should extract screen names correctly."""
        description = """
        Screen 1: Risk Alert Dashboard
        Content here

        Screen 2: The Reasoning View
        More content
        """
        result = extract_screen_sequences(description)
        assert "Risk Alert Dashboard" in result[0]["name"]
        assert "Reasoning View" in result[1]["name"]

    def test_extract_ui_keywords(self):
        """Should extract UI component keywords from screen content."""
        description = """
        Screen 1: Dashboard with timeline and modal
        Shows a banner with alert button and navigation sidebar
        """
        result = extract_screen_sequences(description)
        keywords = result[0]["keywords"]
        assert "dashboard" in keywords
        assert "timeline" in keywords
        assert "modal" in keywords
        assert "banner" in keywords
        assert "alert" in keywords
        assert "button" in keywords
        assert "navigation" in keywords
        assert "sidebar" in keywords

    def test_extract_stock_tickers(self):
        """Should extract stock ticker symbols from content."""
        description = """
        Screen 1: Portfolio Dashboard
        Holdings: NVDA Stock, BTC Crypto, SOL Crypto
        """
        result = extract_screen_sequences(description)
        data = result[0]["data_points"]
        assert "NVDA" in data
        assert "BTC" in data
        assert "SOL" in data

    def test_extract_dollar_amounts(self):
        """Should extract dollar amounts from content."""
        description = """
        Screen 1: Financial Summary
        Total Portfolio Value: $124,500
        Estimated Fees: $12.50
        Tax Event: +$145.00
        """
        result = extract_screen_sequences(description)
        data = result[0]["data_points"]
        assert "$124,500" in data or "$124" in data  # Regex may vary
        assert "$12.50" in data or "$12" in data
        assert "$145.00" in data or "$145" in data

    def test_extract_percentages(self):
        """Should extract percentage values from content."""
        description = """
        Screen 1: Performance Metrics
        NVDA showing +4% today
        Tech sector exposure: 42%
        Deviation: +7%
        """
        result = extract_screen_sequences(description)
        data = result[0]["data_points"]
        assert "4%" in data
        assert "42%" in data
        assert "7%" in data

    def test_no_screens_returns_empty(self):
        """Should return empty list when no screen patterns found."""
        description = "Build a dashboard with authentication and settings"
        result = extract_screen_sequences(description)
        assert len(result) == 0

    def test_page_pattern_alternative(self):
        """Should detect 'Page N:' as alternative to 'Screen N:'."""
        description = """
        Page 1: Home
        Content here

        Page 2: About
        More content
        """
        result = extract_screen_sequences(description)
        assert len(result) == 2
        assert result[0]["screen_num"] == 1
        assert result[1]["screen_num"] == 2

    def test_screens_sorted_by_number(self):
        """Should return screens sorted by screen number."""
        description = """
        Screen 3: Third
        Screen 1: First
        Screen 2: Second
        """
        result = extract_screen_sequences(description)
        assert result[0]["screen_num"] == 1
        assert result[1]["screen_num"] == 2
        assert result[2]["screen_num"] == 3

    def test_filter_common_words_from_tickers(self):
        """Should not treat common words as stock tickers."""
        description = """
        Screen 1: Dashboard
        THE user can view FOR their holdings WITH real-time data
        """
        result = extract_screen_sequences(description)
        data = result[0]["data_points"]
        assert "THE" not in data
        assert "FOR" not in data
        assert "WITH" not in data

    def test_real_world_investment_tracker(self):
        """Should handle the actual Agentic Investment Tracker prompt."""
        description = """
        Screen 1 Specifications: The Dashboard & Risk Alert
        Total Portfolio Value: $124,500
        NVDA Stock (showing +4% today)
        BTC Crypto (showing -1% today)
        Risk Agent Alert: Portfolio Drift Detected
        Tech sector exposure exceeds your 35% limit

        Screen 2 Specifications: The Reasoning View (Vertical Timeline)
        Agent Logic Report with timeline
        Current tech exposure: 42%. Deviation: +7%

        Screen 3 Specifications: The Approval Modal & Tax Impact
        SELL: 15 Units NVDA @ Market Price
        Est. Capital Gains Tax Event: +$145.00
        Portfolio Health After Trade: 98% Aligned
        """
        result = extract_screen_sequences(description)

        # Should detect 3 screens
        assert len(result) == 3

        # Screen 1 data
        screen1_data = result[0]["data_points"]
        assert "NVDA" in screen1_data
        assert "BTC" in screen1_data
        assert "$124,500" in screen1_data or "$124" in screen1_data
        assert "4%" in screen1_data
        assert "35%" in screen1_data

        # Screen 1 keywords
        screen1_kw = result[0]["keywords"]
        assert "dashboard" in screen1_kw
        assert "alert" in screen1_kw

        # Screen 2 data
        screen2_data = result[1]["data_points"]
        assert "42%" in screen2_data
        assert "7%" in screen2_data

        # Screen 2 keywords
        screen2_kw = result[1]["keywords"]
        assert "timeline" in screen2_kw

        # Screen 3 data
        screen3_data = result[2]["data_points"]
        assert "NVDA" in screen3_data
        assert "$145.00" in screen3_data or "$145" in screen3_data
        assert "98%" in screen3_data

        # Screen 3 keywords
        screen3_kw = result[2]["keywords"]
        assert "modal" in screen3_kw


def test_extract_screen_sequences_markdown_heading_pattern():
    """Test detection of markdown heading pattern (### 1. Component Name)."""
    description = """
# Test Application

## UI Layout Requirements

### 1. Left Sidebar (Source Management)
- Add Source button
- List of documents
- Checkboxes for selection

### 2. Header (Navigation & Identity)
- Breadcrumb navigation
- Share button
- User avatar

### 3. Main Chat Area
- Chat messages
- Input field at bottom
"""

    result = extract_screen_sequences(description)

    # Should detect 3 components
    assert len(result) == 3

    # Check component 1
    assert result[0]["screen_num"] == 1
    assert "Left Sidebar" in result[0]["name"]
    assert "sidebar" in result[0]["keywords"]
    assert "button" in result[0]["keywords"]

    # Check component 2
    assert result[1]["screen_num"] == 2
    assert "Header" in result[1]["name"]
    assert "header" in result[1]["keywords"]
    assert "navigation" in result[1]["keywords"]

    # Check component 3
    assert result[2]["screen_num"] == 3
    assert "Main Chat Area" in result[2]["name"]


def test_extract_screen_sequences_notebooklm_pattern():
    """Test detection with actual NotebookLM prompt structure."""
    description = """
## UI Layout Requirements

### 1. Left Sidebar (Source Management)
- **Title**: "Sources" with a count indicator.
- **Action**: "Add Source" button (primary icon button).
- **List**: A list of uploaded documents (PDFs, URLs, Text).

### 2. Header (Navigation & Identity)
- **Left**: Breadcrumb: "My Notebooks / Physics Research".
- **Right**: Share button, Notebook Guide button, User profile avatar.

### 3. Main Chat Area (Interaction)
- **Empty State**: Centered heading with suggestion chips.
- **Chat History**: User messages and AI responses with citations.
- **Input Field**: Prominent input bar with paperclip icon.

### 4. Notebook Guide (Dashboard View)
- **Summary**: Auto-generated summary of sources.
- **Key Topics**: Cloud or list of extracted keywords.
- **Audio Overview**: Card with play/pause waveform.
"""

    result = extract_screen_sequences(description)

    # Should detect 4 components
    assert len(result) == 4

    # Component 1: Source Management
    assert result[0]["screen_num"] == 1
    assert "Left Sidebar" in result[0]["name"] or "Source Management" in result[0]["name"]
    assert "sidebar" in result[0]["keywords"]

    # Component 2: Header
    assert result[1]["screen_num"] == 2
    assert "Header" in result[1]["name"]
    assert "navigation" in result[1]["keywords"] or "header" in result[1]["keywords"]

    # Component 3: Chat Area
    assert result[2]["screen_num"] == 3
    assert "Chat" in result[2]["name"] or "Main" in result[2]["name"]

    # Component 4: Notebook Guide
    assert result[3]["screen_num"] == 4
    assert "Guide" in result[3]["name"] or "Dashboard" in result[3]["name"]


def test_extract_screen_sequences_simple_numbered_list():
    """Test detection of simple numbered list (1. Component, 2. Component)."""
    description = """
Build a dashboard with:

1. Left Sidebar with navigation menu
2. Main Dashboard showing analytics charts
3. Top Header with user profile
4. Footer with copyright info
"""

    result = extract_screen_sequences(description)

    # Should detect 4 components
    assert len(result) == 4

    assert result[0]["screen_num"] == 1
    assert "Sidebar" in result[0]["name"]

    assert result[1]["screen_num"] == 2
    assert "Dashboard" in result[1]["name"]

    assert result[2]["screen_num"] == 3
    assert "Header" in result[2]["name"]

    assert result[3]["screen_num"] == 4
    assert "Footer" in result[3]["name"]
