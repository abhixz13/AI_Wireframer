"""Phase 1.7: PlanPatcher - Surgical Repair Agent

Applies targeted fixes to ProjectPlan objects based on ValidationIssues.
Uses Claude Haiku for cost-effective patching (~$0.01-0.03 per patch).

Key principle: Preserve correct work, repair only identified issues.
"""

import anthropic
import json
from typing import Any, Dict, List

from pydantic import BaseModel, Field

from core.models import ProjectPlan
from agents.validation.validator import ValidationIssue, ValidationReport


class PatchResult(BaseModel):
    """Result of applying patches to a plan."""

    success: bool = Field(..., description="Whether patching succeeded")
    patched_plan: ProjectPlan | None = Field(None, description="Fixed plan if successful")
    applied_fixes: List[str] = Field(
        default_factory=list, description="Descriptions of fixes applied"
    )
    cost_usd: float = Field(default=0.0, description="Patching cost in USD")
    error_message: str | None = Field(None, description="Error if patching failed")


class PlanPatcher:
    """Surgical repair agent for ProjectPlan quality issues.

    Uses LLM-guided patching with strict constraints to fix only
    the reported issues without altering correct parts of the plan.

    Usage:
        patcher = PlanPatcher()
        result = await patcher.patch(plan, validation_report, original_prompt)
        if result.success:
            corrected_plan = result.patched_plan
    """

    def __init__(self, api_key: str | None = None):
        """Initialize patcher with Anthropic client.

        Args:
            api_key: Anthropic API key (optional, will use env var if not provided)
        """
        self.client = anthropic.Anthropic(api_key=api_key)

    async def patch(
        self,
        plan: ProjectPlan,
        report: ValidationReport,
        original_prompt: str,
    ) -> PatchResult:
        """Apply surgical fixes to a ProjectPlan based on validation issues.

        Args:
            plan: The ProjectPlan to repair
            report: ValidationReport with detected issues
            original_prompt: Original user description (for context)

        Returns:
            PatchResult with fixed plan and metadata
        """
        if not report.issues:
            # No issues to fix
            return PatchResult(
                success=True,
                patched_plan=plan,
                applied_fixes=[],
                cost_usd=0.0,
            )

        # Group issues by severity (fix high severity first)
        high_issues = [i for i in report.issues if i.severity == "high"]
        medium_issues = [i for i in report.issues if i.severity == "medium"]
        low_issues = [i for i in report.issues if i.severity == "low"]

        all_issues = high_issues + medium_issues + low_issues

        # Construct repair prompt
        repair_prompt = self._build_repair_prompt(plan, all_issues, original_prompt)

        # Call Claude Haiku for surgical patching
        try:
            response = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=4096,  # Larger token budget for plan generation
                messages=[{"role": "user", "content": repair_prompt}],
            )

            # Parse patched plan JSON
            patched_plan_json = json.loads(response.content[0].text)
            patched_plan = ProjectPlan(**patched_plan_json["plan"])

            applied_fixes = patched_plan_json.get("applied_fixes", [])

            # Calculate cost
            input_tokens = response.usage.input_tokens
            output_tokens = response.usage.output_tokens
            cost = (input_tokens * 0.25 / 1_000_000) + (output_tokens * 1.25 / 1_000_000)

            return PatchResult(
                success=True,
                patched_plan=patched_plan,
                applied_fixes=applied_fixes,
                cost_usd=cost,
            )

        except (json.JSONDecodeError, KeyError, ValueError) as e:
            return PatchResult(
                success=False,
                patched_plan=None,
                applied_fixes=[],
                cost_usd=0.0,
                error_message=f"Failed to parse patched plan: {str(e)}",
            )
        except Exception as e:
            return PatchResult(
                success=False,
                patched_plan=None,
                applied_fixes=[],
                cost_usd=0.0,
                error_message=f"Patching error: {str(e)}",
            )

    def _build_repair_prompt(
        self,
        plan: ProjectPlan,
        issues: List[ValidationIssue],
        original_prompt: str,
    ) -> str:
        """Build surgical repair prompt for LLM.

        Args:
            plan: Current plan with issues
            issues: List of validation issues to fix
            original_prompt: User's original request

        Returns:
            Formatted repair prompt
        """
        # Convert plan to dict for JSON serialization
        plan_dict = plan.model_dump()

        # Format issues for prompt
        issues_text = "\n".join([
            f"{i+1}. [{issue.severity.upper()}] {issue.category} in '{issue.affected_field}'"
            f"\n   Problem: {issue.description}"
            f"\n   Fix: {issue.suggestion}"
            for i, issue in enumerate(issues)
        ])

        prompt = f"""You are a surgical plan repair agent. Fix ONLY the reported issues while preserving all correct parts.

ORIGINAL USER REQUEST:
{original_prompt}

CURRENT PLAN (WITH ISSUES):
{json.dumps(plan_dict, indent=2)}

ISSUES TO FIX:
{issues_text}

REPAIR INSTRUCTIONS:
1. Fix ONLY the listed issues - do not change correct parts
2. Maintain the exact structure of the ProjectPlan model
3. Keep all existing correct routes, components, and contexts
4. Apply minimal changes to address each issue

OUTPUT FORMAT (JSON):
{{
    "plan": {{
        "reasoning_summary": "...",
        "project_name": "...",
        "routes": [...],
        "components": {{...}},
        "global_contexts": [...],
        "theme": {{...}},
        "pages": [],
        "routing_config": {{}},
        "dependencies": [...]
    }},
    "applied_fixes": [
        "Fixed missing_screens: Added /timeline route",
        "Fixed missing_auth_context: Added AuthContext to global_contexts"
    ]
}}

Respond with ONLY the JSON, no explanation text.
"""
        return prompt
