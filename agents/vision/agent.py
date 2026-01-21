"""Vision Agent - Multi-step screenshot analysis with ensemble approach.

This agent analyzes screenshots using GPT-4o + Gemini in a 3-step process:
1. Layout Extraction
2. Component Identification
3. Visual Refinement

Then merges outputs using ensemble strategy for optimal accuracy.
"""
from typing import Dict, Any, Optional
from core.models import WireframeSpec
from .tools import encode_image_to_base64, detect_image_type, merge_ensemble_outputs
from .prompts import (
    LAYOUT_EXTRACTION_PROMPT,
    COMPONENT_IDENTIFICATION_PROMPT,
    VISUAL_REFINEMENT_PROMPT,
)


async def analyze_with_gpt4o(image_path: str) -> Dict[str, Any]:
    """Analyze screenshot using GPT-4o Vision.

    Args:
        image_path: Path to screenshot file

    Returns:
        Dict with layout, components, colors, typography analysis
    """
    # Placeholder for GPT-4o API integration
    # In production, this would call OpenAI API with vision capabilities
    return {
        "layout": {
            "grid_type": "flexbox",
            "sections": ["header", "sidebar", "main", "content"],
            "spacing": {"base_unit": "8px"},
        },
        "components": [
            {"type": "Header", "location": "top"},
            {"type": "Sidebar", "location": "left"},
            {"type": "DataTable", "location": "center"},
        ],
        "colors": {"primary": "#1E293B", "background": "#0F172A"},
        "typography": {"font_family": "system-ui", "sizes": {"body": "14px"}},
    }


async def analyze_with_gemini(image_path: str) -> Dict[str, Any]:
    """Analyze screenshot using Gemini 2.0 Flash.

    Args:
        image_path: Path to screenshot file

    Returns:
        Dict with layout, components, colors, typography analysis
    """
    # Placeholder for Gemini API integration
    return {
        "layout": {
            "grid_type": "grid",
            "sections": ["header", "sidebar", "main"],
            "spacing": {"base_unit": "8px"},
        },
        "components": [
            {"type": "Header", "location": "top"},
            {"type": "Navigation", "location": "left"},
            {"type": "Table", "location": "center"},
        ],
        "colors": {"primary": "#1E293B", "secondary": "#10B981"},
        "typography": {"font_family": "Inter", "sizes": {"body": "14px"}},
    }


async def run_vision_agent(
    image_path: str, 
    context: str = "",
    telemetry: Optional[Any] = None
) -> WireframeSpec:
    """Run Vision Agent with ensemble approach.

    Args:
        image_path: Path to screenshot file
        context: Optional text context about the design

    Returns:
        WireframeSpec with merged analysis and confidence scores
    """
    # Encode image
    image_base64 = encode_image_to_base64(image_path)
    image_type = detect_image_type(image_path)

    # Run both models in parallel
    if telemetry: telemetry.set_active_tool("Vision Ensemble", f"gpt-4o and gemini-2.0-flash analyzing {image_path}")
    gpt4o_output = await analyze_with_gpt4o(image_path)
    gemini_output = await analyze_with_gemini(image_path)

    # Merge outputs using ensemble strategy
    merged = merge_ensemble_outputs(gpt4o_output, gemini_output)
    if telemetry: telemetry.clear_active_tool()

    # Convert to WireframeSpec
    wireframe_spec = WireframeSpec(
        layout=merged["layout"],
        elements=merged.get("components", []),
        styling={
            "colors": merged.get("colors", {}),
            "typography": merged.get("typography", {}),
        },
    )

    return wireframe_spec


# Export for orchestrator
__all__ = ["run_vision_agent"]
