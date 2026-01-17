"""Testable utility functions for Planning Agent.

These functions provide the core logic for analyzing user descriptions
and suggesting React application structures. They are designed to be
unit-testable and can be used by the Planning Agent's PydanticAI tools.
"""

from typing import Any, Dict, List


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
