---
paths:
  - "agents/**/*.py"
  - "core/llm_client.py"
  - "core/message_bus.py"
---

### PydanticAI Agent Architecture Patterns

**Module Structure:**
Each agent directory contains exactly three files:
- `agent.py` - PydanticAI Agent instance with execution logic
- `tools.py` - Tool functions decorated with @agent.tool() (these get unit tested)
- `prompts.py` - System prompts as Python strings/templates

**Core PydanticAI Pattern:**
```python
from pydantic_ai import Agent, RunContext
from pydantic import BaseModel

class AgentOutput(BaseModel):
    """Strongly typed output using Pydantic V2"""
    result: str
    metadata: dict[str, Any]

# Define agent with type-safe result
agent = Agent(
    'anthropic:claude-3-haiku-20240307',
    result_type=AgentOutput,
    system_prompt='You are a specialized agent...',
    retries=3  # Built-in retry logic
)

# Tool definition
@agent.tool()
def process_data(ctx: RunContext[dict], input: str) -> str:
    """Tools are type-safe and auto-discovered by the agent"""
    return f"Processed: {input}"

# Usage with automatic retry and timeout handling
async def run_agent(user_input: str) -> AgentOutput:
    result = await agent.run(user_input, deps={'config': {}})
    return result.data
```

**LLM Model Selection Strategy:**
```python
# Vision tasks (screenshot analysis)
vision_model = "claude-3-5-sonnet-20241022"  # Primary
vision_fallback = "gemini-2.0-flash-exp"      # Ensemble/fallback

# Code generation (React/TypeScript output)
code_gen_model = "claude-sonnet-4-20250514"

# Planning and orchestration (cost optimization)
planning_model = "claude-3-haiku-20240307"

# Component design (architecture decisions)
design_model = "gpt-4" or "claude-3-5-sonnet-20241022"
```

**API Error Handling (PydanticAI Built-in):**
```python
from pydantic_ai import Agent
from pydantic_ai.exceptions import ModelRetry, UnexpectedModelBehavior

# PydanticAI handles retries automatically
agent = Agent(
    'anthropic:claude-sonnet-4-20250514',
    result_type=OutputModel,
    retries=3  # Automatic exponential backoff
)

# Custom retry logic for specific scenarios
@agent.tool()
def validate_output(ctx: RunContext, data: str) -> str:
    """Raise ModelRetry to trigger automatic retry"""
    if not is_valid(data):
        raise ModelRetry("Invalid output format, retrying...")
    return data

# Timeout handling via agent settings
from pydantic_ai.settings import ModelSettings

agent = Agent(
    'anthropic:claude-3-haiku-20240307',
    result_type=OutputModel,
    model_settings=ModelSettings(timeout=60.0)  # 60 second timeout
)
```

**Agent Orchestration (Sequential Pipeline):**
Agents do NOT call other agents directly. The Orchestrator runs agents sequentially with type-safe data passing.

Pattern:
```python
# ❌ BAD: Direct agent-to-agent call
async def planning_agent_run(input: str):
    result = await planning_agent.run(input)
    vision_result = await vision_agent.run(result.data)  # NO!

# ✅ GOOD: Orchestrator coordinates with typed results
from pydantic import BaseModel

class PlanOutput(BaseModel):
    pages: list[str]
    components: list[str]

class WireframeOutput(BaseModel):
    layout: dict
    components: list[dict]

async def orchestrator(user_input: str, screenshot_path: str | None = None):
    """Type-safe sequential agent execution"""
    # Step 1: Planning
    plan_result = await planning_agent.run(user_input)
    plan: PlanOutput = plan_result.data

    # Step 2: Vision (if screenshot provided)
    if screenshot_path:
        vision_result = await vision_agent.run(
            f"Analyze this screenshot based on plan: {plan.model_dump_json()}",
            message_history=[]  # Fresh context per agent
        )
        wireframe: WireframeOutput = vision_result.data

    # Step 3: Code generation with typed inputs
    code_result = await code_gen_agent.run(
        f"Generate code for: {plan.model_dump_json()}"
    )

    return code_result.data
```

**Dependency Injection (PydanticAI RunContext):**
```python
from pydantic_ai import Agent, RunContext
from dataclasses import dataclass

@dataclass
class AgentDependencies:
    """Type-safe dependencies injected into agent context"""
    config: dict[str, Any]
    file_system: FileSystemClient
    llm_cache: LLMCache

agent = Agent('anthropic:claude-3-haiku-20240307')

@agent.tool()
def read_file(ctx: RunContext[AgentDependencies], path: str) -> str:
    """Access dependencies via ctx.deps"""
    return ctx.deps.file_system.read(path)

# Inject dependencies at runtime
deps = AgentDependencies(
    config={'max_retries': 3},
    file_system=FileSystemClient(),
    llm_cache=LLMCache()
)

result = await agent.run("Task input", deps=deps)
```

**Vision Agent Multi-Step Pattern:**
The Vision Agent uses a 3-step analysis approach (per TECH_SPEC.md):
1. **Layout Extraction** - Grid structure, spacing, hierarchy
2. **Component Identification** - UI elements, interactions
3. **Visual Refinement** - Colors, typography, styling

Each step uses separate LLM calls with specialized prompts.

**Multi-Model Ensemble Pattern (Vision Agent):**
```python
from pydantic_ai import Agent
from pydantic import BaseModel

class LayoutAnalysis(BaseModel):
    grid_structure: dict
    spacing: dict
    hierarchy: list[str]

# Primary model
claude_vision = Agent(
    'anthropic:claude-3-5-sonnet-20241022',
    result_type=LayoutAnalysis,
    system_prompt='Extract layout from screenshot...'
)

# Fallback/ensemble model
gemini_vision = Agent(
    'google:gemini-2.0-flash-exp',
    result_type=LayoutAnalysis,
    system_prompt='Extract layout from screenshot...'
)

async def vision_ensemble(image_path: str) -> LayoutAnalysis:
    """Run both models and merge results for higher accuracy"""
    claude_result, gemini_result = await asyncio.gather(
        claude_vision.run(f"Analyze: {image_path}"),
        gemini_vision.run(f"Analyze: {image_path}")
    )

    # Merge results with confidence scoring
    return merge_with_confidence(
        claude_result.data,
        gemini_result.data
    )
```

**File Size Limit:**
If any agent file approaches 500 lines, split into submodules:
```
agents/vision/
├── agent.py
├── tools.py
├── prompts.py
├── layout_analyzer.py    # Submodule for layout extraction
└── component_mapper.py   # Submodule for component identification
```
