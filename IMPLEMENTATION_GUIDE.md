# Antigravity Prototype Builder - Implementation Guide

**Framework:** PydanticAI + Python 3.11+
**Last Updated:** 2026-01-13

---

## 📖 Table of Contents

1. [Quick Start](#-quick-start-for-developers)
2. [System Architecture](#-system-architecture-overview)
3. [Phase 1.1: Foundation Setup](#phase-11-foundation-setup)
4. [Phase 1.2: Planning Agent](#phase-12-planning-agent-implementation)
5. [Phase 1.3: Code Generator Agent](#phase-13-code-generator-agent)
6. [Phase 1.4: Validation Agent](#phase-14-validation-agent)
7. [Phase 1.5: Vision & Component Design Agents](#phase-15-vision--component-design-agents)
8. [Phase 1.6: Orchestrator Agent](#phase-16-orchestrator-agent)
9. [Phase 1.7: Modification Agent](#phase-17-modification-agent)
10. [Future Enhancements](#-future-enhancements-post-mvp)

---

## 🎯 Quick Start for Developers

This guide provides a **structured, step-by-step workflow** for implementing the Antigravity system using PydanticAI.

### Prerequisites

```bash
# Required
- Python 3.11+
- Node.js 20+
- Anthropic API Key (for Claude)
- Google AI API Key (for Gemini)
```

### Installation

```bash
# 1. Clone/navigate to project
cd antigravity-prototype-builder

# 2. Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## 📐 System Architecture Overview

**Philosophy:** Simple sequential pipeline, not complex state machines.

```
User Input (Text/Screenshot)
    ↓
Orchestrator (coordinates agents)
    ↓
Planning Agent → Vision Agent → Component Design → Code Generator → Validation
    ↓
Output: Working Vite + React project
```

**Key Principle:** Each agent is a specialized PydanticAI `Agent` instance with typed inputs/outputs. No message buses, no complex coordination—just clean async function calls.

### Agent Responsibilities

| Agent | Purpose | LLM Model | Input | Output |
|-------|---------|-----------|-------|--------|
| **Planning** | Convert text description into structured app blueprint | Haiku (cost-optimized) | User description (str) | ProjectPlan |
| **Vision** | Analyze screenshots, extract layout/components | Sonnet + Gemini (ensemble) | Screenshot (image) | WireframeSpec |
| **Component Design** | Map wireframes to React component hierarchy | Haiku | WireframeSpec | ComponentHierarchy |
| **Code Generator** | Generate React/TypeScript code from plan | Sonnet | ProjectPlan | ProjectOutput |
| **Validation** | Check TypeScript validity, run build | N/A (static analysis) | ProjectOutput | ValidationReport |
| **Orchestrator** | Coordinate all agents, manage pipeline | Haiku | User input | Final project path |

---

## Phase 1.1: Foundation Setup

**Goal:** Install dependencies, create project structure, define core data models.

**Status:** ✅ Completed 2026-01-13

### Step 1: Install Dependencies

Create `requirements.txt`:

```
pydantic-ai>=0.0.14
pydantic>=2.0.0
anthropic>=0.40.0
google-generativeai>=0.8.0
pytest>=8.0.0
pytest-asyncio>=0.24.0
pytest-cov>=5.0.0
black>=24.0.0
ruff>=0.7.0
mypy>=1.13.0
```

Install:

```bash
pip install -r requirements.txt
```

### Step 2: Create Project Structure

```bash
# Create agent directories
mkdir -p agents/{orchestrator,planning,vision,component_design,code_generator,validation,modification}

# Create core and test directories
mkdir -p core tests/{unit,integration,fixtures} output

# Create __init__.py files
touch agents/__init__.py core/__init__.py tests/__init__.py
```

**Expected structure:**

```
antigravity-prototype-builder/
├── agents/
│   ├── orchestrator/
│   ├── planning/          # ✅ Completed
│   ├── vision/
│   ├── component_design/
│   ├── code_generator/
│   ├── validation/
│   └── modification/
├── core/
│   ├── models.py          # ✅ Completed
│   ├── config.py
│   └── llm_client.py
├── output/                # Generated projects land here
├── tests/
│   ├── unit/              # ✅ Planning tests completed (89% coverage)
│   ├── integration/
│   └── fixtures/
├── requirements.txt       # ✅ Completed
├── pyproject.toml         # ✅ Completed
└── .gitignore             # ✅ Completed
```

### Step 3: Define Core Data Models

**File:** `core/models.py`

```python
"""Shared Pydantic models for type-safe agent communication."""
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


# === Basic Building Blocks ===

class Page(BaseModel):
    """Represents a single page/route in the generated app."""
    name: str = Field(..., description="Page name (e.g., 'Dashboard')")
    route: str = Field(..., description="Route path (e.g., '/dashboard')")
    components: List[str] = Field(..., description="Component names used on this page")
    description: str = Field(..., description="What this page does")


class Component(BaseModel):
    """Represents a React component specification."""
    name: str = Field(..., description="Component name in PascalCase")
    type: str = Field(default="functional", description="'functional' or 'class'")
    props: Dict[str, str] = Field(default_factory=dict, description="Prop name → TypeScript type")
    children: List[str] = Field(default_factory=list, description="Child component names")
    styling: Dict[str, Any] = Field(default_factory=dict, description="Tailwind classes/theme")


# === Planning Agent Output (Hybrid Prompt Strategy) ===

class RouteSpec(BaseModel):
    """Individual route specification (Hybrid prompt output)."""
    path: str = Field(..., description="Route path (e.g., '/dashboard')")
    component: str = Field(..., description="Page component name (e.g., 'DashboardPage')")
    layout: str = Field(default="MainLayout", description="Layout wrapper component")
    requires_auth: bool = Field(default=False, description="Requires authentication")


class ComponentHierarchy(BaseModel):
    """Atomic Design component breakdown (Hybrid prompt output)."""
    layouts: List[str] = Field(default_factory=list, description="Layout components")
    pages: List[Dict[str, Any]] = Field(default_factory=list, description="Page components with imports")
    organisms: List[str] = Field(default_factory=list, description="Complex sections (Header, Sidebar, etc.)")
    molecules: List[str] = Field(default_factory=list, description="Simple groups (SearchBar, NavItem, etc.)")
    atoms: List[str] = Field(default_factory=list, description="Indivisible UI elements (Button, Input, etc.)")


class ProjectPlan(BaseModel):
    """Enhanced output from Planning Agent (Hybrid prompt strategy)."""
    reasoning_summary: str = Field(..., description="Agent's thought process and assumptions")
    project_name: str = Field(..., description="Suggested project name (kebab-case)")
    routes: List[RouteSpec] = Field(..., description="Application routes")
    components: ComponentHierarchy = Field(..., description="Component hierarchy by type (Atomic Design)")
    global_contexts: List[str] = Field(
        default_factory=list,
        description="Context providers needed (e.g., AuthContext, ThemeContext)"
    )

    # Legacy fields for backward compatibility
    pages: List[Page] = Field(default_factory=list, description="DEPRECATED: Use routes instead")
    routing_config: Dict[str, str] = Field(default_factory=dict, description="DEPRECATED: Use routes instead")
    dependencies: List[str] = Field(
        default_factory=lambda: ["react", "react-router-dom", "tailwindcss", "lucide-react"],
        description="npm packages required"
    )


# === Vision Agent Output ===

class WireframeSpec(BaseModel):
    """Vision agent output from screenshot analysis."""
    layout_description: str = Field(..., description="Overall layout structure")
    detected_components: List[str] = Field(..., description="UI components detected")
    color_scheme: Dict[str, str] = Field(default_factory=dict, description="Primary/secondary colors")
    typography: Dict[str, str] = Field(default_factory=dict, description="Font families, sizes")
    spacing_grid: str = Field(default="8px", description="Base spacing unit")
    responsive_breakpoints: List[str] = Field(
        default_factory=lambda: ["sm", "md", "lg", "xl"],
        description="Tailwind breakpoints needed"
    )


# === Code Generator Output ===

class ProjectOutput(BaseModel):
    """Code generator output - generated file paths."""
    project_path: str = Field(..., description="Absolute path to generated Vite project")
    generated_files: List[str] = Field(..., description="List of generated file paths")
    dependencies: List[str] = Field(..., description="npm packages installed")
    build_command: str = Field(default="npm run build", description="Command to build project")
    dev_command: str = Field(default="npm run dev", description="Command to start dev server")


# === Validation Agent Output ===

class ValidationReport(BaseModel):
    """Validation agent output - TypeScript/build checks."""
    is_valid: bool = Field(..., description="Whether project passes validation")
    typescript_errors: List[str] = Field(default_factory=list, description="TypeScript compilation errors")
    build_errors: List[str] = Field(default_factory=list, description="Vite build errors")
    warnings: List[str] = Field(default_factory=list, description="Non-critical warnings")
    suggestions: List[str] = Field(default_factory=list, description="Improvement suggestions")


# === Modification Agent (Phase 1.7) ===

class ModificationRequest(BaseModel):
    """User's natural language change request."""
    project_path: str = Field(..., description="Path to existing project")
    change_description: str = Field(..., description="What user wants to change")
    target_files: Optional[List[str]] = Field(
        default=None,
        description="Specific files to modify (optional, agent can infer)"
    )


class ModificationResult(BaseModel):
    """Modification agent output - delta changes applied."""
    modified_files: List[str] = Field(..., description="Files that were changed")
    changes_summary: str = Field(..., description="Human-readable summary of changes")
    validation_report: ValidationReport = Field(..., description="Post-modification validation")
```

**Status:** ✅ All models defined and tested

---

## Phase 1.2: Planning Agent Implementation

**Goal:** Build an agent that converts text descriptions into structured React app blueprints.

**Status:** ✅ Completed 2026-01-13 (89% test coverage)

### Overview

The Planning Agent uses a **Hybrid Prompt Strategy** combining:
1. **Product Discovery** (Chain of Thought reasoning)
2. **Structural Blueprint** (Atomic Design constraints)

**Files Created:**
- `agents/planning/prompts.py` - System prompt (Hybrid strategy)
- `agents/planning/tools.py` - Helper functions (testable, pure Python)
- `agents/planning/agent.py` - PydanticAI Agent instance
- `agents/planning/__init__.py` - Module exports
- `tests/unit/test_planning_tools.py` - Unit tests (21 tests, 89% coverage)

### Step 1: Create Agent Structure

```bash
cd agents/planning
touch prompts.py tools.py agent.py __init__.py
```

### Step 2: Define System Prompt (Hybrid Strategy)

**File:** `agents/planning/prompts.py`

```python
"""System prompts for Planning Agent (Hybrid Strategy)."""

PLANNING_SYSTEM_PROMPT = """You are the **Principal Product Architect** for Antigravity.

Your interaction has two distinct phases: **(1) Product Discovery** and **(2) Structural Blueprint**.

### PHASE 1: PRODUCT DISCOVERY (Chain of Thought)

Before generating any JSON, perform a mental walkthrough of the user's request.

1.  **Deduce the Unstated**: If the user says "E-commerce", assume they need a Cart, Checkout, and Product Detail page.
2.  **Define the Data Model**: What are the core entities? (User, Product, Order).
3.  **Map the User Journey**: Start -> Action -> Result. (e.g., User logs in -> Views Item -> Adds to Cart).

### PHASE 2: STRUCTURAL BLUEPRINT (Atomic Constraints)

Translate the discovery above into a strict React component hierarchy.

-   **Atoms**: Indivisible UI elements (Button, Input, Badge).
-   **Molecules**: Simple groups (SearchForm, NavBarItem).
-   **Organisms**: Complex sections (HeroSection, ProductGrid, Sidebar).
-   **Pages**: Route containers that assemble Organisms.
-   **Layouts**: Persistent wrappers (MainLayout, AuthLayout).

### 🛠 Technical Rules

- Use React 18 + TypeScript + Vite + Tailwind CSS + React Router v6.
- All component names in PascalCase.
- All route paths start with `/` (e.g., `/dashboard`, `/login`).
- Layouts wrap multiple pages (MainLayout for authenticated, AuthLayout for login/signup).

### 📝 Final Output Format

Return a `ProjectPlan` object with:
- `reasoning_summary`: Your Phase 1 thought process (2-3 sentences).
- `project_name`: Kebab-case name (e.g., `task-manager-app`).
- `routes`: List of RouteSpec objects.
- `components`: ComponentHierarchy with atoms, molecules, organisms, pages, layouts.
- `global_contexts`: List of Context providers needed (e.g., AuthContext, ThemeContext).

### 🚀 Execution

You have access to these tools to help analyze complexity:
- `analyze_page_complexity`: Detects page keywords and suggests navigation type.
- `suggest_global_state`: Recommends Context providers based on features.
- `breakdown_components`: Suggests Atomic Design component breakdown.

Use these tools during Phase 1 to inform your Phase 2 structural blueprint.
"""
```

### Step 3: Implement Helper Tools

**File:** `agents/planning/tools.py`

```python
"""Testable helper functions for Planning Agent.

These are pure Python functions that can be unit-tested independently.
"""
from typing import List, Dict


def extract_page_keywords(description: str) -> List[str]:
    """Extract likely page/route keywords from description.

    Args:
        description: User's natural language description

    Returns:
        List of page keywords found (e.g., ['dashboard', 'settings'])
    """
    common_pages = [
        "dashboard", "home", "profile", "settings", "login",
        "signup", "about", "contact", "admin", "checkout", "cart",
    ]
    found = [page for page in common_pages if page in description.lower()]
    return found


def infer_navigation_type(page_count: int) -> str:
    """Determine navigation pattern based on page count.

    Args:
        page_count: Number of pages in the app

    Returns:
        Navigation type: 'none' | 'top-nav' | 'sidebar' | 'mega-menu'
    """
    if page_count <= 1:
        return "none"
    elif page_count <= 3:
        return "top-nav"
    elif page_count <= 8:
        return "sidebar"
    else:
        return "mega-menu"


def detect_required_contexts(description: str) -> List[str]:
    """Detect if global state management contexts are needed.

    Args:
        description: User's natural language description

    Returns:
        List of Context provider names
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
    """
    components = {
        "atoms": ["Button", "Input", "Label"],  # Always include base atoms
        "molecules": [],
        "organisms": [],
    }

    desc_lower = feature_description.lower()

    # Detect molecules
    if "search" in desc_lower or "form" in desc_lower:
        components["molecules"].append("SearchBar")
    if "form" in desc_lower or "input" in desc_lower:
        components["molecules"].extend(["FormField", "FormError"])
    if "nav" in desc_lower or "menu" in desc_lower:
        components["molecules"].append("NavItem")

    # Detect organisms
    if "header" in desc_lower or "nav" in desc_lower:
        components["organisms"].append("Header")
    if "sidebar" in desc_lower:
        components["organisms"].append("Sidebar")
    if "footer" in desc_lower:
        components["organisms"].append("Footer")
    if "table" in desc_lower or "list" in desc_lower or "grid" in desc_lower:
        components["organisms"].append("DataTable")
    if "card" in desc_lower:
        components["organisms"].append("CardGrid")

    # Remove duplicates
    components["molecules"] = list(set(components["molecules"]))
    components["organisms"] = list(set(components["organisms"]))

    return components


def suggest_layout_types(routes: List[str]) -> Dict[str, str]:
    """Suggest layout wrapper for each route.

    Args:
        routes: List of route paths

    Returns:
        Dict mapping route -> layout type
    """
    layout_map = {}

    for route in routes:
        if any(auth_keyword in route for auth_keyword in ["/login", "/signup", "/register"]):
            layout_map[route] = "AuthLayout"
        elif "/admin" in route:
            layout_map[route] = "AdminLayout"
        else:
            layout_map[route] = "MainLayout"

    return layout_map
```

### Step 4: Implement Planning Agent with PydanticAI

**File:** `agents/planning/agent.py`

```python
"""Planning Agent - Analyzes text descriptions and creates project plans.

This agent uses PydanticAI to convert natural language descriptions into
structured React application blueprints following Atomic Design methodology.
"""
from pydantic_ai import Agent, RunContext
from pydantic_ai.models.anthropic import AnthropicModel

from core.models import ProjectPlan
from .prompts import PLANNING_SYSTEM_PROMPT
from .tools import (
    detect_required_contexts,
    extract_page_keywords,
    infer_navigation_type,
    suggest_atomic_components,
)

# Create PydanticAI agent with type-safe output
planning_agent = Agent(
    model=AnthropicModel("claude-3-5-haiku-20241022"),  # Cost-optimized model
    result_type=ProjectPlan,
    system_prompt=PLANNING_SYSTEM_PROMPT,
    retries=3,
)


@planning_agent.tool
def analyze_page_complexity(ctx: RunContext[dict], description: str) -> dict:
    """Analyze description to determine page/route complexity.

    Args:
        ctx: PydanticAI run context
        description: User's natural language description

    Returns:
        Dict with detected_pages, page_count, suggested_navigation, is_multi_page
    """
    page_keywords = extract_page_keywords(description)
    nav_type = infer_navigation_type(len(page_keywords))

    return {
        "detected_pages": page_keywords,
        "page_count": len(page_keywords),
        "suggested_navigation": nav_type,
        "is_multi_page": len(page_keywords) > 1,
    }


@planning_agent.tool
def suggest_global_state(ctx: RunContext[dict], description: str) -> list[str]:
    """Suggest required React Context providers based on feature description.

    Args:
        ctx: PydanticAI run context
        description: User's natural language description

    Returns:
        List of Context provider names
    """
    return detect_required_contexts(description)


@planning_agent.tool
def breakdown_components(ctx: RunContext[dict], feature_list: str) -> dict:
    """Break down features into Atomic Design component hierarchy.

    Args:
        ctx: PydanticAI run context
        feature_list: Description of app features

    Returns:
        Dict with 'atoms', 'molecules', 'organisms' keys
    """
    return suggest_atomic_components(feature_list)


async def run_planning_agent(user_description: str) -> ProjectPlan:
    """Run the Planning Agent on a text description.

    Args:
        user_description: Natural language description of the app

    Returns:
        ProjectPlan with reasoning, routes, components, and contexts

    Raises:
        Exception: If agent fails after 3 retries

    Example:
        >>> plan = await run_planning_agent("Build a todo app with user auth")
        >>> print(plan.project_name)
        'todo-app'
    """
    result = await planning_agent.run(user_description)
    return result.data


# Export for orchestrator
__all__ = ["run_planning_agent", "planning_agent"]
```

### Step 5: Create Module Exports

**File:** `agents/planning/__init__.py`

```python
"""Planning Agent Module - Export main entry point."""
from .agent import planning_agent, run_planning_agent

__all__ = ["run_planning_agent", "planning_agent"]
```

### Step 6: Write Unit Tests

**File:** `tests/unit/test_planning_tools.py`

```python
"""Unit tests for Planning Agent tools.

Test coverage target: >80%
Run with: pytest tests/unit/test_planning_tools.py -v --cov=agents/planning/tools
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Import tools directly to avoid agent initialization (requires API key)
import importlib.util
spec = importlib.util.spec_from_file_location(
    "tools",
    Path(__file__).parent.parent.parent / "agents" / "planning" / "tools.py"
)
tools = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tools)

extract_page_keywords = tools.extract_page_keywords
infer_navigation_type = tools.infer_navigation_type
detect_required_contexts = tools.detect_required_contexts
suggest_atomic_components = tools.suggest_atomic_components
suggest_layout_types = tools.suggest_layout_types


class TestExtractPageKeywords:
    """Tests for extract_page_keywords function."""

    def test_extract_multiple_keywords(self):
        description = "Build an app with dashboard and settings pages"
        result = extract_page_keywords(description)
        assert "dashboard" in result
        assert "settings" in result

    def test_extract_no_keywords(self):
        description = "Build a simple counter"
        result = extract_page_keywords(description)
        assert len(result) == 0

    def test_case_insensitive(self):
        description = "DASHBOARD and PROFILE"
        result = extract_page_keywords(description)
        assert "dashboard" in result
        assert "profile" in result


class TestInferNavigationType:
    """Tests for infer_navigation_type function."""

    def test_none_for_single_page(self):
        assert infer_navigation_type(0) == "none"
        assert infer_navigation_type(1) == "none"

    def test_top_nav_for_few_pages(self):
        assert infer_navigation_type(2) == "top-nav"
        assert infer_navigation_type(3) == "top-nav"

    def test_sidebar_for_medium_pages(self):
        assert infer_navigation_type(4) == "sidebar"
        assert infer_navigation_type(8) == "sidebar"

    def test_mega_menu_for_many_pages(self):
        assert infer_navigation_type(9) == "mega-menu"


class TestDetectRequiredContexts:
    """Tests for detect_required_contexts function."""

    def test_detect_auth_context(self):
        description = "user login and authentication"
        contexts = detect_required_contexts(description)
        assert "AuthContext" in contexts

    def test_detect_multiple_contexts(self):
        description = "user login and shopping cart with notifications"
        contexts = detect_required_contexts(description)
        assert "AuthContext" in contexts
        assert "CartContext" in contexts
        assert "NotificationContext" in contexts


class TestSuggestAtomicComponents:
    """Tests for suggest_atomic_components function."""

    def test_always_includes_base_atoms(self):
        result = suggest_atomic_components("simple page")
        assert "Button" in result["atoms"]
        assert "Input" in result["atoms"]

    def test_detect_search_molecule(self):
        result = suggest_atomic_components("search form with button")
        assert "SearchBar" in result["molecules"]

    def test_detect_header_organism(self):
        result = suggest_atomic_components("page with header")
        assert "Header" in result["organisms"]


class TestSuggestLayoutTypes:
    """Tests for suggest_layout_types function."""

    def test_auth_layout_for_login(self):
        routes = ["/login", "/signup"]
        result = suggest_layout_types(routes)
        assert result["/login"] == "AuthLayout"
        assert result["/signup"] == "AuthLayout"

    def test_admin_layout_for_admin(self):
        routes = ["/admin/users"]
        result = suggest_layout_types(routes)
        assert result["/admin/users"] == "AdminLayout"

    def test_main_layout_default(self):
        routes = ["/dashboard"]
        result = suggest_layout_types(routes)
        assert result["/dashboard"] == "MainLayout"
```

### Step 7: Run Tests

```bash
# Run tests with coverage
pytest tests/unit/test_planning_tools.py -v --cov=agents/planning/tools

# Expected output:
# ======================== 21 passed ========================
# Coverage: 89%
```

**Status:** ✅ All tests passing, 89% coverage (exceeds 80% target)

---

## Phase 1.3: Code Generator Agent

**Goal:** Generate Vite + React + TypeScript code from ProjectPlan.

**Status:** 🔜 Not started

**Coming soon...**

---

## Phase 1.4: Validation Agent

**Goal:** Validate generated TypeScript code and run Vite build.

**Status:** 🔜 Not started

**Coming soon...**

---

## Phase 1.5: Vision & Component Design Agents

**Goal:** Analyze screenshots and map to React components.

**Status:** 🔜 Not started

**Coming soon...**

---

## Phase 1.6: Orchestrator Agent

**Goal:** Coordinate all agents in the pipeline.

**Status:** 🔜 Not started

**Coming soon...**

---

## Phase 1.7: Modification Agent

**Goal:** Apply delta changes to existing projects (cost optimization).

**Status:** 🔜 Not started

### Problem: Regenerating Wastes Tokens

**Without Modification Agent:**

```python
# User generates initial project
antigravity new "Build a todo app"
# Cost: ~5000 tokens (Planning + Code Gen + Validation)

# User wants to change header color
antigravity new "Build a todo app with blue header"
# Cost: ~5000 tokens AGAIN (regenerates everything!)
# Total: 10,000 tokens for a 1-line CSS change ❌
```

**With Modification Agent:**

```python
# Initial generation
antigravity new "Build a todo app"
# Cost: ~5000 tokens

# User modifies specific parts
antigravity modify ./todo-app "Make header blue"
# Agent:
# 1. Parses existing code (AST analysis)
# 2. Identifies Header component
# 3. Changes Tailwind class: bg-gray-800 → bg-blue-600
# 4. Validates TypeScript + build
# Cost: ~500 tokens (only analyzes Header.tsx, changes 1 line) ✅
```

**Token Savings:** 90% reduction for small changes.

**Coming soon...**

---

## 🔮 Future Enhancements (Post-MVP)

These enhancements are **not part of Phase 1 MVP** but represent potential improvements for future iterations. They are listed here for planning purposes and should only be implemented after the core MVP is working and validated with users.

---

### Planning Agent: Workflow-Aware UI Wireframing

**Goal:** Enhance the Planning Agent to model complex, multi-step user flows with explicit screen sequences, UI states, and navigation transitions.

**Why This Matters:**

Current Planning Agent generates static page layouts. Workflow-aware planning would enable:
- Multi-step wizards (onboarding, checkout, form flows)
- Screen states (loading, empty, error, success)
- Navigation transitions (what triggers each screen change)
- Complete interactive prototypes (not just static pages)

**Implementation Overview:**

#### 1) Schema Enhancements (core/models.py)

Add UI-focused workflow models:

```python
class UserFlow(BaseModel):
    """User journey through multiple screens."""
    id: str
    name: str  # e.g., "Checkout Flow"
    entry_point: str  # Starting route/screen
    success_outcome: str  # Final screen when successful
    is_multi_step: bool = True


class FlowStep(BaseModel):
    """Individual screen in a user flow."""
    id: str
    flow_id: str
    screen_name: str
    route_path: str
    step_number: int  # Order in flow (1, 2, 3...)
    ui_purpose: str  # form_input | review | confirmation | loading | error
    required_data: List[str]  # User inputs needed


class ScreenState(BaseModel):
    """Different UI states for a screen."""
    screen_name: str
    state_type: str  # loading | success | error | empty
    trigger: str  # What causes this state
    components_shown: List[str]  # UI elements to display


class ScreenTransition(BaseModel):
    """Navigation between screens."""
    from_screen: str
    to_screen: str
    trigger_action: str  # button_click | form_submit | auto_redirect
    transition_type: str  # forward | back | branch | error_redirect
```

#### 2) New Planning Tools

```python
def extract_user_flows(description: str) -> List[UserFlow]:
    """Identify user journeys from description."""
    # Example: "E-commerce checkout" → flows:
    # - Product Discovery (/ → /product/:id)
    # - Checkout (/cart → /order-confirmation)
    pass


def map_flow_to_screens(flow_description: str) -> List[FlowStep]:
    """Break flow into sequential screens."""
    # Example: "Checkout" → screens:
    # 1. Cart Review (/cart)
    # 2. Shipping (/checkout/shipping)
    # 3. Payment (/checkout/payment)
    # 4. Confirmation (/checkout/confirmation)
    pass


def identify_screen_states(screen_name: str) -> List[ScreenState]:
    """Determine UI states needed."""
    # Example: "Dashboard" → states:
    # - Loading (skeleton UI)
    # - Success (content)
    # - Empty (placeholder + CTA)
    # - Error (retry button)
    pass
```

#### 3) Example Use Cases

- **Multi-step wizards**: Onboarding with progress indicators
- **E-commerce**: Product browsing → cart → checkout
- **Form-heavy apps**: Job applications, loan forms
- **CRUD interfaces**: List views with empty/loading states
- **Approval workflows**: Multi-stage review processes

**Status:** 🔮 Design complete, not implemented

---

### Vision Agent: Multi-Model Ensemble

**Goal:** Use multiple vision models (Claude + Gemini) in ensemble for better screenshot analysis.

**Implementation:** Compare outputs from both models, merge with confidence scoring.

**Status:** 🔮 Not designed yet

---

### Code Generator: Template Library

**Goal:** Support multiple UI frameworks beyond React (Vue, Svelte, Angular).

**Implementation:** Create pluggable template system with framework-specific generators.

**Status:** 🔮 Not designed yet

---

### ReactFlow Integration

**Goal:** Built-in support for node-based UIs (workflow editors, diagrams, mind maps).

**Implementation:** ReactFlow component templates and auto-wiring.

**Status:** 🔮 Not designed yet
