"""Component Design Agent - Maps wireframes to React component architecture.

Converts WireframeSpec to ComponentHierarchy using Atomic Design.
"""
from pydantic_ai import Agent, RunContext
from pydantic_ai.models.openai import OpenAIModel

from core.models import WireframeSpec, ComponentHierarchy
from .prompts import COMPONENT_DESIGN_SYSTEM_PROMPT
from .tools import build_component_hierarchy

# Create PydanticAI agent
# Note: OpenAI API key is loaded from OPENAI_API_KEY environment variable by core.config
component_design_agent = Agent(
    model=OpenAIModel("gpt-4o-mini"),
    output_type=ComponentHierarchy,
    system_prompt=COMPONENT_DESIGN_SYSTEM_PROMPT,
    retries=3,
)


@component_design_agent.tool
def analyze_wireframe_structure(ctx: RunContext[dict], layout: dict, elements: list) -> dict:
    """Analyze wireframe and suggest component breakdown.

    Args:
        ctx: PydanticAI run context
        layout: Layout specification
        elements: UI elements

    Returns:
        Component hierarchy suggestion
    """
    return build_component_hierarchy(layout, elements, {})


async def run_component_design_agent(wireframe_spec: WireframeSpec) -> ComponentHierarchy:
    """Run Component Design Agent on a WireframeSpec.

    Args:
        wireframe_spec: Output from Vision Agent

    Returns:
        ComponentHierarchy with layouts, pages, organisms, molecules, atoms
    """
    prompt = f"""Design React component hierarchy for this wireframe:

Layout: {wireframe_spec.layout}
Elements: {wireframe_spec.elements}
Styling: {wireframe_spec.styling}

Use analyze_wireframe_structure tool to suggest components following Atomic Design.
"""

    result = await component_design_agent.run(prompt)
    return result.output


__all__ = ["run_component_design_agent", "component_design_agent"]
