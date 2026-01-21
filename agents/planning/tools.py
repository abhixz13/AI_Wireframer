"""Testable utility functions for Planning Agent.

These functions provide the core logic for analyzing user descriptions
and suggesting React application structures. They are designed to be
unit-testable and can be used by the Planning Agent's PydanticAI tools.
"""

import re
from typing import Any, Dict, List

from core.models import PromptMetadata


def extract_page_keywords(description: str) -> List[str]:
    """Extract likely page/route keywords from description.

    Args:
        description: Natural language description of the app

    Returns:
        List of detected page keywords

    Examples:
        >>> extract_page_keywords("dashboard and settings pages")
        ['dashboard', 'settings']
        >>> extract_page_keywords("simple counter")
        []
    """
    common_pages = [
        "dashboard",
        "home",
        "profile",
        "settings",
        "login",
        "signup",
        "about",
        "contact",
        "admin",
        "checkout",
        "cart",
    ]
    found = [page for page in common_pages if page in description.lower()]
    return found


def infer_navigation_type(page_count: int) -> str:
    """Determine navigation pattern based on page count.

    Args:
        page_count: Number of pages in the application

    Returns:
        Navigation type: 'none' | 'top-nav' | 'sidebar' | 'mega-menu'

    Examples:
        >>> infer_navigation_type(1)
        'none'
        >>> infer_navigation_type(3)
        'top-nav'
        >>> infer_navigation_type(5)
        'sidebar'
    """
    if page_count <= 1:
        return "none"
    elif page_count <= 3:
        return "top-nav"
    elif page_count <= 8:
        return "sidebar"
    else:
        return "mega-menu"


def suggest_layout_types(route_paths: List[str]) -> Dict[str, str]:
    """Suggest appropriate layout for each route based on path patterns.

    Args:
        route_paths: List of route paths (e.g., ['/login', '/dashboard'])

    Returns:
        Dict mapping route -> layout name

    Examples:
        >>> suggest_layout_types(['/login', '/dashboard'])
        {'/login': 'AuthLayout', '/dashboard': 'MainLayout'}
    """
    layout_map = {}

    for path in route_paths:
        if any(
            auth_term in path
            for auth_term in ["/login", "/signup", "/register", "/forgot-password"]
        ):
            layout_map[path] = "AuthLayout"
        elif "/admin" in path:
            layout_map[path] = "AdminLayout"
        else:
            layout_map[path] = "MainLayout"

    return layout_map


def detect_required_contexts(description: str) -> List[str]:
    """Detect if global state management contexts are needed.

    Args:
        description: Natural language description of the app

    Returns:
        List of Context provider names (e.g., ['AuthContext', 'CartContext'])

    Examples:
        >>> detect_required_contexts("user authentication and shopping cart")
        ['AuthContext', 'CartContext']
    """
    contexts = []

    context_keywords = {
        "AuthContext": ["auth", "login", "user", "session", "profile"],
        "ThemeContext": ["theme", "dark mode", "light mode", "appearance"],
        "CartContext": ["cart", "shopping", "checkout", "basket"],
        "NotificationContext": ["notification", "alert", "toast", "message"],
    }

    for context_name, keywords in context_keywords.items():
        if any(kw in description.lower() for kw in keywords):
            contexts.append(context_name)

    return contexts


def suggest_atomic_components(feature_description: str) -> Dict[str, List[str]]:
    """Suggest Atomic Design component breakdown based on features.

    Args:
        feature_description: Description of app features

    Returns:
        Dict with keys: 'atoms', 'molecules', 'organisms'

    Examples:
        >>> result = suggest_atomic_components("search form with button")
        >>> 'Button' in result['atoms']
        True
        >>> 'SearchBar' in result['molecules']
        True
    """
    atoms = []
    molecules = []
    organisms = []

    desc_lower = feature_description.lower()

    # Atoms (always needed)
    atoms = ["Button", "Input", "Label"]

    # Conditional atoms
    if "image" in desc_lower or "photo" in desc_lower:
        atoms.append("Avatar")
    if "status" in desc_lower or "badge" in desc_lower:
        atoms.append("Badge")
    if "icon" in desc_lower:
        atoms.append("Icon")

    # Molecules
    if "search" in desc_lower:
        molecules.append("SearchBar")
    if "form" in desc_lower:
        molecules.extend(["FormField", "FormError"])
    if "nav" in desc_lower or "menu" in desc_lower:
        molecules.append("NavItem")

    # Organisms
    if "header" in desc_lower:
        organisms.append("Header")
    if "sidebar" in desc_lower:
        organisms.append("Sidebar")
    if "table" in desc_lower or "list" in desc_lower:
        organisms.append("DataTable")
    if "card" in desc_lower and "grid" in desc_lower:
        organisms.append("CardGrid")

    return {
        "atoms": list(set(atoms)),
        "molecules": list(set(molecules)),
        "organisms": list(set(organisms)),
    }


