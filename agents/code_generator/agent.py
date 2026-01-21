"""Code Generator Agent - Generates Vite + React + TypeScript projects.

This agent uses PydanticAI to convert ProjectPlan objects into production-ready
React applications with proper routing, components, and TypeScript configuration.
"""
from pydantic_ai import Agent, RunContext
from pydantic_ai.models.openai import OpenAIModel
from typing import Dict, List, Optional, Any

from core.models import ProjectPlan, ProjectOutput, RouteSpec
from core.design_helper import get_design_system_context
from .prompts import CODE_GENERATOR_SYSTEM_PROMPT
from .tools import (
    scaffold_vite_project,
    generate_component,
    generate_page,
    generate_layout,
)

# Create PydanticAI agent with type-safe output
# Note: OpenAI API key is loaded from OPENAI_API_KEY environment variable by core.config
code_generator_agent = Agent(
    model=OpenAIModel("gpt-4o-mini"),  # Use mini to bypass 30k TPM rate limits during heavy generation
    output_type=ProjectOutput,
    system_prompt=CODE_GENERATOR_SYSTEM_PROMPT,
    retries=3,
)


@code_generator_agent.tool
def generate_vite_config(ctx: RunContext[dict], project_name: str, routes: List[dict], output_dir: str = "output") -> dict:
    """Generate complete Vite project scaffolding.

    Args:
        ctx: PydanticAI run context
        project_name: Kebab-case project name
        routes: List of route specifications
        output_dir: Base directory for the project

    Returns:
        Dict with project_path and generated_files
    """
    if ctx.deps and "telemetry" in ctx.deps:
        ctx.deps["telemetry"].set_active_tool("generate_vite_config", project_name)
        
    result = scaffold_vite_project(project_name, routes, output_dir=output_dir)
    
    if ctx.deps and "telemetry" in ctx.deps:
        ctx.deps["telemetry"].clear_active_tool()
        
    return result


@code_generator_agent.tool
def generate_component_file(
    ctx: RunContext[dict],
    component_name: str,
    component_type: str,
    props: Optional[Dict[str, str]],
    classes: str,
    project_path: str,
    custom_jsx: Optional[str] = None,
) -> str:
    """Generate a React component file.

    Args:
        ctx: PydanticAI run context
        component_name: PascalCase component name
        component_type: 'atom' | 'molecule' | 'organism'
        props: Dict of prop_name -> TypeScript type
        classes: Tailwind CSS classes
        project_path: Absolute path to project
        custom_jsx: Optional full JSX body for the component

    Returns:
        Path to created component file
    """
    if ctx.deps and "telemetry" in ctx.deps:
        ctx.deps["telemetry"].set_active_tool("generate_component_file", component_name)
        
    res = generate_component(
        component_name=component_name,
        component_type=component_type,
        props=props if props else None,
        classes=classes,
        project_path=project_path,
        custom_jsx=custom_jsx,
    )
    
    if ctx.deps and "telemetry" in ctx.deps:
        ctx.deps["telemetry"].clear_active_tool()
        
    return res


@code_generator_agent.tool
def generate_page_file(
    ctx: RunContext[dict],
    page_name: str,
    components: List[str],
    project_path: str,
    container_classes: str = "container mx-auto px-4 py-8",
    custom_jsx: Optional[str] = None,
) -> str:
    """Generate a page component file.

    Args:
        ctx: PydanticAI run context
        page_name: PascalCase page name
        components: List of component names used
        project_path: Absolute path to project
        container_classes: Tailwind classes for container
        custom_jsx: Optional full JSX body for the page (overrides default wrapping)

    Returns:
        Path to created page file
    """
    if ctx.deps and "telemetry" in ctx.deps:
        ctx.deps["telemetry"].set_active_tool("generate_page_file", page_name)
    
    res = generate_page(
        page_name=page_name,
        components=components,
        project_path=project_path,
        container_classes=container_classes,
        custom_jsx=custom_jsx,
    )
    
    if ctx.deps and "telemetry" in ctx.deps:
        ctx.deps["telemetry"].clear_active_tool()
        
    return res


