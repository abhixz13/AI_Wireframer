"""Configuration management for Antigravity Prototype Builder."""

import os
from pathlib import Path
from typing import Optional

# Load environment variables from .env file
try:
    from dotenv import load_dotenv

    # Find .env file in project root
    env_path = Path(__file__).parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
except ImportError:
    # python-dotenv not installed, skip loading .env file
    pass


class Config:
    """Application configuration."""

    # LLM Model Configuration (using OpenAI models)
    ORCHESTRATOR_MODEL = "gpt-4o-mini"  # Cost-optimized for orchestration
    PLANNING_MODEL = "gpt-4o-mini"  # Cost-optimized for planning
    VISION_PRIMARY_MODEL = "gpt-4o"  # Primary vision analysis
    VISION_SECONDARY_MODEL = "gemini-2.0-flash"  # Ensemble vision analysis (Google)
    COMPONENT_DESIGN_MODEL = "gpt-4o"  # Component design
    CODE_GENERATOR_MODEL = "gpt-4o"  # Best code quality
    VALIDATION_MODEL = "gpt-4o-mini"  # Cost-optimized validation

    # API Configuration
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    GOOGLE_AI_API_KEY: Optional[str] = os.getenv("GOOGLE_AI_API_KEY")

    # Timeout Configuration (TECH_SPEC.md §10.2)
    LLM_TIMEOUT_SECONDS = 60
    LLM_MAX_RETRIES = 3

    # Project Configuration
    OUTPUT_DIR = "output"
    MAX_FILE_LINES = 500  # Enforced by linters

    # Validation Configuration
    VISUAL_SIMILARITY_THRESHOLD = 0.80  # 80% similarity target for screenshot-to-code

    @classmethod
    def validate(cls) -> None:
        """Validate required configuration."""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        # Google AI is optional (used only as ensemble fallback for vision analysis)
        if not cls.GOOGLE_AI_API_KEY:
            print("⚠️  Warning: GOOGLE_AI_API_KEY not set. Gemini ensemble fallback will be unavailable.")


# Export singleton instance
config = Config()