def extract_screen_sequences(description: str) -> List[Dict[str, Any]]:
    """Detect numbered screen specifications in user prompts.

    This function identifies screen-first decomposition patterns where the user
    explicitly specifies screens in sequence (Screen 1, Screen 2, etc.) rather
    than feature-based decomposition (Auth, Dashboard, Settings).

    Args:
        description: Natural language description of the app

    Returns:
        List of detected screens with structure:
        [
            {
                "screen_num": 1,
                "name": "Risk Alert Dashboard",
                "keywords": ["dashboard", "risk", "alert"],
                "start_line": 6,
                "data_points": ["NVDA", "BTC", "$124,500"]
            },
            ...
        ]

    Examples:
        >>> desc = "Screen 1: Dashboard with NVDA data\\nScreen 2: Timeline"
        >>> result = extract_screen_sequences(desc)
        >>> len(result)
        2
        >>> result[0]["screen_num"]
        1
        >>> "dashboard" in result[0]["keywords"]
        True
    """
    screens = []

    # Split the description into lines and find screen markers
    lines = description.split("\n")
    screen_starts = []

    # Find all lines that start screen sections or component specifications
    # Supports multiple patterns:
    # - "Screen 1:", "Page 2:", "Modal 3:", "View 4:"
    # - "### 1. Left Sidebar", "## 2. Header"
    # - "1. Dashboard", "2. Main Content"
    for i, line in enumerate(lines):
        # Pattern 1: Traditional screen numbering (Screen 1:, Page 2:)
        match = re.match(
            r"^\s*(?:Screen|Page|Modal|View)\s+(\d+)", line, re.IGNORECASE
        )

        # Pattern 2: Markdown heading with number (### 1. Left Sidebar)
        if not match:
            match = re.match(
                r"^\s*#{1,6}\s+(\d+)\.?\s+(.+)", line, re.IGNORECASE
            )

        # Pattern 3: Simple numbered list (1. Dashboard, 2. Header)
        if not match:
            match = re.match(
                r"^\s*(\d+)\.?\s+((?:Left|Right|Main|Top|Bottom|Center)?\s*(?:Sidebar|Header|Footer|Navigation|Panel|Section|Area|Zone|Content|Modal|View|Dashboard|Timeline|List|Grid|Card|Form|Menu)[^a-z]*)",
                line,
                re.IGNORECASE
            )

        if match:
            screen_num = int(match.group(1))
            screen_starts.append((i, screen_num, line))

    # Process each screen section
    for idx, (line_num, screen_num, header_line) in enumerate(screen_starts):
        # Determine where this screen's content ends
        if idx + 1 < len(screen_starts):
            end_line = screen_starts[idx + 1][0]
        else:
            end_line = len(lines)

        # Extract content for this screen
        content_lines = lines[line_num : end_line]
        content = "\n".join(content_lines).strip()

        # Extract screen/component name from first line
        # Handle multiple patterns:
        # - "Screen 1: Dashboard" → "Dashboard"
        # - "### 1. Left Sidebar" → "Left Sidebar"
        # - "1. Main Chat Area (Interaction)" → "Main Chat Area (Interaction)"
        first_line = content_lines[0].strip()

        # Remove "Screen N", "Page N", "Modal N", "View N"
        name = re.sub(
            r"^(?:Screen|Page|Modal|View)\s+\d+[\s:]*", "", first_line, flags=re.IGNORECASE
        )
        # Remove markdown headers (###)
        name = re.sub(r"^#{1,6}\s*", "", name)
        # Remove leading number and dot (1., 2., etc.)
        name = re.sub(r"^\d+\.?\s*", "", name)
        # Remove "Specifications:", "Details:", etc.
        name = re.sub(r"\s*(?:Specifications?|Details?):?\s*", "", name).strip()

        # Extract keywords from content
        keywords = []
        content_lower = content.lower()

        # Common UI keywords
        ui_keywords = [
            "dashboard",
            "timeline",
            "modal",
            "banner",
            "list",
            "grid",
            "card",
            "form",
            "navigation",
            "header",
            "footer",
            "sidebar",
            "button",
            "slider",
            "alert",
        ]

        for kw in ui_keywords:
            if kw in content_lower:
                keywords.append(kw)

        # Extract data points (stock tickers, dollar amounts, percentages)
        data_points = []

        # Stock tickers (2-5 uppercase letters)
        tickers = re.findall(r"\b[A-Z]{2,5}\b", content)
        # Filter out common words that aren't tickers
        non_tickers = {"THE", "AND", "FOR", "WITH", "THIS", "THAT", "FROM"}
        tickers = [t for t in tickers if t not in non_tickers]
        data_points.extend(tickers)

        # Dollar amounts
        dollars = re.findall(r"\$[\d,]+(?:\.\d{2})?", content)
        data_points.extend(dollars)

        # Percentages
        percentages = re.findall(r"\d+%", content)
        data_points.extend(percentages)

        screens.append(
            {
                "screen_num": screen_num,
                "name": name,
                "keywords": list(set(keywords)),
                "start_line": line_num,
                "data_points": list(set(data_points)),
            }
        )

    return sorted(screens, key=lambda x: x["screen_num"])


