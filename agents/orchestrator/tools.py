"""Helper functions for Orchestrator Agent."""
from pathlib import Path
from typing import Literal, Tuple, List


def detect_input_type(input_value: str) -> Literal["text", "screenshot"]:
    """Detect if input is text description or screenshot path.

    Args:
        input_value: User input

    Returns:
        "text" or "screenshot"
    """
    path = Path(input_value)
    image_extensions = {".png", ".jpg", ".jpeg", ".gif", ".webp"}

    if path.suffix.lower() in image_extensions and path.exists():
        return "screenshot"

    return "text"


def load_input_content(input_value: str) -> str:
    """Load content from file if input is a text file path, otherwise return as-is.

    Args:
        input_value: User input (can be text or file path)

    Returns:
        The actual content to use (file contents or original string)
    """
    path = Path(input_value)
    text_extensions = {".md", ".txt"}

    # Check if it has a text file extension
    if path.suffix.lower() in text_extensions:
        # Try to resolve relative to current working directory
        if not path.is_absolute():
            path = Path.cwd() / path

        # If the file exists, read its contents
        if path.exists():
            return path.read_text(encoding="utf-8")

    # Otherwise return the input as-is
    return input_value


def validate_screenshot_path(screenshot_path: str) -> Tuple[bool, str]:
    """Validate screenshot file.

    Args:
        screenshot_path: Path to screenshot

    Returns:
        (is_valid, error_message)
    """
    path = Path(screenshot_path)

    if not path.exists():
        return False, f"File not found: {screenshot_path}"

    if not path.is_file():
        return False, f"Not a file: {screenshot_path}"

    file_size_mb = path.stat().st_size / (1024 * 1024)
    if file_size_mb > 10:
        return False, f"File too large: {file_size_mb:.1f}MB (max 10MB)"

    return True, ""


def generate_project_name(description: str) -> str:
    """Generate kebab-case project name.

    Args:
        description: Project description

    Returns:
        Kebab-case name
    """
    words = description.lower().split()[:3]
    clean_words = []

    for word in words:
        cleaned = "".join(c for c in word if c.isalnum() or c == "-")
        if cleaned:
            clean_words.append(cleaned)

    return "-".join(clean_words) if clean_words else "prototype"


def extract_project_metadata(project_path: str, input_type: str) -> dict:
    """Extract project metadata.

    Args:
        project_path: Path to project
        input_type: "text" or "screenshot"

    Returns:
        Metadata dict
    """
    path = Path(project_path)

    metadata = {
        "project_path": str(path.resolve()),
        "project_name": path.name,
        "input_type": input_type,
        "exists": path.exists(),
    }

    if path.exists():
        src_path = path / "src"
        if src_path.exists():
            ts_files = list(src_path.rglob("*.tsx")) + list(src_path.rglob("*.ts"))
            metadata["file_count"] = len(ts_files)

    return metadata


# ============================================================================
# Phase 2: Refinement Function (Blueprint Mode)
# ============================================================================

from core.models import ProjectPlan, RouteSpec, ThemeTokens
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIModel

# Create specialized "Blueprint Architect" agent
# Uses GPT-4o-mini for speed and cost efficiency
refinement_agent = Agent(
    model=OpenAIModel("gpt-4o-mini"),
    output_type=ProjectPlan,
    system_prompt=(
        "You are a Blueprint Architect for a React application. "
        "Your goal is to modify the existing ProjectPlan JSON based on user feedback. "
        "You operate in 'Blueprint Mode' - you change the plan, but do NOT write code.\n\n"
        "Rules:\n"
        "Preserve existing structure unless explicitly asked to change it.\n"
        "2. For style changes, update the 'theme' object or component 'styling' props.\n"
        "3. For new features, add appropriate 'routes' and 'components'.\n"
        "4. Always update 'reasoning_summary' to reflect the latest changes.\n"
        "5. Keep the same 'project_name' unless asked to rename.\n\n"
        "### IMMUTABILITY RULES\n"
        "You are in a stateful modular environment. Some files are FROZEN (Read-Only).\n"
        "1. You CANNOT remove or fundamentally change components that are part of a FROZEN module.\n"
        "2. You MUST design new features to work AROUND frozen code, using composition or new routes.\n"
        "3. If the user feedback requires changing a frozen file, acknowledge it and state that a 'thaw' will be necessary."
    ),
)

async def refine_project_plan(
    current_plan: ProjectPlan,
    feedback: str,
    frozen_files: List[str] = None
) -> ProjectPlan:
    """Refine a ProjectPlan based on natural language feedback.

    This function uses an LLM to interpret the user's request and
    intelligently update the ProjectPlan JSON.

    Args:
        current_plan: The current state of the project plan
        feedback: Natural language instructions
        frozen_files: List of files that are READ_ONLY

    Returns:
        Updated ProjectPlan
    """
    # Construct a focused prompt for the agent
    prompt = (
        f"Current Plan (JSON):\n{current_plan.model_dump_json(indent=2)}\n\n"
        f"User Feedback:\n{feedback}\n\n"
    )

    if frozen_files:
        prompt += "### 🔒 FROZEN FILES (IMMUTABLE)\n"
        prompt += "The following files are already committed and should not be fundamentally changed:\n"
        for f in frozen_files:
            prompt += f"- {f}\n"
        prompt += "\n"

    prompt += "Return the updated ProjectPlan."

    try:
        # Execute the refinement
        result = await refinement_agent.run(prompt)
        refined_plan = result.output

        # Validate that changes were actually made
        if refined_plan.model_dump_json() == current_plan.model_dump_json():
            print("⚠️  WARNING: Refinement produced identical plan. LLM may have ignored feedback.")

        return refined_plan
    except Exception as e:
        print(f"❌ ERROR: Refinement failed: {e}")
        import traceback
        traceback.print_exc()
        raise
