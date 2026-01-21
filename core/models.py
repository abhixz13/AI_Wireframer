"""Shared data models for Antigravity Prototype Builder.

All models use Pydantic V2 for type-safe data validation.
See TECH_SPEC.md §7.2 for full specifications.
"""

from enum import Enum
from typing import Any, Dict, List, Optional, Literal

from pydantic import BaseModel, Field


# ============================================================================
# Theme & Styling Models (Option B Enhancement)
# ============================================================================


class ThemeTokens(BaseModel):
    """Global theme configuration for consistent styling across the application.

    These tokens are used by:
    1. Drafting Tool - To generate styled HTML previews
    2. Code Generator - To inject theme variables into Tailwind config
    3. Modification Agent - To enable natural language theme changes

    Phase 1.7 Extensions:
    4. PlanValidator - To validate visual constraints in planning phase
    """

    primary_color: str = Field(
        default="blue-600",
        description="Primary brand color (Tailwind class or hex)",
    )
    secondary_color: str = Field(
        default="gray-600",
        description="Secondary/accent color (Tailwind class or hex)",
    )
    background_color: str = Field(
        default="white",
        description="Default background color",
    )
    text_color: str = Field(
        default="gray-900",
        description="Default text color",
    )
    border_radius: str = Field(
        default="rounded-lg",
        description="Default border radius (Tailwind class like 'rounded-lg' or px value)",
    )
    font_family: str = Field(
        default="Inter, system-ui, sans-serif",
        description="Primary font family",
    )
    spacing_unit: str = Field(
        default="4",
        description="Base spacing unit for Tailwind (e.g., '4' for 16px)",
    )
    dark_mode: bool = Field(
        default=False,
        description="Whether to generate dark mode variants",
    )

    # Phase 1.7: Visual Constraint Extensions
    style_preset: Literal["standard", "wireframe", "high-fidelity", "blueprint"] = Field(
        default="standard",
        description="Visual fidelity level for generated UI",
    )
    color_mode: Literal["full-color", "grayscale", "monochrome"] = Field(
        default="full-color",
        description="Color palette constraint",
    )
    platform_target: Literal["web-desktop", "mobile-ios", "mobile-android", "tablet"] = Field(
        default="web-desktop",
        description="Target platform for responsive design",
    )
    device_orientation: Literal["portrait", "landscape", "adaptive"] = Field(
        default="adaptive",
        description="Preferred screen orientation",
    )


# ============================================================================
# Planning Agent Models
# ============================================================================


class PromptMetadata(BaseModel):
    """Structured extraction of user prompt characteristics.

    Phase 1.7: Used by PlanValidator to perform zero-cost heuristic checks
    before semantic validation.
    """

    num_screens: int = Field(
        default=0,
        description="Count of explicitly specified screens (Screen 1, Screen 2, etc.)",
    )
    data_point_count: int = Field(
        default=0,
        description="Count of specific data references (stock tickers, dollar amounts, etc.)",
    )
    component_keywords: List[str] = Field(
        default_factory=list,
        description="UI component keywords mentioned (timeline, slider, grid, etc.)",
    )
    requires_auth: bool = Field(
        default=False,
        description="Whether authentication/login is mentioned",
    )
    has_explicit_screens: bool = Field(
        default=False,
        description="True if prompt uses 'Screen N:' structure",
    )


class Page(BaseModel):
    """Represents a single page/route in the application."""

    name: str = Field(..., description="Page name (e.g., 'Home', 'Dashboard')")
    route: str = Field(..., description="Route path (e.g., '/', '/dashboard')")
    components: List[str] = Field(
        default_factory=list, description="List of component names used on this page"
    )
    description: str = Field(..., description="Brief description of page purpose")


class Component(BaseModel):
    """Represents a React component specification."""

    name: str = Field(..., description="Component name (e.g., 'TaskCard')")
    type: str = Field(
        default="functional", description="Component type: 'functional' or 'class'"
    )
    props: Dict[str, str] = Field(
        default_factory=dict, description="Props with TypeScript types"
    )
    children: List[str] = Field(
        default_factory=list, description="Child component names"
    )
    styling: Dict[str, Any] = Field(
        default_factory=dict, description="Tailwind classes or styling info"
    )


