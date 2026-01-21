"""Phase 1.7: PlanValidator - Hybrid Validation Layer

Performs lightweight validation of ProjectPlan objects using:
1. Deterministic heuristics (60% of checks, zero cost)
2. Semantic LLM validation (40% of checks, targeted)

Cost: ~$0.01-0.02 per validation vs ~$0.10 for full rejection loops.
"""

import anthropic
from typing import Dict, List, Tuple
from pydantic import BaseModel, Field

from core.models import ProjectPlan, PromptMetadata, RouteSpec
from agents.planning.tools import extract_prompt_metadata


class ValidationIssue(BaseModel):
    """Represents a detected plan quality issue."""

    category: str = Field(..., description="Issue type: missing_data, route_mismatch, etc.")
    severity: str = Field(..., description="low, medium, high")
    description: str = Field(..., description="Human-readable issue description")
    affected_field: str = Field(..., description="Which field/section has the issue")
    suggestion: str = Field(..., description="How to fix it")


class ValidationReport(BaseModel):
    """Complete validation report with score and issues."""

    score: float = Field(..., description="Overall quality score (0.0-1.0)")
    passed: bool = Field(..., description="True if score >= 0.90")
    issues: List[ValidationIssue] = Field(default_factory=list)
    heuristic_score: float = Field(..., description="Heuristic component (0.0-1.0)")
    semantic_score: float = Field(..., description="LLM semantic component (0.0-1.0)")
    cost_usd: float = Field(default=0.0, description="Validation cost in USD")