def extract_prompt_metadata(description: str) -> PromptMetadata:
    """Extract structured metadata from user prompt for validation.

    Phase 1.7: This enables zero-cost heuristic validation before LLM calls.
    Extracts countable features (screens, data points, components) and flags
    (auth requirements, explicit screen structure).

    Args:
        description: Natural language description of the app

    Returns:
        PromptMetadata with extracted characteristics

    Examples:
        >>> desc = "Screen 1: Dashboard\\nNVDA: $500\\nTimeline component"
        >>> meta = extract_prompt_metadata(desc)
        >>> meta.num_screens
        1
        >>> meta.has_explicit_screens
        True
        >>> "timeline" in meta.component_keywords
        True
    """
    # Extract screen count using existing function
    screens = extract_screen_sequences(description)
    num_screens = len(screens)
    has_explicit_screens = num_screens > 0

    # Count data points from screen extraction
    data_point_count = 0
    if screens:
        for screen in screens:
            data_point_count += len(screen.get("data_points", []))
    else:
        # Fallback: count data patterns in full description
        desc_content = description
        tickers = re.findall(r"\b[A-Z]{2,5}\b", desc_content)
        non_tickers = {"THE", "AND", "FOR", "WITH", "THIS", "THAT", "FROM", "SCREEN", "PAGE"}
        tickers = [t for t in tickers if t not in non_tickers]
        dollars = re.findall(r"\$[\d,]+(?:\.\d{2})?", desc_content)
        percentages = re.findall(r"\d+%", desc_content)
        data_point_count = len(tickers) + len(dollars) + len(percentages)

    # Extract component keywords
    component_keywords = []
    desc_lower = description.lower()

    # UI component patterns
    ui_components = [
        "timeline",
        "slider",
        "carousel",
        "accordion",
        "modal",
        "dropdown",
        "tabs",
        "chart",
        "graph",
        "table",
        "grid",
        "list",
        "card",
        "form",
        "button",
        "input",
        "search",
        "filter",
        "navigation",
        "sidebar",
        "header",
        "footer",
        "banner",
        "alert",
        "notification",
    ]

    for component in ui_components:
        if component in desc_lower:
            component_keywords.append(component)

    # Detect authentication requirements
    auth_keywords = ["login", "signup", "sign up", "authentication", "auth", "user", "profile", "register"]
    requires_auth = any(kw in desc_lower for kw in auth_keywords)

    return PromptMetadata(
        num_screens=num_screens,
        data_point_count=data_point_count,
        component_keywords=component_keywords,
        requires_auth=requires_auth,
        has_explicit_screens=has_explicit_screens,
    )