class RouteSpec(BaseModel):
    """Individual route specification (Hybrid prompt output)."""

    path: str = Field(..., description="Route path (e.g., '/dashboard')")
    component: str = Field(..., description="Page component name (e.g., 'DashboardPage')")
    layout: str = Field(default="MainLayout", description="Layout wrapper component")
    requires_auth: bool = Field(default=False, description="Requires authentication")


class ComponentHierarchy(BaseModel):
    """Atomic Design component breakdown (Hybrid prompt output)."""

    layouts: List[str] = Field(default_factory=list, description="Layout components")
    pages: List[Dict[str, Any]] = Field(
        default_factory=list, description="Page components with imports"
    )
    organisms: List[str] = Field(default_factory=list, description="Complex sections")
    molecules: List[str] = Field(default_factory=list, description="Simple groups")
    atoms: List[str] = Field(default_factory=list, description="Indivisible UI elements")


class ProjectPlan(BaseModel):
    """Enhanced output from Planning Agent (Hybrid prompt strategy).

    This model represents the structured plan for the entire application,
    using Atomic Design methodology and Chain of Thought reasoning.
    """

    reasoning_summary: str = Field(
        ..., description="Agent's thought process and assumptions"
    )
    project_name: str = Field(..., description="Suggested project name")
    routes: List[RouteSpec] = Field(..., description="Application routes")
    components: ComponentHierarchy = Field(
        ..., description="Component hierarchy by type (Atomic Design)"
    )
    global_contexts: List[str] = Field(
        default_factory=list, description="Context providers needed (e.g., AuthContext)"
    )
    theme: ThemeTokens = Field(
        default_factory=ThemeTokens,
        description="Global theme configuration for the project",
    )

    # Legacy compatibility (deprecated, kept for backward compatibility)
    pages: List[Page] = Field(
        default_factory=list, description="DEPRECATED: Use routes instead"
    )
    routing_config: Dict[str, str] = Field(
        default_factory=dict, description="DEPRECATED: Use routes instead"
    )
    dependencies: List[str] = Field(
        default_factory=lambda: ["react", "react-router-dom", "tailwindcss", "lucide-react"],
        description="NPM packages required"
    )


# ============================================================================
# Vision Agent Models
# ============================================================================


class WireframeSpec(BaseModel):
    """Output from Vision Agent after screenshot analysis.

    This model captures the visual structure, UI elements, and styling
    extracted from a screenshot through multi-step analysis.
    """

    layout: Dict[str, Any] = Field(
        ..., description="Grid/flex structure with positioning info"
    )
    elements: List[Dict[str, Any]] = Field(
        ..., description="UI components identified (buttons, inputs, cards, etc.)"
    )
    styling: Dict[str, Any] = Field(
        ..., description="Colors, fonts, spacing, shadows, borders"
    )
    similarity_score: Optional[float] = Field(
        None, description="Visual similarity score (0-1) after validation"
    )


# ============================================================================
# Code Generator & Validation Models
# ============================================================================


class ProjectOutput(BaseModel):
    """Final output from the entire pipeline.

    This model represents the complete generated project with metadata
    and validation results.
    """

    project_path: str = Field(..., description="Absolute path to generated project")
    generated_files: List[str] = Field(
        default_factory=list, description="List of all generated file paths"
    )
    dependencies: List[str] = Field(
        default_factory=list, description="List of npm package dependencies"
    )
    build_command: str = Field(
        default="npm run build", description="Command to build the project"
    )
    dev_command: str = Field(
        default="npm run dev", description="Command to start development server"
    )
    # Legacy fields for backward compatibility
    entry_file: str = Field(
        default="src/main.tsx", description="Main entry point file (e.g., src/main.tsx)"
    )
    pages: List[str] = Field(
        default_factory=list, description="List of generated page file paths"
    )
    components: List[str] = Field(
        default_factory=list, description="List of generated component file paths"
    )
    validation_report: Dict[str, Any] = Field(
        default_factory=dict,
        description="Validation results (syntax, type checking, build status)",
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Additional metadata (timestamps, token usage, etc.)"
    )


