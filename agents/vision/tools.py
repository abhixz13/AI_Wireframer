"""Testable helper functions for Vision Agent.

These functions handle image processing, confidence scoring, and
ensemble merging of outputs from multiple vision models.
"""
import base64
from pathlib import Path
from typing import Dict, List, Any, Tuple, Optional


def encode_image_to_base64(image_path: str) -> str:
    """Encode image file to base64 string for API submission.

    Args:
        image_path: Path to image file

    Returns:
        Base64-encoded image string

    Raises:
        FileNotFoundError: If image file doesn't exist
    """
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    with open(path, "rb") as image_file:
        encoded = base64.b64encode(image_file.read()).decode("utf-8")

    return encoded


def detect_image_type(image_path: str) -> str:
    """Detect image MIME type from file extension.

    Args:
        image_path: Path to image file

    Returns:
        MIME type string (e.g., "image/png", "image/jpeg")
    """
    path = Path(image_path)
    extension = path.suffix.lower()

    mime_types = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".webp": "image/webp",
        ".svg": "image/svg+xml",
    }

    return mime_types.get(extension, "image/png")


def calculate_confidence_score(
    gpt4o_output: Dict[str, Any],
    gemini_output: Dict[str, Any],
    field_weights: Optional[Dict[str, float]] = None,
) -> float:
    """Calculate overall confidence score for merged output.

    Compares two vision model outputs and returns a confidence score
    based on how much they agree on key fields.

    Args:
        gpt4o_output: Analysis output from GPT-4o
        gemini_output: Analysis output from Gemini
        field_weights: Optional dict of field -> weight (defaults to equal weights)

    Returns:
        Float between 0.0 and 1.0 representing confidence
    """
    if field_weights is None:
        field_weights = {
            "layout": 0.3,
            "colors": 0.3,
            "components": 0.2,
            "typography": 0.2,
        }

    total_confidence = 0.0
    total_weight = 0.0

    for field, weight in field_weights.items():
        gpt4o_value = gpt4o_output.get(field, {})
        gemini_value = gemini_output.get(field, {})

        # Simple agreement check (can be enhanced with deep comparison)
        if gpt4o_value == gemini_value:
            field_confidence = 1.0  # Perfect agreement
        elif gpt4o_value and gemini_value:
            field_confidence = 0.7  # Both models provided data, but different
        elif gpt4o_value or gemini_value:
            field_confidence = 0.5  # Only one model provided data
        else:
            field_confidence = 0.0  # Neither model provided data

        total_confidence += field_confidence * weight
        total_weight += weight

    if total_weight == 0:
        return 0.0

    return total_confidence / total_weight


def merge_layout_outputs(
    gpt4o_layout: Dict[str, Any],
    gemini_layout: Dict[str, Any],
) -> Tuple[Dict[str, Any], float]:
    """Merge layout analysis from GPT-4o and Gemini.

    Strategy: Prefer GPT-4o for layout/structure (better spatial reasoning)

    Args:
        gpt4o_layout: Layout output from GPT-4o
        gemini_layout: Layout output from Gemini

    Returns:
        Tuple of (merged_layout, confidence_score)
    """
    merged = {}
    confidence = 0.9  # High confidence in GPT-4o for layout

    # Prefer GPT-4o's grid structure
    merged["grid_type"] = gpt4o_layout.get("grid_type", gemini_layout.get("grid_type", "flexbox"))
    merged["grid_config"] = gpt4o_layout.get("grid_config", gemini_layout.get("grid_config", ""))

    # Merge sections (prefer GPT-4o, supplement with Gemini)
    gpt4o_sections = gpt4o_layout.get("sections", [])
    gemini_sections = gemini_layout.get("sections", [])

    if gpt4o_sections:
        merged["sections"] = gpt4o_sections
    elif gemini_sections:
        merged["sections"] = gemini_sections
        confidence = 0.6  # Lower confidence if using Gemini for layout
    else:
        merged["sections"] = []
        confidence = 0.3

    # Spacing - use GPT-4o if available
    merged["spacing"] = gpt4o_layout.get("spacing", gemini_layout.get("spacing", {}))

    # Alignment - use GPT-4o
    merged["alignment"] = gpt4o_layout.get("alignment", gemini_layout.get("alignment", {}))

    # Viewport detection - both models should agree
    gpt4o_viewport = gpt4o_layout.get("viewport", "desktop")
    gemini_viewport = gemini_layout.get("viewport", "desktop")

    if gpt4o_viewport == gemini_viewport:
        merged["viewport"] = gpt4o_viewport
    else:
        merged["viewport"] = gpt4o_viewport  # Default to GPT-4o
        confidence *= 0.9  # Slight confidence penalty for disagreement

    return merged, confidence


def merge_color_outputs(
    gpt4o_colors: Dict[str, Any],
    gemini_colors: Dict[str, Any],
) -> Tuple[Dict[str, Any], float]:
    """Merge color analysis from GPT-4o and Gemini.

    Strategy: Prefer Gemini for colors (better color detection)

    Args:
        gpt4o_colors: Color output from GPT-4o
        gemini_colors: Color output from Gemini

    Returns:
        Tuple of (merged_colors, confidence_score)
    """
    merged = {}
    confidence = 0.9  # High confidence in Gemini for colors

    # Prefer Gemini's color detection
    color_fields = ["primary", "secondary", "background", "text"]

    for field in color_fields:
        gemini_color = gemini_colors.get(field)
        gpt4o_color = gpt4o_colors.get(field)

        if gemini_color:
            merged[field] = gemini_color
        elif gpt4o_color:
            merged[field] = gpt4o_color
            confidence *= 0.8  # Lower confidence if using GPT-4o for colors
        else:
            # Neither model detected this color
            confidence *= 0.7

    # If both models agree on primary color, high confidence
    if gpt4o_colors.get("primary") == gemini_colors.get("primary"):
        confidence = min(confidence * 1.1, 1.0)  # Bonus for agreement

    return merged, confidence


