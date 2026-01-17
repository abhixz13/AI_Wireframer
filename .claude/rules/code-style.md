---
paths:
  - "**/*.py"
---

### Code Quality & Documentation

**Documentation Standards:**
Write Google-style docstrings for all functions, classes, and modules.

```python
def extract_layout(image_path: str, config: Dict[str, Any]) -> LayoutSpec:
    """
    Extract layout structure from screenshot using vision model.

    Args:
        image_path: Absolute path to screenshot file
        config: Configuration dict with model settings

    Returns:
        LayoutSpec with grid structure, spacing, and hierarchy

    Raises:
        ImageProcessingError: If image cannot be loaded or is corrupted
        LLMAPIError: If vision model call fails after retries
    """
    pass
```

**Inline Comments for Complex Logic:**
Add `# Reason:` comments explaining **why** (not what) for non-obvious code.

```python
# Reason: Gemini has better color extraction accuracy than Claude for screenshots
if use_ensemble:
    color_data = call_gemini_vision(image_path)
```

**Type Safety:**
- Use type hints on all function signatures
- Use Pydantic models for data validation and structure
- Example:
```python
from pydantic import BaseModel, Field
from typing import List, Dict, Optional

class ComponentSpec(BaseModel):
    name: str = Field(..., description="Component name in PascalCase")
    props: Dict[str, str] = Field(default_factory=dict)
    children: List[str] = Field(default_factory=list)
```

**Import Organization:**
```python
# Standard library imports
import os
from typing import Dict, List

# Third-party imports
import anthropic
from pydantic import BaseModel

# Relative imports within package
from .tools import extract_colors
from ..core.llm_client import call_llm

# Absolute imports for cross-package
from agents.vision.tools import analyze_layout
```

**Pre-commit Hooks Handle Formatting:**
Linting and formatting are automated via pre-commit hooks (black, ruff, mypy). Focus on logic and clarity in code reviews, not style.