# ============================================================================
# Modification Agent Models (Phase 1 - Cost Optimization)
# ============================================================================


class ModificationRequest(BaseModel):
    """Input for Modification Agent.

    Represents a natural language request to modify an existing project.
    """

    project_path: str = Field(..., description="Path to existing project")
    change_description: str = Field(
        ..., description="Natural language description of changes"
    )
    context: Optional[str] = Field(
        None, description="Additional context about the project"
    )


class ModificationResult(BaseModel):
    """Output from Modification Agent.

    Represents the result of applying delta changes to an existing project.
    """

    modified_files: List[str] = Field(
        default_factory=list, description="List of files that were modified"
    )
    added_files: List[str] = Field(
        default_factory=list, description="List of files that were added"
    )
    deleted_files: List[str] = Field(
        default_factory=list, description="List of files that were deleted"
    )
    validation_report: Dict[str, Any] = Field(
        default_factory=dict, description="Post-modification validation results"
    )
    token_usage: int = Field(
        ..., description="Total tokens used for modification (for cost tracking)"
    )
    success: bool = Field(..., description="Whether modification succeeded")
    error_message: Optional[str] = Field(
        None, description="Error message if modification failed"
    )
# ============================================================================
# Plan C: Stateful Modular Models
# ============================================================================


class EpicStatus(str, Enum):
    """Status of a modular vertical slice."""

    PENDING = "pending"
    ACTIVE = "active"
    FROZEN = "frozen"  # Approved & Read-Only


class ModularEpic(BaseModel):
    """Represents a discrete feature or 'Vertical Slice' of the project."""

    id: str = Field(..., description="Unique ID for the epic (e.g., EPIC_01)")
    name: str = Field(..., description="Human-readable name (e.g., 'Dashboard')")
    description: str = Field(..., description="What this module accomplishes")
    status: EpicStatus = Field(default=EpicStatus.PENDING)
    files: List[str] = Field(
        default_factory=list, description="Relative paths to files owned by this epic"
    )
    dependencies: List[str] = Field(
        default_factory=list, description="IDs of other Epics this relies on"
    )
    test_route: Optional[str] = Field(
        None, description="Preferred URL route to verify this epic's functionality"
    )


class ProjectState(BaseModel):
    """Internal state storage for the Antigravity project."""

    project_name: str
    version: str = "1.0.0"
    current_epic_id: Optional[str] = None
    epics: List[ModularEpic] = Field(default_factory=list)
    base_plan: Optional[ProjectPlan] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

    def add_epic(self, epic: ModularEpic):
        """Register a new epic in the state."""
        self.epics.append(epic)

    def get_epic(self, epic_id: str) -> Optional[ModularEpic]:
        """Retrieve an epic by its ID."""
        for epic in self.epics:
            if epic.id == epic_id:
                return epic
        return None

    def get_frozen_files(self) -> List[str]:
        """Return all files that are currently marked as frozen/read-only."""
        frozen_files = []
        for epic in self.epics:
            if epic.status == EpicStatus.FROZEN:
                frozen_files.extend(epic.files)
        return list(set(frozen_files))  # De-duplicate
class ImpactReport(BaseModel):
    """Assessment of the blast radius for a proposed change."""

    active_target_files: List[str] = Field(
        ..., description="Files being created or modified in the current epic"
    )
    frozen_impacts: List[str] = Field(
        default_factory=list,
        description="Frozen files that require a 'thaw' for integration/wiring",
    )
    risk_score: Literal["low", "medium", "high"] = "low"
    reasoning: str = Field(..., description="Explanation of why these files are impacted")


class ModularProjectPlan(BaseModel):
    """Bridge model for the 'Spec Forge' phase of Plan C.
    
    Contains the full technical blueprint plus the modular epic decomposition.
    """
    plan: ProjectPlan
    epics: List[ModularEpic]