def merge_typography_outputs(
    gpt4o_typography: Dict[str, Any],
    gemini_typography: Dict[str, Any],
) -> Tuple[Dict[str, Any], float]:
    """Merge typography analysis from GPT-4o and Gemini.

    Strategy: Prefer Gemini for precise measurements, GPT-4o for font families

    Args:
        gpt4o_typography: Typography output from GPT-4o
        gemini_typography: Typography output from Gemini

    Returns:
        Tuple of (merged_typography, confidence_score)
    """
    merged = {}
    confidence = 0.85

    # Font family - prefer GPT-4o (better text recognition)
    merged["font_family"] = gpt4o_typography.get(
        "font_family",
        gemini_typography.get("font_family", "system-ui, sans-serif")
    )

    # Font sizes - prefer Gemini (more accurate measurements)
    merged["sizes"] = gemini_typography.get(
        "sizes",
        gpt4o_typography.get("sizes", {})
    )

    # Font weights - use Gemini
    merged["weights"] = gemini_typography.get(
        "weights",
        gpt4o_typography.get("weights", {})
    )

    # Line height - use Gemini
    merged["line_height"] = gemini_typography.get(
        "line_height",
        gpt4o_typography.get("line_height", "1.5")
    )

    return merged, confidence


def merge_component_outputs(
    gpt4o_components: List[Dict[str, Any]],
    gemini_components: List[Dict[str, Any]],
) -> Tuple[List[Dict[str, Any]], float]:
    """Merge component identification from GPT-4o and Gemini.

    Strategy: Use consensus when both agree, otherwise include both with confidence scores

    Args:
        gpt4o_components: Component list from GPT-4o
        gemini_components: Component list from Gemini

    Returns:
        Tuple of (merged_components, confidence_score)
    """
    merged = []
    confidence = 0.8

    # Simple merge: combine both lists and deduplicate by component type
    all_components = {}

    # Add GPT-4o's components
    for comp in gpt4o_components:
        comp_type = comp.get("type", "Unknown")
        all_components[comp_type] = {
            **comp,
            "source": "gpt4o",
            "confidence": 0.8,
        }

    # Add/merge Gemini's components
    for comp in gemini_components:
        comp_type = comp.get("type", "Unknown")
        if comp_type in all_components:
            # Both models detected same component - high confidence
            all_components[comp_type]["confidence"] = 0.95
            all_components[comp_type]["source"] = "consensus"
            confidence = min(confidence * 1.1, 1.0)  # Bonus for agreement
        else:
            # Only Gemini detected this component
            all_components[comp_type] = {
                **comp,
                "source": "gemini",
                "confidence": 0.7,
            }

    merged = list(all_components.values())

    # If both models found similar number of components, higher confidence
    if abs(len(gpt4o_components) - len(gemini_components)) <= 2:
        confidence = min(confidence * 1.05, 1.0)

    return merged, confidence


def merge_ensemble_outputs(
    gpt4o_output: Dict[str, Any],
    gemini_output: Dict[str, Any],
) -> Dict[str, Any]:
    """Merge complete vision analysis outputs from GPT-4o and Gemini.

    This is the main ensemble merging function that combines all analysis steps.

    Args:
        gpt4o_output: Complete analysis from GPT-4o
        gemini_output: Complete analysis from Gemini

    Returns:
        Merged WireframeSpec dict with confidence scores
    """
    merged_spec = {}

    # Merge layout (prefer GPT-4o)
    layout, layout_conf = merge_layout_outputs(
        gpt4o_output.get("layout", {}),
        gemini_output.get("layout", {})
    )
    merged_spec["layout"] = layout
    merged_spec["layout_confidence"] = layout_conf

    # Merge colors (prefer Gemini)
    colors, colors_conf = merge_color_outputs(
        gpt4o_output.get("colors", {}),
        gemini_output.get("colors", {})
    )
    merged_spec["colors"] = colors
    merged_spec["colors_confidence"] = colors_conf

    # Merge typography (mixed strategy)
    typography, typography_conf = merge_typography_outputs(
        gpt4o_output.get("typography", {}),
        gemini_output.get("typography", {})
    )
    merged_spec["typography"] = typography
    merged_spec["typography_confidence"] = typography_conf

    # Merge components (consensus)
    components, components_conf = merge_component_outputs(
        gpt4o_output.get("components", []),
        gemini_output.get("components", [])
    )
    merged_spec["components"] = components
    merged_spec["components_confidence"] = components_conf

    # Calculate overall confidence
    overall_confidence = (
        layout_conf * 0.3 +
        colors_conf * 0.25 +
        typography_conf * 0.2 +
        components_conf * 0.25
    )
    merged_spec["overall_confidence"] = round(overall_confidence, 2)

    # Add metadata
    merged_spec["ensemble_strategy"] = "gpt4o_layout_gemini_colors"
    merged_spec["models_used"] = ["gpt-4o", "gemini-2.0-flash-exp"]

    return merged_spec