@code_generator_agent.tool
def generate_app_router(
    ctx: RunContext[dict],
    routes: List[dict],
    project_path: str,
) -> str:
    """Generate App.tsx with routing configuration.

    Args:
        ctx: PydanticAI run context
        routes: List of route specifications
        project_path: Absolute path to project

    Returns:
        Path to created App.tsx file
    """
    from .tools import generate_app_tsx
    print(f"🔍 DEBUG: generate_app_router called with {len(routes)} routes")
    try:
        res = generate_app_tsx(routes, project_path)
        print(f"✅ DEBUG: generate_app_router created {res}")
        return res
    except Exception as e:
        print(f"❌ DEBUG: generate_app_router failed: {e}")
        raise e


@code_generator_agent.tool
def generate_layout_file(
    ctx: RunContext[dict],
    layout_name: str,
    project_path: str,
    layout_type: str = "main",
    custom_jsx: Optional[str] = None,
) -> str:
    """Generate a layout wrapper component.

    Args:
        ctx: PydanticAI run context
        layout_name: PascalCase layout name
        project_path: Absolute path to project
        layout_type: 'main' | 'auth'
        custom_jsx: Optional full JSX body for the layout (MUST include <Outlet />)

    Returns:
        Path to created layout file
    """
    return generate_layout(
        layout_name=layout_name,
        project_path=project_path,
        layout_type=layout_type,
        custom_jsx=custom_jsx,
    )


async def run_code_generator_agent(
    project_plan: ProjectPlan,
    frozen_files: List[str] = None,
    output_dir: str = "output",
    telemetry: Optional[Any] = None
) -> ProjectOutput:
    """Run the Code Generator Agent on a ProjectPlan.

    Args:
        project_plan: ProjectPlan from Planning Agent
        frozen_files: List of file paths marked as READ_ONLY

    Returns:
        ProjectOutput with project_path and generated_files

    Raises:
        Exception: If agent fails after 3 retries

    Example:
        >>> plan = ProjectPlan(project_name="todo-app", routes=[...], components=...)
        >>> output = await run_code_generator_agent(plan)
        >>> print(output.project_path)
        '/path/to/output/todo-app'
    """
    # Convert ProjectPlan to prompt for agent
    # Include both human-readable format and structured data for tool calls
    import json

    routes_data = [
        {
            "path": route.path,
            "component": route.component,
            "layout": route.layout
        }
        for route in project_plan.routes
    ]

    prompt = f"""Generate a Vite + React + TypeScript project with the following specification:

Project Name: {project_plan.project_name}

Routes (for your reference):
{chr(10).join([f"- {route.path} -> {route.component} (Layout: {route.layout})" for route in project_plan.routes])}

Routes Data (use this for the generate_vite_config tool):
{json.dumps(routes_data, indent=2)}

Output Directory (use this for the generate_vite_config tool):
{output_dir}

Components Hierarchy:
- Layouts: {', '.join(project_plan.components.layouts)}
- Pages: {', '.join([p.get('name', 'Unknown') for p in project_plan.components.pages])}
- Organisms: {', '.join(project_plan.components.organisms)}
- Molecules: {', '.join(project_plan.components.molecules)}
- Atoms: {', '.join(project_plan.components.atoms)}

Global Contexts: {', '.join(project_plan.global_contexts) if project_plan.global_contexts else 'None'}

Component Implementation Details (use these to generate detailed custom_jsx for each component):
{project_plan.reasoning_summary}
"""

    if frozen_files:
        prompt += f"\n\n### 🔒 FROZEN FILES (READ-ONLY)\n"
        prompt += "The following files already exist and MUST NOT be modified:\n"
        for f in frozen_files:
            prompt += f"- {f}\n"

    # Merge dynamic design system from core/DESIGN_SYSTEM.md
    prompt += get_design_system_context()

    prompt += "\n\nPlease use the available tools to generate the complete project structure following the execution order specified in your system prompt.\n"

    deps = {"telemetry": telemetry} if telemetry else {}
    result = await code_generator_agent.run(prompt, deps=deps)
    return result.output


# Export for orchestrator
__all__ = ["run_code_generator_agent", "code_generator_agent"]
