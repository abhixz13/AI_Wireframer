"""Planning Agent - Analyzes text descriptions and creates project plans.

This agent uses PydanticAI to convert natural language descriptions into
structured React application blueprints following Atomic Design methodology.

Key Features:
- Hybrid prompt strategy (Product Discovery + Structural Blueprint)
- Type-safe output with Pydantic models
- Callable tools for complexity analysis
- Automatic retry logic for LLM failures
"""

import os
from pydantic_ai import Agent, RunContext
from pydantic_ai.models.openai import OpenAIModel
from core.models import ProjectPlan, WireframeSpec, ModularProjectPlan
from core.design_helper import get_design_system_context

from .prompts import PLANNING_SYSTEM_PROMPT, MODULAR_PLANNING_SYSTEM_PROMPT
from .tools import (
    detect_required_contexts,
    extract_page_keywords,
    extract_screen_sequences,
    infer_navigation_type,
    suggest_atomic_components,
)

# Create PydanticAI agent with type-safe output
# Note: OpenAI API key is loaded from OPENAI_API_KEY environment variable by core.config
planning_agent = Agent(
    model=OpenAIModel("gpt-4o-mini"),  # Cost-optimized model
    output_type=ProjectPlan,
    system_prompt=PLANNING_SYSTEM_PROMPT,
    retries=3,
)

# Plan C Agent: Modular Decomposition
modular_planning_agent = Agent(
    model=OpenAIModel("gpt-4o-mini"),
    output_type=ModularProjectPlan,
    system_prompt=MODULAR_PLANNING_SYSTEM_PROMPT,
    retries=3,
)


@planning_agent.tool
def analyze_page_complexity(ctx: RunContext[dict], description: str) -> dict:
    """Analyze description to determine page/route complexity.

    This tool helps the Planning Agent understand routing needs by:
    - Detecting page keywords (dashboard, settings, etc.)
    - Inferring navigation patterns
    - Determining if multi-page routing is needed

    Args:
        ctx: PydanticAI run context
        description: User's natural language description

    Returns:
        Dict with detected_pages, page_count, suggested_navigation, is_multi_page
    """
    if ctx.deps and "telemetry" in ctx.deps:
        ctx.deps["telemetry"].set_active_tool("analyze_page_complexity", description)
    
    page_keywords = extract_page_keywords(description)
    nav_type = infer_navigation_type(len(page_keywords))

    if ctx.deps and "telemetry" in ctx.deps:
        ctx.deps["telemetry"].clear_active_tool()

    return {
        "detected_pages": page_keywords,
        "page_count": len(page_keywords),
        "suggested_navigation": nav_type,
        "is_multi_page": len(page_keywords) > 1,
    }


@planning_agent.tool
def suggest_global_state(ctx: RunContext[dict], description: str) -> list[str]:
    """Suggest required React Context providers based on feature description.

    This tool identifies state management needs by analyzing keywords for:
    - Authentication (AuthContext)
    - Theming (ThemeContext)
    - Shopping cart (CartContext)
    - Notifications (NotificationContext)

    Args:
        ctx: PydanticAI run context
        description: User's natural language description

    Returns:
        List of Context provider names
    """
    if ctx.deps and "telemetry" in ctx.deps:
        ctx.deps["telemetry"].set_active_tool("suggest_global_state", description)
        
    res = detect_required_contexts(description)
    
    if ctx.deps and "telemetry" in ctx.deps:
        ctx.deps["telemetry"].clear_active_tool()
        
    return res


@planning_agent.tool
def breakdown_components(ctx: RunContext[dict], feature_list: str) -> dict:
    """Break down features into Atomic Design component hierarchy.

    This tool structures components into:
    - Atoms: Button, Input, Badge, etc.
    - Molecules: SearchBar, FormField, NavItem, etc.
    - Organisms: Header, Sidebar, DataTable, etc.

    Args:
        ctx: PydanticAI run context
        feature_list: Description of app features

    Returns:
        Dict with 'atoms', 'molecules', 'organisms' keys
    """
    if ctx.deps and "telemetry" in ctx.deps:
        ctx.deps["telemetry"].set_active_tool("breakdown_components", feature_list)
        
    res = suggest_atomic_components(feature_list)
    
    if ctx.deps and "telemetry" in ctx.deps:
        ctx.deps["telemetry"].clear_active_tool()
    
    return res


@modular_planning_agent.tool
def detect_screen_specifications(ctx: RunContext[dict], description: str) -> dict:
    """Detect numbered screen specifications in the user prompt.

    Use this tool FIRST before any decomposition to check if the user
    provided a screen-first specification pattern.

    This tool identifies patterns like:
    - "Screen 1: Dashboard"
    - "Screen 2: Timeline"
    - "Page 1: Home", "Modal:", etc.
    - "### 1. Component Name" (markdown headings)
    - "1. Component Name" (numbered lists)

    It extracts screen names, UI keywords, and data points (stock tickers,
    dollar amounts, percentages) for each screen.

    Args:
        ctx: PydanticAI run context
        description: User's natural language description

    Returns:
        Dict with:
        - screen_count: int
        - screens: List of {screen_num, name, keywords, data_points}
        - is_screen_first: bool (True if screens detected)
    """
    print(f"\n🔍 DEBUG: detect_screen_specifications tool called!")
    print(f"📄 DEBUG: Input description length: {len(description)} characters")

    screens = extract_screen_sequences(description)

    print(f"✅ DEBUG: Detected {len(screens)} screens/components")
    if len(screens) > 0:
        for i, screen in enumerate(screens[:3]):  # Show first 3
            print(f"   Component {i+1}: {screen['name']}")

    result = {
        "screen_count": len(screens),
        "screens": screens,
        "is_screen_first": len(screens) > 0,
    }

    print(f"📊 DEBUG: Returning is_screen_first={result['is_screen_first']}")

    return result


async def run_planning_agent(
    user_description: str, 
    visual_reference: Optional[WireframeSpec] = None,
    telemetry: Optional[Any] = None
) -> ProjectPlan:
    """Run the Planning Agent on a text description and optional visual reference.
    
    Args:
        user_description: Natural language description of the app
        visual_reference: Optional structured analysis from Vision Agent
    """
    prompt = f"User Request: {user_description}"
    if visual_reference:
        prompt += f"\n\nVisual Reference Analysis:\n{visual_reference.model_dump_json(indent=2)}"
        prompt += "\n\nPlease synthesize the text request with the visual reference. The visual reference should guide the layout and styling, while the text request should define functionality and specific overrides."
    # Merge dynamic design system from core/DESIGN_SYSTEM.md
    prompt += get_design_system_context()
    
    deps = {"telemetry": telemetry} if telemetry else {}
    result = await planning_agent.run(prompt, deps=deps)
    return result.output


async def run_modular_planning_agent(
    user_description: str,
    visual_reference: Optional[str] = None,
    telemetry: Optional[Any] = None
) -> ModularProjectPlan:
    """Run the planning agent with modular output (Plan C)."""
    context = user_description
    if visual_reference:
        context = f"VISUAL REFERENCE SPEC:\n{visual_reference}\n\nUSER REQUEST:\n{user_description}"
    # Merge dynamic design system from core/DESIGN_SYSTEM.md
    context += get_design_system_context()
    
    deps = {"telemetry": telemetry} if telemetry else {}
    result = await modular_planning_agent.run(context, deps=deps)
    return result.output


# Export for orchestrator
__all__ = ["run_planning_agent", "run_modular_planning_agent", "planning_agent", "modular_planning_agent"]