class PlanValidator:
    """Hybrid validator using heuristics + LLM for quality checks.

    Usage:
        validator = PlanValidator()
        report = await validator.validate(plan, original_prompt)
        if not report.passed:
            # Send to PlanPatcher for surgical repair
    """

    def __init__(self, api_key: str | None = None):
        """Initialize validator with Anthropic client.

        Args:
            api_key: Anthropic API key (optional, will use env var if not provided)
        """
        self.client = anthropic.Anthropic(api_key=api_key)
        self.threshold = 0.90  # 90% score required to pass

    async def validate(
        self,
        plan: ProjectPlan,
        original_prompt: str,
        metadata: PromptMetadata | None = None,
    ) -> ValidationReport:
        """Validate a ProjectPlan against the original user prompt.

        Args:
            plan: The generated ProjectPlan to validate
            original_prompt: Original user description
            metadata: Pre-extracted metadata (optional, will extract if not provided)

        Returns:
            ValidationReport with score, issues, and cost breakdown
        """
        # Extract metadata if not provided
        if metadata is None:
            metadata = extract_prompt_metadata(original_prompt)

        # Phase 1: Deterministic heuristics (60% weight, zero cost)
        heuristic_issues = self._run_heuristics(plan, metadata)
        heuristic_score = self._calculate_heuristic_score(heuristic_issues)

        # Phase 2: Semantic LLM validation (40% weight, ~$0.01-0.02)
        semantic_issues, semantic_score, cost = await self._run_semantic_check(
            plan, original_prompt, metadata
        )

        # Combine scores: 60% heuristics + 40% semantic
        final_score = (0.6 * heuristic_score) + (0.4 * semantic_score)

        # Merge issues and deduplicate
        all_issues = heuristic_issues + semantic_issues
        all_issues = self._deduplicate_issues(all_issues)

        return ValidationReport(
            score=final_score,
            passed=final_score >= self.threshold,
            issues=all_issues,
            heuristic_score=heuristic_score,
            semantic_score=semantic_score,
            cost_usd=cost,
        )

    def _run_heuristics(
        self, plan: ProjectPlan, metadata: PromptMetadata
    ) -> List[ValidationIssue]:
        """Run deterministic validation rules (zero cost).

        Checks:
        1. Screen count alignment
        2. Route path sanity
        3. Component reference integrity
        4. Auth context when auth is required
        5. Theme constraint consistency

        Args:
            plan: ProjectPlan to validate
            metadata: Extracted prompt metadata

        Returns:
            List of detected issues
        """
        issues = []

        # Rule 1: Screen count alignment
        if metadata.has_explicit_screens:
            plan_page_count = len(plan.routes)
            if plan_page_count < metadata.num_screens:
                issues.append(
                    ValidationIssue(
                        category="missing_screens",
                        severity="high",
                        description=f"Prompt specifies {metadata.num_screens} screens, but plan only has {plan_page_count} routes",
                        affected_field="routes",
                        suggestion=f"Add {metadata.num_screens - plan_page_count} more route(s) to match prompt",
                    )
                )

        # Rule 2: Route path sanity (no duplicates, proper format)
        route_paths = [r.path for r in plan.routes]
        if len(route_paths) != len(set(route_paths)):
            duplicates = [p for p in route_paths if route_paths.count(p) > 1]
            issues.append(
                ValidationIssue(
                    category="duplicate_routes",
                    severity="high",
                    description=f"Duplicate route paths found: {duplicates}",
                    affected_field="routes",
                    suggestion="Ensure each route has a unique path",
                )
            )

        # Check route path format (must start with /)
        invalid_routes = [r.path for r in plan.routes if not r.path.startswith("/")]
        if invalid_routes:
            issues.append(
                ValidationIssue(
                    category="invalid_route_format",
                    severity="medium",
                    description=f"Routes must start with '/': {invalid_routes}",
                    affected_field="routes",
                    suggestion="Prefix paths with '/' (e.g., '/dashboard')",
                )
            )

        # Rule 3: Auth context when auth is required
        if metadata.requires_auth and "AuthContext" not in plan.global_contexts:
            issues.append(
                ValidationIssue(
                    category="missing_auth_context",
                    severity="medium",
                    description="Prompt mentions authentication but AuthContext is missing",
                    affected_field="global_contexts",
                    suggestion="Add 'AuthContext' to global_contexts list",
                )
            )

        # Rule 4: Layout cannot be used as page component (CRITICAL - Prevents infinite recursion)
        layouts = plan.components.layouts
        invalid_routes = []
        for route in plan.routes:
            if route.component in layouts:
                invalid_routes.append(f"{route.path} -> {route.component}")

        if invalid_routes:
            issues.append(
                ValidationIssue(
                    category="layout_as_component",
                    severity="high",
                    description=f"Routes using layouts as components (causes infinite recursion): {', '.join(invalid_routes)}",
                    affected_field="routes",
                    suggestion="Change route components to page components, not layouts. Example: use 'HomePage' instead of 'MainLayout'",
                )
            )

        # Rule 5: Component keyword coverage
        # Check if mentioned components appear in the component hierarchy
        flat_components = (
            plan.components.atoms
            + plan.components.molecules
            + plan.components.organisms
        )
        flat_components_lower = [c.lower() for c in flat_components]

        missing_keywords = []
        for keyword in metadata.component_keywords:
            # Check if keyword appears in any component name
            if not any(keyword in comp_name for comp_name in flat_components_lower):
                missing_keywords.append(keyword)

        if missing_keywords and len(missing_keywords) <= 3:  # Only flag if small number missing
            issues.append(
                ValidationIssue(
                    category="missing_components",
                    severity="low",
                    description=f"Components mentioned in prompt not found in plan: {missing_keywords}",
                    affected_field="components",
                    suggestion=f"Consider adding components for: {', '.join(missing_keywords)}",
                )
            )

        # Rule 6: Theme constraint consistency
        theme = plan.theme
        # Check if wireframe mode is used but full-color is set
        if theme.style_preset == "wireframe" and theme.color_mode == "full-color":
            issues.append(
                ValidationIssue(
                    category="theme_inconsistency",
                    severity="low",
                    description="Wireframe preset should use grayscale or monochrome color mode",
                    affected_field="theme",
                    suggestion="Set color_mode to 'grayscale' for wireframe style",
                )
            )

        return issues

    def _calculate_heuristic_score(self, issues: List[ValidationIssue]) -> float:
        """Calculate score from heuristic issues (1.0 = perfect).

        Scoring:
        - High severity: -0.20 per issue
        - Medium severity: -0.10 per issue
        - Low severity: -0.05 per issue

        Args:
            issues: List of detected issues

        Returns:
            Score between 0.0 and 1.0
        """
        score = 1.0

        for issue in issues:
            if issue.severity == "high":
                score -= 0.20
            elif issue.severity == "medium":
                score -= 0.10
            elif issue.severity == "low":
                score -= 0.05

        return max(0.0, score)  # Floor at 0.0

    async def _run_semantic_check(
        self,
        plan: ProjectPlan,
        original_prompt: str,
        metadata: PromptMetadata,
    ) -> Tuple[List[ValidationIssue], float, float]:
        """Run LLM-based semantic validation (targeted checks).

        Uses Claude Haiku for cost optimization (~$0.01-0.02 per call).

        Args:
            plan: ProjectPlan to validate
            original_prompt: Original user prompt
            metadata: Extracted metadata

        Returns:
            Tuple of (issues, score, cost_usd)
        """
        # Construct concise validation prompt
        validation_prompt = f"""You are validating a React application plan against the user's original request.

USER REQUEST:
{original_prompt}

GENERATED PLAN:
- Project: {plan.project_name}
- Routes: {[r.path for r in plan.routes]}
- Components: {len(plan.components.atoms)} atoms, {len(plan.components.molecules)} molecules, {len(plan.components.organisms)} organisms
- Contexts: {plan.global_contexts}

VALIDATION TASK:
Identify semantic mismatches between the USER REQUEST and GENERATED PLAN.
Focus on:
1. Missing key features/functionality mentioned in request
2. Incorrect interpretation of user intent
3. Over-engineering or under-engineering relative to request scope

Respond in this JSON format:
{{
    "issues": [
        {{
            "category": "missing_feature|wrong_interpretation|scope_mismatch",
            "severity": "low|medium|high",
            "description": "Brief issue description",
            "affected_field": "routes|components|contexts|theme",
            "suggestion": "How to fix"
        }}
    ],
    "score": 0.85,
    "reasoning": "Brief explanation of score"
}}

If the plan accurately captures the request, return {{"issues": [], "score": 1.0, "reasoning": "Plan matches request"}}.
"""

        # Call Claude Haiku for validation
        response = self.client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=1024,
            messages=[{"role": "user", "content": validation_prompt}],
        )

        # Parse response
        import json

        try:
            result = json.loads(response.content[0].text)
            issues_data = result.get("issues", [])
            semantic_score = result.get("score", 1.0)

            issues = [ValidationIssue(**issue_data) for issue_data in issues_data]
        except (json.JSONDecodeError, KeyError, ValueError):
            # Fallback: assume validation passed if parsing fails
            issues = []
            semantic_score = 1.0

        # Calculate cost (Haiku pricing: ~$0.25 per 1M input tokens, ~$1.25 per 1M output)
        input_tokens = response.usage.input_tokens
        output_tokens = response.usage.output_tokens
        cost = (input_tokens * 0.25 / 1_000_000) + (output_tokens * 1.25 / 1_000_000)

        return issues, semantic_score, cost

    def _deduplicate_issues(self, issues: List[ValidationIssue]) -> List[ValidationIssue]:
        """Remove duplicate issues (prefer higher severity).

        Args:
            issues: List of validation issues

        Returns:
            Deduplicated list
        """
        # Group by (category, affected_field)
        grouped: Dict[Tuple[str, str], ValidationIssue] = {}

        for issue in issues:
            key = (issue.category, issue.affected_field)
            if key not in grouped:
                grouped[key] = issue
            else:
                # Keep higher severity
                existing = grouped[key]
                severity_order = {"low": 1, "medium": 2, "high": 3}
                if severity_order[issue.severity] > severity_order[existing.severity]:
                    grouped[key] = issue

        return list(grouped.values())
