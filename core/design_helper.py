"""Design Helper - Logic for loading user-defined design systems."""
import os
from pathlib import Path

def get_design_system_context() -> str:
    """Read the DESIGN_SYSTEM.md file to provide context to agents."""
    # Look for core/DESIGN_SYSTEM.md from the project root
    design_path = Path(__file__).parent.parent / "core" / "DESIGN_SYSTEM.md"
    
    if design_path.exists():
        try:
            content = design_path.read_text()
            return f"\n\n### 🏛️ DESIGN SYSTEM GUIDELINES\nThe following design rules MUST be strictly followed:\n\n{content}\n"
        except Exception as e:
            return f"\n\n(Warning: Could not load design system: {e})\n"
            
    return ""
