"""Testable helper functions for Component Design Agent.

Pure functions for mapping wireframes to React components.
"""
from typing import Dict, List, Any


def extract_atomic_components(elements: List[Dict[str, Any]]) -> Dict[str, List[str]]:
    """Extract and categorize components by Atomic Design level.

    Args:
        elements: List of UI elements from WireframeSpec

    Returns:
        Dict with 'atoms', 'molecules', 'organisms' keys
    """
    atoms = set()
    molecules = set()
    organisms = set()

    for element in elements:
        elem_type = element.get("type", "").lower()

        # Atoms (indivisible)
        if elem_type in ["button", "input", "label", "badge", "icon", "avatar", "checkbox", "radio", "toggle"]:
            atoms.add(element.get("type"))

        # Molecules (simple groups)
        elif elem_type in ["searchbar", "formfield", "navitem", "breadcrumb", "alert", "toast", "card", "listitem"]:
            molecules.add(element.get("type"))

        # Organisms (complex sections)
        elif elem_type in ["header", "sidebar", "footer", "navigation", "hero", "productgrid", "datatable", "modal", "drawer", "table"]:
            organisms.add(element.get("type"))

    # Always include base atoms
    atoms.update(["Button", "Input", "Label"])

    return {
        "atoms": sorted(list(atoms)),
        "molecules": sorted(list(molecules)),
        "organisms": sorted(list(organisms)),
    }


def suggest_layouts_from_structure(layout: Dict[str, Any]) -> List[str]:
    """Suggest layout components based on page structure.

    Args:
        layout: Layout specification from WireframeSpec

    Returns:
        List of layout component names
    """
    layouts = ["MainLayout"]  # Default layout

    sections = layout.get("sections", [])

    # Check for authentication pages
    section_names = [s.get("name", "").lower() if isinstance(s, dict) else str(s).lower() for s in sections]

    if any("login" in name or "signup" in name or "auth" in name for name in section_names):
        layouts.append("AuthLayout")

    if any("admin" in name for name in section_names):
        layouts.append("AdminLayout")

    return sorted(list(set(layouts)))


def map_element_to_component_type(element: Dict[str, Any]) -> str:
    """Map a wireframe element to a React component type.

    Args:
        element: Element from WireframeSpec

    Returns:
        Component type string (e.g., 'DataTable', 'SearchBar')
    """
    elem_type = element.get("type", "Unknown")

    # Normalize to PascalCase
    component_map = {
        "button": "Button",
        "input": "Input",
        "searchbar": "SearchBar",
        "header": "Header",
        "sidebar": "Sidebar",
        "footer": "Footer",
        "datatable": "DataTable",
        "table": "DataTable",
        "card": "Card",
        "nav": "Navigation",
        "navigation": "Navigation",
    }

    return component_map.get(elem_type.lower(), elem_type)


def generate_component_props(component_name: str, component_type: str) -> Dict[str, str]:
    """Generate TypeScript prop definitions for a component.

    Args:
        component_name: Component name (e.g., 'SearchBar')
        component_type: Type category ('atom', 'molecule', 'organism')

    Returns:
        Dict of prop_name -> TypeScript type
    """
    props = {}

    # Common props for all components
    props["className"] = "string"

    # Type-specific props
    if "button" in component_name.lower():
        props.update({
            "onClick": "() => void",
            "disabled": "boolean",
            "variant": "'primary' | 'secondary' | 'outline'",
        })

    elif "input" in component_name.lower() or "search" in component_name.lower():
        props.update({
            "value": "string",
            "onChange": "(value: string) => void",
            "placeholder": "string",
        })

    elif "table" in component_name.lower():
        props.update({
            "data": "any[]",
            "columns": "Column[]",
            "onRowClick": "(row: any) => void",
        })

    elif "card" in component_name.lower():
        props.update({
            "title": "string",
            "children": "React.ReactNode",
        })

    return props


def infer_page_components(sections: List[Any], organisms: List[str]) -> List[Dict[str, Any]]:
    """Infer page components from layout sections.

    Args:
        sections: Layout sections from WireframeSpec
        organisms: List of organism component names

    Returns:
        List of page specifications
    """
    pages = []

    # Default home page
    pages.append({
        "name": "HomePage",
        "imports": [org for org in organisms if org in ["Header", "Hero", "Footer"]],
    })

    # Dashboard page if we have data-heavy organisms
    if any("table" in org.lower() or "grid" in org.lower() for org in organisms):
        pages.append({
            "name": "DashboardPage",
            "imports": [org for org in organisms if org in ["Header", "Sidebar", "DataTable"]],
        })

    return pages


def build_component_hierarchy(
    layout: Dict[str, Any],
    elements: List[Dict[str, Any]],
    styling: Dict[str, Any],
) -> Dict[str, Any]:
    """Build complete component hierarchy from wireframe spec.

    Main orchestration function that combines all helper functions.

    Args:
        layout: Layout specification
        elements: UI elements detected
        styling: Styling information

    Returns:
        ComponentHierarchy dict
    """
    # Extract components
    atomic = extract_atomic_components(elements)

    # Suggest layouts
    layouts = suggest_layouts_from_structure(layout)

    # Infer pages
    pages = infer_page_components(layout.get("sections", []), atomic["organisms"])

    return {
        "layouts": layouts,
        "pages": pages,
        "organisms": atomic["organisms"],
        "molecules": atomic["molecules"],
        "atoms": atomic["atoms"],
        "global_contexts": [],  # Can be enhanced later
    }
